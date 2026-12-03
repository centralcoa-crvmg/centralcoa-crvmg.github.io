-- Ocorrências identificadas fora do sistema de fadiga (vídeos do cartão de memória).
-- Aplicada no Supabase em 03/12/2026 (migração "molh_ocorrencias_video").
-- ambiente separa os registros da base de teste ('teste') dos do sistema oficial ('oficial').
create table public.molh_ocorrencias (
  id bigint generated always as identity primary key,
  ambiente text not null default 'oficial' check (ambiente in ('oficial','teste')),
  ano int not null,
  seq int not null,
  numero text generated always as ('OC-' || ano::text || '-' || lpad(seq::text, 4, '0')) stored,
  frota text not null,
  ocorrido_em timestamptz not null,
  frente text not null default '',
  turno text not null default '',
  operador text not null default '',
  tipo text not null,
  descricao text not null default '',
  origem text not null default 'Cartão de memória',
  cartao_lido_em date,
  fadiga_numero text not null default '',
  motivo_fora text not null default '',
  video_id text, video_url text, video_nome text,
  video_local text not null default '',
  etapa text not null default 'identificada'
    check (etapa in ('identificada','analise','tratativa','rh','aplicada','encerrada','descartada')),
  etapa_desde timestamptz not null default now(),
  responsavel text not null default '',
  medida text not null default '',
  prazo date,
  rh_enviado_em date,
  rh_protocolo text not null default '',
  rh_retorno text not null default '',
  ciencia_em date,
  motivo_descarte text not null default '',
  criado_em timestamptz not null default now(),
  criado_por text not null default '',
  atualizado_em timestamptz,
  atualizado_por text,
  unique (ambiente, ano, seq)
);
create index molh_ocorrencias_amb_quando on public.molh_ocorrencias (ambiente, ocorrido_em desc);

create table public.molh_ocorrencias_hist (
  id bigint generated always as identity primary key,
  ocorrencia_id bigint not null references public.molh_ocorrencias(id) on delete cascade,
  etapa text not null,
  obs text not null default '',
  quando timestamptz not null default now(),
  por text not null default ''
);
create index molh_ocorrencias_hist_oc on public.molh_ocorrencias_hist (ocorrencia_id);

alter table public.molh_ocorrencias enable row level security;
alter table public.molh_ocorrencias_hist enable row level security;
revoke all on public.molh_ocorrencias, public.molh_ocorrencias_hist from anon, authenticated;

-- quem pode usar as ocorrências (por enquanto só admin)
create or replace function public.molh__oc_usuario(p_token text, p_ambiente text)
returns molh_usuarios language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  if u.papel <> 'admin' then raise exception 'SEM_PERMISSAO'; end if;
  if p_ambiente not in ('oficial','teste') then raise exception 'AMBIENTE_INVALIDO'; end if;
  return u;
end $$;

create or replace function public.molh_oc_lista(p_token text, p_ambiente text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__oc_usuario(p_token, p_ambiente);
  return jsonb_build_object(
    'agora', now(),
    'frentes', (select coalesce(jsonb_agg(f.nome order by f.ordem), '[]'::jsonb) from molh_cam_frentes f),
    'ocorrencias', (select coalesce(jsonb_agg(
        to_jsonb(o) - 'ambiente' || jsonb_build_object('hist', (
          select coalesce(jsonb_agg(jsonb_build_object('etapa',h.etapa,'obs',h.obs,'quando',h.quando,'por',h.por) order by h.quando, h.id), '[]'::jsonb)
          from molh_ocorrencias_hist h where h.ocorrencia_id = o.id))
        order by o.ocorrido_em desc, o.id desc), '[]'::jsonb)
      from molh_ocorrencias o where o.ambiente = p_ambiente));
end $$;

create or replace function public.molh_oc_salvar(p_token text, p_ambiente text, p_id bigint, p_dados jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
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
    insert into molh_ocorrencias (ambiente, ano, seq, frota, ocorrido_em, frente, turno, operador, tipo, descricao, origem,
        cartao_lido_em, fadiga_numero, motivo_fora, video_local, criado_por)
      values (p_ambiente, v_ano, v_seq, trim(p_dados->>'frota'), v_quando, coalesce(p_dados->>'frente',''), coalesce(p_dados->>'turno',''),
        trim(coalesce(p_dados->>'operador','')), p_dados->>'tipo', coalesce(p_dados->>'descricao',''), coalesce(nullif(p_dados->>'origem',''),'Cartão de memória'),
        nullif(p_dados->>'cartao_lido_em','')::date, coalesce(p_dados->>'fadiga_numero',''), coalesce(p_dados->>'motivo_fora',''),
        coalesce(p_dados->>'video_local',''), u.nome)
      returning * into o;
    insert into molh_ocorrencias_hist (ocorrencia_id, etapa, obs, por) values (o.id, 'identificada', 'Ocorrência registrada', u.nome);
  else
    select * into o from molh_ocorrencias where id = p_id and ambiente = p_ambiente for update;
    if o.id is null then raise exception 'NAO_ENCONTRADO'; end if;
    update molh_ocorrencias set frota = trim(p_dados->>'frota'), ocorrido_em = v_quando, frente = coalesce(p_dados->>'frente',''),
        turno = coalesce(p_dados->>'turno',''), operador = trim(coalesce(p_dados->>'operador','')), tipo = p_dados->>'tipo',
        descricao = coalesce(p_dados->>'descricao',''), origem = coalesce(nullif(p_dados->>'origem',''),'Cartão de memória'),
        cartao_lido_em = nullif(p_dados->>'cartao_lido_em','')::date, fadiga_numero = coalesce(p_dados->>'fadiga_numero',''),
        motivo_fora = coalesce(p_dados->>'motivo_fora',''), video_local = coalesce(p_dados->>'video_local',''),
        atualizado_em = now(), atualizado_por = u.nome
      where id = o.id returning * into o;
    insert into molh_ocorrencias_hist (ocorrencia_id, etapa, obs, por) values (o.id, o.etapa, 'Dados da ocorrência editados', u.nome);
  end if;
  return jsonb_build_object('id', o.id, 'numero', o.numero);
end $$;

create or replace function public.molh_oc_etapa(p_token text, p_ambiente text, p_id bigint, p_etapa text, p_dados jsonb, p_obs text)
returns void language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; o molh_ocorrencias; d jsonb := coalesce(p_dados, '{}'::jsonb);
begin
  u := molh__oc_usuario(p_token, p_ambiente);
  if p_etapa not in ('identificada','analise','tratativa','rh','aplicada','encerrada','descartada') then raise exception 'ETAPA_INVALIDA'; end if;
  select * into o from molh_ocorrencias where id = p_id and ambiente = p_ambiente for update;
  if o.id is null then raise exception 'NAO_ENCONTRADO'; end if;
  if p_etapa = 'descartada' and coalesce(trim(d->>'motivo_descarte'),'') = '' then raise exception 'OC_SEM_MOTIVO_DESCARTE'; end if;
  update molh_ocorrencias set
      etapa = p_etapa,
      etapa_desde = case when p_etapa <> o.etapa then now() else etapa_desde end,
      responsavel = case when d ? 'responsavel' then coalesce(d->>'responsavel','') else responsavel end,
      medida = case when d ? 'medida' then coalesce(d->>'medida','') else medida end,
      prazo = case when d ? 'prazo' then nullif(d->>'prazo','')::date else prazo end,
      rh_enviado_em = case when d ? 'rh_enviado_em' then nullif(d->>'rh_enviado_em','')::date else rh_enviado_em end,
      rh_protocolo = case when d ? 'rh_protocolo' then coalesce(d->>'rh_protocolo','') else rh_protocolo end,
      rh_retorno = case when d ? 'rh_retorno' then coalesce(d->>'rh_retorno','') else rh_retorno end,
      ciencia_em = case when d ? 'ciencia_em' then nullif(d->>'ciencia_em','')::date else ciencia_em end,
      motivo_descarte = case when d ? 'motivo_descarte' then coalesce(d->>'motivo_descarte','') else motivo_descarte end,
      atualizado_em = now(), atualizado_por = u.nome
    where id = o.id;
  insert into molh_ocorrencias_hist (ocorrencia_id, etapa, obs, por) values (o.id, p_etapa, coalesce(p_obs,''), u.nome);
end $$;

create or replace function public.molh_oc_video(p_token text, p_ambiente text, p_id bigint, p_video_id text, p_video_url text, p_video_nome text)
returns void language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; o molh_ocorrencias;
begin
  u := molh__oc_usuario(p_token, p_ambiente);
  select * into o from molh_ocorrencias where id = p_id and ambiente = p_ambiente for update;
  if o.id is null then raise exception 'NAO_ENCONTRADO'; end if;
  update molh_ocorrencias set video_id = nullif(p_video_id,''), video_url = nullif(p_video_url,''), video_nome = nullif(p_video_nome,''),
      atualizado_em = now(), atualizado_por = u.nome where id = o.id;
  insert into molh_ocorrencias_hist (ocorrencia_id, etapa, obs, por)
    values (o.id, o.etapa, case when coalesce(p_video_id,'') = '' then 'Vídeo removido' else 'Vídeo anexado: ' || coalesce(p_video_nome,'') end, u.nome);
end $$;

-- só registros da base de teste podem ser apagados; no oficial a ocorrência é descartada, nunca apagada
create or replace function public.molh_oc_excluir(p_token text, p_ambiente text, p_id bigint)
returns text language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; o molh_ocorrencias;
begin
  u := molh__oc_usuario(p_token, p_ambiente);
  if p_ambiente <> 'teste' then raise exception 'SO_TESTE'; end if;
  delete from molh_ocorrencias where id = p_id and ambiente = 'teste' returning * into o;
  if o.id is null then raise exception 'NAO_ENCONTRADO'; end if;
  return o.video_id;
end $$;

-- usada pela ponte do Google Drive (Apps Script) para conferir o login antes de salvar ou apagar um vídeo
create or replace function public.molh_oc_ponte(p_token text, p_ambiente text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__oc_usuario(p_token, p_ambiente);
  return jsonb_build_object('ok', true, 'nome', u.nome, 'papel', u.papel, 'ambiente', p_ambiente);
end $$;

revoke all on function public.molh__oc_usuario(text,text) from public, anon, authenticated;
grant execute on function public.molh_oc_lista(text,text), public.molh_oc_salvar(text,text,bigint,jsonb),
  public.molh_oc_etapa(text,text,bigint,text,jsonb,text), public.molh_oc_video(text,text,bigint,text,text,text),
  public.molh_oc_excluir(text,text,bigint), public.molh_oc_ponte(text,text) to anon, authenticated;
