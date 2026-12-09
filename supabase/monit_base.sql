-- Monit RPM: frotas na BASE ou na MAQNELSON ficam fora do relatório (09/12/2026, pedido do usuário).
-- A planilha de disponibilidade (Google Drive, lida a cada 5 min pela função disp-coleta) tem na coluna D ("CÓDIGO")
-- o código da frente (9422, 9400...) ou o lugar onde a frota está: "BASE" ou "MAQNELSON". A coleta passa a guardar esse
-- valor em disp_maquina_atual.local, e este gatilho guarda as mudanças (desde / até) em disp_local_hist, para a aba Monit
-- tirar só as leituras do período em que a frota estava lá. Antes do começo do histórico vale a primeira situação vista.
-- Migração "disp_local_base_maqnelson". Só leitura para a Central; não grava nada por ambiente.

alter table public.disp_maquina_atual add column if not exists local text;

create table if not exists public.disp_local_hist (
  id bigserial primary key,
  tipo text not null, frota int not null,
  local text not null,
  desde timestamptz not null, ate timestamptz,
  visto_em timestamptz not null default now());
create index if not exists disp_local_hist_frota on public.disp_local_hist (frota, desde desc);
create unique index if not exists disp_local_hist_aberto on public.disp_local_hist (tipo, frota) where ate is null;
alter table public.disp_local_hist enable row level security;

create or replace function public.disp__local_lote()
returns trigger language plpgsql security definer set search_path to 'public' as $$
declare agora timestamptz;
begin
  select max(atualizado_em) into agora from novos;
  if agora is null then return null; end if;
  -- um lugar por frota (a mesma frota pode aparecer em duas frentes): BASE/MAQNELSON vence o código da frente
  -- fecha o lugar que mudou ou a frota que saiu da planilha
  with l as (select distinct on (n.tipo, n.frota) n.tipo, n.frota, upper(btrim(n.local)) as local from novos n
              where n.local is not null and btrim(n.local) <> '' order by n.tipo, n.frota, (upper(btrim(n.local)) ~ '^[0-9]+$'))
  update disp_local_hist h set ate = agora
   where h.ate is null and not exists (select 1 from l where l.tipo = h.tipo and l.frota = h.frota and l.local = h.local);
  -- abre o lugar novo; o que continua igual só renova o "visto em"
  with l as (select distinct on (n.tipo, n.frota) n.tipo, n.frota, upper(btrim(n.local)) as local from novos n
              where n.local is not null and btrim(n.local) <> '' order by n.tipo, n.frota, (upper(btrim(n.local)) ~ '^[0-9]+$'))
  insert into disp_local_hist (tipo, frota, local, desde, visto_em)
  select l.tipo, l.frota, l.local, agora, agora from l
   where not exists (select 1 from disp_local_hist h where h.ate is null and h.tipo = l.tipo and h.frota = l.frota);
  update disp_local_hist h set visto_em = agora where h.ate is null and h.visto_em < agora;
  return null;
exception when others then
  -- nunca derruba a coleta por causa do histórico
  raise warning 'disp__local_lote: %', sqlerrm;
  return null;
end $$;
revoke all on function public.disp__local_lote() from public, anon, authenticated;

drop trigger if exists disp_maquina_atual_local on public.disp_maquina_atual;
create trigger disp_maquina_atual_local after insert on public.disp_maquina_atual
  referencing new table as novos for each statement execute function public.disp__local_lote();

-- para a aba Monit: períodos em que cada frota esteve num lugar que não é código de frente (BASE, MAQNELSON...)
-- dentro do intervalo do monit, a primeira situação vista de cada frota (vale para antes do começo do histórico)
-- e a última atualização da planilha.
create or replace function public.molh_monit_locais(p_token text, p_ambiente text, p_ini timestamptz, p_fim timestamptz)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  return jsonb_build_object(
    'atualizado_em', (select max(atualizado_em) from disp_maquina_atual),
    'ultima_coleta', (select jsonb_build_object('em', executado_em, 'ok', ok) from disp_coleta_log order by executado_em desc limit 1),
    'inicio', (select min(desde) from disp_local_hist),
    'periodos', coalesce((select jsonb_agg(jsonb_build_object('tipo', h.tipo, 'frota', h.frota, 'local', h.local, 'desde', h.desde, 'ate', h.ate)
        order by h.frota, h.desde)
      from disp_local_hist h
     where h.local !~ '^[0-9]+$' and h.desde <= p_fim and coalesce(h.ate, 'infinity'::timestamptz) >= p_ini), '[]'),
    'primeiro', coalesce((select jsonb_agg(jsonb_build_object('tipo', p.tipo, 'frota', p.frota, 'local', p.local, 'desde', p.desde))
      from (select distinct on (tipo, frota) tipo, frota, local, desde from disp_local_hist order by tipo, frota, desde) p
     where p.local !~ '^[0-9]+$'), '[]'));
end $$;
revoke all on function public.molh_monit_locais(text,text,timestamptz,timestamptz) from public;
grant execute on function public.molh_monit_locais(text,text,timestamptz,timestamptz) to anon, authenticated;
