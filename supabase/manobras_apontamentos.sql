-- 23/12/2026: apontamentos de troca de turno e refeição (além da manutenção), com registro de início e fim; tempo previsto da manobra (prazo_min).
alter table public.manob_manobras add column if not exists prazo_min int check (prazo_min between 5 and 2880);
alter table public.manob_frotas drop constraint if exists manob_frotas_situacao_check;
alter table public.manob_frotas add constraint manob_frotas_situacao_check check (situacao in ('disponivel','manutencao','turno','refeicao'));
create table if not exists public.manob_apontamentos (
  id bigint generated always as identity primary key,
  ambiente text not null check (ambiente in ('oficial','teste')),
  frota_id bigint not null references public.manob_frotas(id),
  situacao text not null check (situacao in ('manutencao','turno','refeicao')),
  motivo text, inicio timestamptz not null, fim timestamptz,
  lancado_por text, encerrado_por text, lancado_em timestamptz not null default now());
create index if not exists manob_apontamentos_amb_ini on public.manob_apontamentos(ambiente, inicio desc);
create unique index if not exists manob_apontamentos_aberto on public.manob_apontamentos(frota_id) where fim is null;
alter table public.manob_apontamentos enable row level security;
create or replace function public.molh_cont_manob_dados(p_token text, p_ambiente text, p_dias int default 30)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
begin
  perform molh__cont_usuario(p_token, p_ambiente, false);
  return jsonb_build_object('agora', now(),
    'frotas', coalesce((select jsonb_agg(to_jsonb(f) - 'ambiente' order by f.numero) from manob_frotas f where f.ambiente = p_ambiente), '[]'),
    'manobras', coalesce((select jsonb_agg(to_jsonb(m) - 'ambiente' order by m.saida desc) from manob_manobras m
      where m.ambiente = p_ambiente and (m.encerrada_em is null or m.saida > now() - make_interval(days => least(greatest(coalesce(p_dias,30),1),3660)))), '[]'),
    'apontamentos', coalesce((select jsonb_agg(to_jsonb(a) - 'ambiente' order by a.inicio desc) from manob_apontamentos a
      where a.ambiente = p_ambiente and (a.fim is null or a.inicio > now() - make_interval(days => least(greatest(coalesce(p_dias,30),1),3660)))), '[]'));
end $$;

create or replace function public.molh_cont_manob_gravar(p_token text, p_ambiente text, p_acao text, p jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; f manob_frotas; m manob_manobras; v_id bigint := nullif(p->>'id','')::bigint;
  v_sit text := coalesce(nullif(p->>'situacao',''),'manutencao');
  v_prazo int := nullif(p->>'prazo_min','')::numeric::int;
  q timestamptz := coalesce(nullif(p->>'quando','')::timestamptz, now());
  tx jsonb; k text;
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  -- textos: sem espaço sobrando, vazio vira nulo, no máximo 200 letras
  tx := '{}';
  foreach k in array array['tipo','numero','modelo','motorista','obs','motivo','local','posto','atividade','carga','origem','destino','pedido_por'] loop
    tx := tx || jsonb_build_object(k, nullif(left(btrim(coalesce(p->>k,'')),200),''));
  end loop;
  if q > now() + interval '10 minutes' then raise exception 'MANOB_FUTURO'; end if;
  if v_prazo is not null and (v_prazo < 5 or v_prazo > 2880) then raise exception 'MANOB_DADOS'; end if;

  if p_acao = 'frota_salvar' then
    if tx->>'numero' is null or coalesce(tx->>'tipo','') not in ('prancha','pipa','comboio','cacamba','imave') then raise exception 'MANOB_DADOS'; end if;
    if exists (select 1 from manob_frotas x where x.ambiente = p_ambiente and upper(x.numero) = upper(tx->>'numero') and x.id is distinct from v_id) then raise exception 'MANOB_REPETIDA'; end if;
    if v_id is null then
      insert into manob_frotas(ambiente,tipo,numero,modelo,motorista,obs,posto,local,criado_por) values (p_ambiente,tx->>'tipo',tx->>'numero',tx->>'modelo',tx->>'motorista',tx->>'obs',case when tx->>'tipo'='pipa' then tx->>'posto' end,'Base',u.nome) returning id into v_id;
    else
      update manob_frotas set tipo=tx->>'tipo', numero=tx->>'numero', modelo=tx->>'modelo', motorista=tx->>'motorista', obs=tx->>'obs', posto=case when tx->>'tipo'='pipa' then tx->>'posto' end where id=v_id and ambiente=p_ambiente;
      if not found then raise exception 'MANOB_NAO_ACHADA'; end if;
    end if;
    return jsonb_build_object('id', v_id);
  end if;

  if p_acao in ('lancar','alterar','encerrar','excluir') and p_acao <> 'lancar' then
    select * into m from manob_manobras where id = v_id and ambiente = p_ambiente for update;
    if m.id is null then raise exception 'MANOB_NAO_ACHADA'; end if;
  end if;
  select * into f from manob_frotas where id = case when p_acao = 'lancar' then nullif(p->>'frota_id','')::bigint when m.id is not null then m.frota_id else v_id end and ambiente = p_ambiente for update;
  if f.id is null then raise exception 'MANOB_NAO_ACHADA'; end if;

  if p_acao = 'frota_uso' then
    if exists (select 1 from manob_manobras x where x.frota_id = f.id and x.encerrada_em is null) then raise exception 'MANOB_OCUPADA'; end if;
    update manob_frotas set em_uso = not em_uso where id = f.id;
  elsif p_acao = 'frota_excluir' then
    if exists (select 1 from manob_manobras x where x.frota_id = f.id) or exists (select 1 from manob_apontamentos x where x.frota_id = f.id) then raise exception 'MANOB_TEM_HISTORICO'; end if;
    delete from manob_frotas where id = f.id;
  elsif p_acao = 'parar' then
    if exists (select 1 from manob_manobras x where x.frota_id = f.id and x.encerrada_em is null) then raise exception 'MANOB_OCUPADA'; end if;
    if v_sit not in ('manutencao','turno','refeicao') then raise exception 'MANOB_DADOS'; end if;
    if v_sit = 'manutencao' and tx->>'motivo' is null then raise exception 'MANOB_DADOS'; end if;
    if f.situacao <> 'disponivel' then raise exception 'MANOB_OCUPADA'; end if;
    update manob_frotas set situacao=v_sit, motivo=tx->>'motivo', desde=q where id = f.id;
    insert into manob_apontamentos(ambiente,frota_id,situacao,motivo,inicio,lancado_por) values (p_ambiente,f.id,v_sit,tx->>'motivo',q,u.nome);
  elsif p_acao = 'liberar' then
    update manob_apontamentos set fim=greatest(now(),inicio), encerrado_por=u.nome where frota_id = f.id and fim is null;
    update manob_frotas set situacao='disponivel', motivo=null, desde=now() where id = f.id;
  elsif p_acao = 'lancar' then
    if tx->>'atividade' is null or tx->>'destino' is null then raise exception 'MANOB_DADOS'; end if;
    if not f.em_uso or f.situacao <> 'disponivel' or exists (select 1 from manob_manobras x where x.frota_id = f.id and x.encerrada_em is null) then raise exception 'MANOB_OCUPADA'; end if;
    insert into manob_manobras(ambiente,frota_id,atividade,carga,origem,destino,motorista,pedido_por,obs,saida,prazo_min,lancado_por)
      values (p_ambiente,f.id,tx->>'atividade',tx->>'carga',tx->>'origem',tx->>'destino',tx->>'motorista',tx->>'pedido_por',tx->>'obs',q,v_prazo,u.nome) returning id into v_id;
  elsif p_acao = 'alterar' then
    if tx->>'atividade' is null or tx->>'destino' is null then raise exception 'MANOB_DADOS'; end if;
    if m.encerrada_em is not null and q > m.encerrada_em then raise exception 'MANOB_HORA'; end if;
    update manob_manobras set atividade=tx->>'atividade', carga=tx->>'carga', origem=tx->>'origem', destino=tx->>'destino', motorista=tx->>'motorista',
      pedido_por=tx->>'pedido_por', obs=tx->>'obs', saida=q, prazo_min=coalesce(v_prazo,m.prazo_min), alterado_por=u.nome, alterado_em=now() where id = m.id;
  elsif p_acao = 'encerrar' then
    if m.encerrada_em is not null then raise exception 'MANOB_JA_ENCERRADA'; end if;
    if q < m.saida then raise exception 'MANOB_HORA'; end if;
    update manob_manobras set encerrada_em=q, encerrado_por=u.nome where id = m.id;
    update manob_frotas set local=coalesce(tx->>'local', m.destino), desde=q where id = f.id;
  elsif p_acao = 'excluir' then
    if m.encerrada_em is not null and u.papel <> 'admin' then raise exception 'SEM_PERMISSAO'; end if;
    delete from manob_manobras where id = m.id;
  else raise exception 'MANOB_DADOS';
  end if;
  return jsonb_build_object('id', coalesce(v_id, f.id));
exception when unique_violation then raise exception 'MANOB_OCUPADA';
end $$;
