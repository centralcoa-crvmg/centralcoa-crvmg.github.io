-- Monit RPM: o último monit importado fica salvo para todos (04/12/2026). Migração "molh_monit_atual".
-- Quem importa manda as leituras já lidas e compactadas (gzip + base64) em partes; ao publicar, vira o monit atual
-- do ambiente e as partes antigas são apagadas. Qualquer usuário logado lê (a aba Monit é de todos).
-- Ambiente 'teste' separado do 'oficial' (a base de teste só grava no 'teste').
create table if not exists public.molh_monit_partes(
  ambiente text not null check (ambiente in ('oficial','teste')),
  versao uuid not null,
  parte int not null check (parte between 0 and 99),
  dados text not null,
  criado_em timestamptz not null default now(),
  primary key (ambiente, versao, parte));
create table if not exists public.molh_monit_atual(
  ambiente text primary key check (ambiente in ('oficial','teste')),
  versao uuid not null,
  partes int not null,
  tamanho int not null,
  meta jsonb not null,
  importado_por bigint,
  importado_por_nome text,
  importado_em timestamptz not null default now());
alter table public.molh_monit_partes enable row level security;
alter table public.molh_monit_atual enable row level security;

create or replace function public.molh_monit_parte_salvar(p_token text, p_ambiente text, p_versao uuid, p_parte int, p_dados text)
returns void language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  if p_ambiente not in ('oficial','teste') then raise exception 'AMBIENTE_INVALIDO'; end if;
  if p_parte is null or p_parte < 0 or p_parte > 99 or p_dados is null or length(p_dados) > 3000000 then raise exception 'MONIT_PARTE_INVALIDA'; end if;
  insert into molh_monit_partes(ambiente, versao, parte, dados) values (p_ambiente, p_versao, p_parte, p_dados)
    on conflict (ambiente, versao, parte) do update set dados = excluded.dados, criado_em = now();
  -- limpa envios que ficaram pela metade há mais de 1 dia
  delete from molh_monit_partes p where p.ambiente = p_ambiente and p.criado_em < now() - interval '1 day'
    and p.versao <> coalesce((select a.versao from molh_monit_atual a where a.ambiente = p_ambiente), '00000000-0000-0000-0000-000000000000'::uuid);
end $$;

create or replace function public.molh_monit_publicar(p_token text, p_ambiente text, p_versao uuid, p_partes int, p_meta jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; n int; tam int;
begin
  u := molh__sessao(p_token);
  if p_ambiente not in ('oficial','teste') then raise exception 'AMBIENTE_INVALIDO'; end if;
  select count(*), coalesce(sum(length(dados)),0) into n, tam from molh_monit_partes where ambiente = p_ambiente and versao = p_versao and parte < p_partes;
  if p_partes is null or p_partes < 1 or n <> p_partes then raise exception 'MONIT_PARTES_FALTANDO'; end if;
  insert into molh_monit_atual(ambiente, versao, partes, tamanho, meta, importado_por, importado_por_nome, importado_em)
    values (p_ambiente, p_versao, p_partes, tam, coalesce(p_meta,'{}'::jsonb), u.id, u.nome, now())
    on conflict (ambiente) do update set versao = excluded.versao, partes = excluded.partes, tamanho = excluded.tamanho, meta = excluded.meta,
      importado_por = excluded.importado_por, importado_por_nome = excluded.importado_por_nome, importado_em = excluded.importado_em;
  -- apaga as partes velhas (as de outros envios recentes ficam, caso alguém esteja importando ao mesmo tempo)
  delete from molh_monit_partes where ambiente = p_ambiente and ((versao = p_versao and parte >= p_partes) or (versao <> p_versao and criado_em < now() - interval '10 minutes'));
  return jsonb_build_object('versao', p_versao, 'importado_por_nome', u.nome, 'importado_em', now());
end $$;

create or replace function public.molh_monit_atual(p_token text, p_ambiente text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; r molh_monit_atual;
begin
  u := molh__sessao(p_token);
  select * into r from molh_monit_atual where ambiente = p_ambiente;
  if not found then return null; end if;
  return jsonb_build_object('versao', r.versao, 'partes', r.partes, 'tamanho', r.tamanho, 'meta', r.meta,
    'importado_por_nome', r.importado_por_nome, 'importado_em', r.importado_em);
end $$;

create or replace function public.molh_monit_parte(p_token text, p_ambiente text, p_versao uuid, p_parte int)
returns text language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; d text;
begin
  u := molh__sessao(p_token);
  select dados into d from molh_monit_partes where ambiente = p_ambiente and versao = p_versao and parte = p_parte;
  if d is null then raise exception 'MONIT_PARTE_NAO_ENCONTRADA'; end if;
  return d;
end $$;

revoke all on function public.molh_monit_parte_salvar(text,text,uuid,int,text) from public;
revoke all on function public.molh_monit_publicar(text,text,uuid,int,jsonb) from public;
revoke all on function public.molh_monit_atual(text,text) from public;
revoke all on function public.molh_monit_parte(text,text,uuid,int) from public;
grant execute on function public.molh_monit_parte_salvar(text,text,uuid,int,text) to anon, authenticated;
grant execute on function public.molh_monit_publicar(text,text,uuid,int,jsonb) to anon, authenticated;
grant execute on function public.molh_monit_atual(text,text) to anon, authenticated;
grant execute on function public.molh_monit_parte(text,text,uuid,int) to anon, authenticated;
