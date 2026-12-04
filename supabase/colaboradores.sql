-- Fadiga: lista de ativos (colaboradores) para puxar o operador pela matrícula, com a função (04/12/2026).
-- Migração "molh_colaboradores". Só quem tem acesso à Fadiga (molh__oc_usuario) lê a lista; só admin troca a lista.
-- Separada por ambiente (a base de teste usa a do 'teste'). A ocorrência guarda a matrícula e a função do operador.
create table if not exists public.molh_colaboradores(
  ambiente text not null check (ambiente in ('oficial','teste')),
  matricula int not null,
  nome text not null,
  funcao text not null default '',
  setor text not null default '',
  situacao text not null default '',
  primary key (ambiente, matricula));
create table if not exists public.molh_colaboradores_info(
  ambiente text primary key check (ambiente in ('oficial','teste')),
  total int not null,
  arquivo text not null default '',
  data_ref date,
  importado_por text,
  importado_em timestamptz not null default now());
alter table public.molh_colaboradores enable row level security;
alter table public.molh_colaboradores_info enable row level security;

alter table public.molh_ocorrencias add column if not exists operador_matricula text not null default '';
alter table public.molh_ocorrencias add column if not exists operador_funcao text not null default '';

create or replace function public.molh_oc_col_lista(p_token text, p_ambiente text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__oc_usuario(p_token, p_ambiente);
  return jsonb_build_object(
    'info', (select to_jsonb(i) - 'ambiente' from molh_colaboradores_info i where i.ambiente = p_ambiente),
    'lista', (select coalesce(jsonb_agg(jsonb_build_array(c.matricula, c.nome, c.funcao, c.setor, c.situacao) order by c.nome), '[]'::jsonb)
              from molh_colaboradores c where c.ambiente = p_ambiente));
end $$;

-- troca a lista inteira: p_lista = [[matricula, nome, funcao, setor, situacao], ...]
create or replace function public.molh_oc_col_importar(p_token text, p_ambiente text, p_lista jsonb, p_info jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; n int;
begin
  u := molh__oc_usuario(p_token, p_ambiente);
  if u.papel <> 'admin' then raise exception 'SEM_PERMISSAO'; end if;
  if jsonb_typeof(p_lista) <> 'array' then raise exception 'COL_LISTA_INVALIDA'; end if;
  n := jsonb_array_length(p_lista);
  if n < 50 or n > 30000 then raise exception 'COL_LISTA_INVALIDA'; end if;
  delete from molh_colaboradores where ambiente = p_ambiente;
  insert into molh_colaboradores(ambiente, matricula, nome, funcao, setor, situacao)
    select p_ambiente, (e->>0)::int, trim(e->>1), trim(coalesce(e->>2,'')), trim(coalesce(e->>3,'')), trim(coalesce(e->>4,''))
      from jsonb_array_elements(p_lista) e
      where coalesce(e->>0,'') ~ '^[0-9]{1,9}$' and trim(coalesce(e->>1,'')) <> ''
    on conflict (ambiente, matricula) do update set nome = excluded.nome, funcao = excluded.funcao, setor = excluded.setor, situacao = excluded.situacao;
  get diagnostics n = row_count;
  select count(*) into n from molh_colaboradores where ambiente = p_ambiente;
  insert into molh_colaboradores_info(ambiente, total, arquivo, data_ref, importado_por, importado_em)
    values (p_ambiente, n, coalesce(p_info->>'arquivo',''), nullif(p_info->>'data_ref','')::date, u.nome, now())
    on conflict (ambiente) do update set total = excluded.total, arquivo = excluded.arquivo, data_ref = excluded.data_ref,
      importado_por = excluded.importado_por, importado_em = excluded.importado_em;
  return jsonb_build_object('total', n);
end $$;

revoke all on function public.molh_oc_col_lista(text,text) from public;
revoke all on function public.molh_oc_col_importar(text,text,jsonb,jsonb) from public;
grant execute on function public.molh_oc_col_lista(text,text) to anon, authenticated;
grant execute on function public.molh_oc_col_importar(text,text,jsonb,jsonb) to anon, authenticated;

-- molh_oc_salvar passa a guardar a matrícula e a função do operador (na edição, só muda se vierem nos dados)
create or replace function public.molh_oc_salvar(p_token text, p_ambiente text, p_id bigint, p_dados jsonb)
 returns jsonb language plpgsql security definer set search_path to 'public' as $function$
declare u molh_usuarios; o molh_ocorrencias; v_quando timestamptz; v_ano int; v_seq int;
begin
  u := molh__oc_usuario(p_token, p_ambiente);
  if coalesce(trim(p_dados->>'frota'),'') = '' then raise exception 'OC_SEM_FROTA'; end if;
  if coalesce(trim(p_dados->>'tipo'),'') = '' then raise exception 'OC_SEM_TIPO'; end if;
  v_quando := nullif(p_dados->>'ocorrido_em','')::timestamptz;
  if v_quando is null then raise exception 'OC_SEM_DATA'; end if;
  if p_id is null then
    v_ano := extract(year from v_quando at time zone 'America/Sao_Paulo')::int;
    perform pg_advisory_xact_lock(hashtext('molh_oc|' || p_ambiente || '|' || v_ano));
    select coalesce(max(seq),0) + 1 into v_seq from molh_ocorrencias where ambiente = p_ambiente and ano = v_ano;
    insert into molh_ocorrencias (ambiente, ano, seq, frota, ocorrido_em, frente, turno, operador, operador_matricula, operador_funcao, tipo, descricao, origem,
        cartao_lido_em, fadiga_numero, motivo_fora, video_local, criado_por)
      values (p_ambiente, v_ano, v_seq, trim(p_dados->>'frota'), v_quando, coalesce(p_dados->>'frente',''), coalesce(p_dados->>'turno',''),
        trim(coalesce(p_dados->>'operador','')), trim(coalesce(p_dados->>'operador_matricula','')), trim(coalesce(p_dados->>'operador_funcao','')),
        p_dados->>'tipo', coalesce(p_dados->>'descricao',''), coalesce(nullif(p_dados->>'origem',''),'Cartão de memória'),
        nullif(p_dados->>'cartao_lido_em','')::date, coalesce(p_dados->>'fadiga_numero',''), coalesce(p_dados->>'motivo_fora',''),
        coalesce(p_dados->>'video_local',''), u.nome)
      returning * into o;
    insert into molh_ocorrencias_hist (ocorrencia_id, etapa, obs, por) values (o.id, 'identificada', 'Ocorrência registrada', u.nome);
  else
    select * into o from molh_ocorrencias where id = p_id and ambiente = p_ambiente for update;
    if o.id is null then raise exception 'NAO_ENCONTRADO'; end if;
    update molh_ocorrencias set frota = trim(p_dados->>'frota'), ocorrido_em = v_quando, frente = coalesce(p_dados->>'frente',''),
        turno = coalesce(p_dados->>'turno',''), operador = trim(coalesce(p_dados->>'operador','')),
        operador_matricula = case when p_dados ? 'operador_matricula' then trim(coalesce(p_dados->>'operador_matricula','')) else operador_matricula end,
        operador_funcao = case when p_dados ? 'operador_funcao' then trim(coalesce(p_dados->>'operador_funcao','')) else operador_funcao end,
        tipo = p_dados->>'tipo',
        descricao = coalesce(p_dados->>'descricao',''), origem = coalesce(nullif(p_dados->>'origem',''),'Cartão de memória'),
        cartao_lido_em = nullif(p_dados->>'cartao_lido_em','')::date, fadiga_numero = coalesce(p_dados->>'fadiga_numero',''),
        motivo_fora = coalesce(p_dados->>'motivo_fora',''), video_local = coalesce(p_dados->>'video_local',''),
        atualizado_em = now(), atualizado_por = u.nome
      where id = o.id returning * into o;
    insert into molh_ocorrencias_hist (ocorrencia_id, etapa, obs, por) values (o.id, o.etapa, 'Dados da ocorrência editados', u.nome);
  end if;
  return jsonb_build_object('id', o.id, 'numero', o.numero);
end $function$;
