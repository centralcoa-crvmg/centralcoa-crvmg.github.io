-- Contingência de cargas (07/12/2026). Migração "molh_contingencias".
-- Quando o sistema da cana fica sem a informação de quem carregou o caminhão, a Central gera a contingência:
-- escolhe 2 colhedoras e 4 transbordos da frente por rateio (quem foi menos usado no dia primeiro), tirando as frotas
-- em manutenção no intervalo (planilha de disponibilidade do Google Drive, lida a cada 5 min pela função disp-coleta)
-- e traz o operador de cada uma pelo monit. O número da contingência é do dia e zera à meia-noite (horário de Brasília).
-- ambiente separa o oficial da base de teste.

-- ===== histórico da situação de cada máquina (planilha de disponibilidade) =====
-- A coleta de 5 em 5 minutos apaga e regrava disp_maquina_atual. Este gatilho guarda as mudanças de situação
-- (OK, MAN, PREV, REF, OPE) com o início e o fim, para saber se a frota estava em manutenção num intervalo passado.
create table if not exists public.disp_maquina_hist (
  id bigserial primary key,
  tipo text not null, frota int not null, frente int,
  status text not null, motivo text,
  desde timestamptz not null, ate timestamptz,
  visto_em timestamptz not null default now());
create index if not exists disp_maquina_hist_frota on public.disp_maquina_hist (frota, desde desc);
create unique index if not exists disp_maquina_hist_aberto on public.disp_maquina_hist (tipo, frota, coalesce(frente, -1)) where ate is null;
alter table public.disp_maquina_hist enable row level security;

create or replace function public.disp__hist_lote()
returns trigger language plpgsql security definer set search_path to 'public' as $$
declare agora timestamptz;
begin
  select max(atualizado_em) into agora from novos;
  if agora is null then return null; end if;
  -- fecha a situação que mudou ou a frota que saiu da planilha (a parada nova começa no "parada desde", se houver)
  update disp_maquina_hist h set ate = greatest(h.desde, least(agora, coalesce(
      (select case when n.status <> 'OK' and n.parada_desde is not null then n.parada_desde end
         from novos n where n.tipo = h.tipo and n.frota = h.frota and n.frente is not distinct from h.frente limit 1), agora)))
   where h.ate is null
     and not exists (select 1 from novos n where n.tipo = h.tipo and n.frota = h.frota
                       and n.frente is not distinct from h.frente and n.status = h.status);
  -- abre a situação nova
  insert into disp_maquina_hist (tipo, frota, frente, status, motivo, desde, visto_em)
  select distinct on (n.tipo, n.frota, n.frente) n.tipo, n.frota, n.frente, n.status, n.motivo,
         case when n.status <> 'OK' and n.parada_desde is not null and n.parada_desde < n.atualizado_em
              then greatest(n.parada_desde, coalesce((select max(h.ate) from disp_maquina_hist h
                     where h.tipo = n.tipo and h.frota = n.frota and h.frente is not distinct from n.frente), n.parada_desde))
              else n.atualizado_em end,
         n.atualizado_em
    from novos n
   where not exists (select 1 from disp_maquina_hist h where h.ate is null and h.tipo = n.tipo and h.frota = n.frota
                       and h.frente is not distinct from n.frente);
  -- mesma situação: só acompanha o motivo
  update disp_maquina_hist h set motivo = n.motivo, visto_em = n.atualizado_em
    from novos n
   where h.ate is null and h.tipo = n.tipo and h.frota = n.frota and h.frente is not distinct from n.frente
     and h.status = n.status and h.motivo is distinct from n.motivo;
  return null;
exception when others then
  -- nunca derruba a coleta por causa do histórico
  raise warning 'disp__hist_lote: %', sqlerrm;
  return null;
end $$;
revoke all on function public.disp__hist_lote() from public, anon, authenticated;

drop trigger if exists disp_maquina_atual_hist on public.disp_maquina_atual;
create trigger disp_maquina_atual_hist after insert on public.disp_maquina_atual
  referencing new table as novos for each statement execute function public.disp__hist_lote();

-- ponto de partida do histórico: a situação atual (a parada começa no "parada desde" da planilha)
insert into public.disp_maquina_hist (tipo, frota, frente, status, motivo, desde, visto_em)
select a.tipo, a.frota, a.frente, a.status, a.motivo,
       case when a.status <> 'OK' and a.parada_desde is not null and a.parada_desde < a.atualizado_em then a.parada_desde else a.atualizado_em end,
       a.atualizado_em
  from public.disp_maquina_atual a
 where not exists (select 1 from public.disp_maquina_hist h where h.ate is null and h.tipo = a.tipo and h.frota = a.frota
                     and h.frente is not distinct from a.frente);

-- ===== contingências =====
create table if not exists public.molh_contingencias (
  id bigserial primary key,
  ambiente text not null default 'oficial' check (ambiente in ('oficial','teste')),
  dia date not null,                       -- dia (Brasília) em que foi gerada: o contador zera à meia-noite
  frente int not null,
  numero int not null,                     -- nº da contingência no dia, na frente
  numero_dia int not null,                 -- nº no dia, todas as frentes
  carga_ini timestamptz not null, carga_fim timestamptz not null,
  caminhao text not null default '', motorista text not null default '', ordem_corte text not null default '',
  fazenda text not null default '', motivo text not null default '', obs text not null default '',
  maquinas jsonb not null default '[]',    -- [{tipo:"Colhedora"|"Transbordo", frota, operador, minutos}]
  descartadas jsonb not null default '[]', -- [{tipo, frota, motivo}]
  monit jsonb,                             -- de onde vieram os operadores: {arqs, t0, t1, importado_por, importado_em}
  criado_em timestamptz not null default now(), criado_por bigint, criado_por_nome text not null default '',
  excluido_em timestamptz, excluido_por text,
  unique (ambiente, dia, frente, numero),
  unique (ambiente, dia, numero_dia));
create index if not exists molh_contingencias_amb_dia on public.molh_contingencias (ambiente, dia desc, frente);
alter table public.molh_contingencias enable row level security;

create or replace function public.molh__cont_usuario(p_token text, p_ambiente text, p_gravar boolean)
returns molh_usuarios language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  if p_ambiente not in ('oficial','teste') then raise exception 'AMBIENTE_INVALIDO'; end if;
  if p_gravar and u.papel not in ('operador','admin') then raise exception 'SEM_PERMISSAO'; end if;
  return u;
end $$;
revoke all on function public.molh__cont_usuario(text,text,boolean) from public, anon, authenticated;

-- lista: contingências entre p_de e p_ate (padrão: últimos 30 dias) e o dia de hoje no horário de Brasília
create or replace function public.molh_cont_lista(p_token text, p_ambiente text, p_de date default null, p_ate date default null)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; hoje date := (now() at time zone 'America/Sao_Paulo')::date;
begin
  u := molh__cont_usuario(p_token, p_ambiente, false);
  return jsonb_build_object('hoje', hoje, 'agora', now(),
    'registros', coalesce((select jsonb_agg(to_jsonb(c) - 'ambiente' order by c.dia desc, c.numero_dia desc)
      from molh_contingencias c where c.ambiente = p_ambiente
       and c.dia between coalesce(p_de, hoje - 30) and coalesce(p_ate, hoje)), '[]'));
end $$;

-- grava: o número sai aqui, dentro de uma trava por dia, para duas pessoas ao mesmo tempo não pegarem o mesmo
create or replace function public.molh_cont_salvar(p_token text, p_ambiente text, p_dados jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; d jsonb := coalesce(p_dados,'{}'::jsonb); hoje date := (now() at time zone 'America/Sao_Paulo')::date;
  v_fr int; v_ini timestamptz; v_fim timestamptz; v_n int; v_nd int; r molh_contingencias;
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  v_fr := nullif(d->>'frente','')::int;
  if v_fr is null then raise exception 'CONT_SEM_FRENTE'; end if;
  v_ini := nullif(d->>'carga_ini','')::timestamptz; v_fim := nullif(d->>'carga_fim','')::timestamptz;
  if v_ini is null or v_fim is null or v_fim < v_ini then raise exception 'CONT_SEM_HORARIO'; end if;
  if jsonb_typeof(d->'maquinas') <> 'array' or jsonb_array_length(d->'maquinas') = 0 then raise exception 'CONT_SEM_MAQUINAS'; end if;
  perform pg_advisory_xact_lock(hashtext('molh_contingencias|' || p_ambiente || '|' || hoje));
  select coalesce(max(numero),0) + 1 into v_n from molh_contingencias where ambiente = p_ambiente and dia = hoje and frente = v_fr;
  select coalesce(max(numero_dia),0) + 1 into v_nd from molh_contingencias where ambiente = p_ambiente and dia = hoje;
  insert into molh_contingencias (ambiente, dia, frente, numero, numero_dia, carga_ini, carga_fim, caminhao, motorista, ordem_corte,
      fazenda, motivo, obs, maquinas, descartadas, monit, criado_por, criado_por_nome)
  values (p_ambiente, hoje, v_fr, v_n, v_nd, v_ini, v_fim, left(coalesce(d->>'caminhao',''),20), left(coalesce(d->>'motorista',''),30),
      left(coalesce(d->>'ordem_corte',''),30), left(coalesce(d->>'fazenda',''),40), left(coalesce(d->>'motivo',''),120), left(coalesce(d->>'obs',''),300),
      d->'maquinas', coalesce(d->'descartadas','[]'::jsonb), d->'monit', u.id, coalesce(u.nome, u.usuario))
  returning * into r;
  return to_jsonb(r) - 'ambiente';
end $$;

-- exclui (fica marcada e sai do contador; o número não é reaproveitado)
create or replace function public.molh_cont_excluir(p_token text, p_ambiente text, p_id bigint)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  update molh_contingencias set excluido_em = now(), excluido_por = coalesce(u.nome, u.usuario)
   where id = p_id and ambiente = p_ambiente and excluido_em is null;
  if not found then raise exception 'NAO_ENCONTRADO'; end if;
  return jsonb_build_object('ok', true);
end $$;

-- situação das máquinas na planilha de disponibilidade: a atual e a manutenção (MAN, PREV ou REF) no intervalo
create or replace function public.molh_cont_disp(p_token text, p_ambiente text, p_ini timestamptz, p_fim timestamptz)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__cont_usuario(p_token, p_ambiente, false);
  return jsonb_build_object(
    'atualizado_em', (select max(atualizado_em) from disp_maquina_atual),
    'ultima_coleta', (select jsonb_build_object('em', executado_em, 'ok', ok, 'arquivo_modificado', arquivo_modificado)
                        from disp_coleta_log order by executado_em desc limit 1),
    'maquinas', coalesce((select jsonb_agg(jsonb_build_object('tipo', a.tipo, 'frota', a.frota, 'frente', a.frente, 'status', a.status,
        'parada_desde', a.parada_desde, 'motivo', a.motivo) order by a.frente, a.tipo, a.frota) from disp_maquina_atual a), '[]'),
    'manutencao', coalesce((select jsonb_agg(jsonb_build_object('tipo', h.tipo, 'frota', h.frota, 'frente', h.frente, 'status', h.status,
        'motivo', h.motivo, 'desde', h.desde, 'ate', h.ate) order by h.frota, h.desde)
      from disp_maquina_hist h
     where h.status in ('MAN','PREV','REF') and h.desde <= p_fim and coalesce(h.ate, 'infinity'::timestamptz) >= p_ini), '[]'));
end $$;

revoke all on function public.molh_cont_lista(text,text,date,date) from public;
revoke all on function public.molh_cont_salvar(text,text,jsonb) from public;
revoke all on function public.molh_cont_excluir(text,text,bigint) from public;
revoke all on function public.molh_cont_disp(text,text,timestamptz,timestamptz) from public;
grant execute on function public.molh_cont_lista(text,text,date,date) to anon, authenticated;
grant execute on function public.molh_cont_salvar(text,text,jsonb) to anon, authenticated;
grant execute on function public.molh_cont_excluir(text,text,bigint) to anon, authenticated;
grant execute on function public.molh_cont_disp(text,text,timestamptz,timestamptz) to anon, authenticated;

-- ===== ordem de corte e fazenda de cada frente (pré-preenchimento, 07/12/2026) =====
-- Guardadas no sistema (iguais para todos): a contingência já abre com elas. Salvar uma contingência com outra ordem
-- de corte ou fazenda atualiza o padrão da frente.
create table if not exists public.molh_cont_frentes (
  ambiente text not null check (ambiente in ('oficial','teste')),
  frente int not null,
  ordem_corte text not null default '', fazenda text not null default '',
  atualizado_em timestamptz not null default now(), atualizado_por text not null default '',
  primary key (ambiente, frente));
alter table public.molh_cont_frentes enable row level security;

create or replace function public.molh__cont_frente_gravar(p_ambiente text, p_frente int, p_oc text, p_faz text, p_nome text)
returns void language plpgsql security definer set search_path to 'public' as $$
begin
  insert into molh_cont_frentes (ambiente, frente, ordem_corte, fazenda, atualizado_em, atualizado_por)
  values (p_ambiente, p_frente, left(coalesce(p_oc,''),30), left(coalesce(p_faz,''),40), now(), coalesce(p_nome,''))
  on conflict (ambiente, frente) do update set ordem_corte = excluded.ordem_corte, fazenda = excluded.fazenda,
    atualizado_em = now(), atualizado_por = excluded.atualizado_por
  where molh_cont_frentes.ordem_corte is distinct from excluded.ordem_corte or molh_cont_frentes.fazenda is distinct from excluded.fazenda;
end $$;
revoke all on function public.molh__cont_frente_gravar(text,int,text,text,text) from public, anon, authenticated;

create or replace function public.molh_cont_frente_salvar(p_token text, p_ambiente text, p_frente int, p_ordem_corte text, p_fazenda text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  if p_frente is null then raise exception 'CONT_SEM_FRENTE'; end if;
  perform molh__cont_frente_gravar(p_ambiente, p_frente, trim(coalesce(p_ordem_corte,'')), trim(coalesce(p_fazenda,'')), coalesce(u.nome, u.usuario));
  return coalesce((select jsonb_agg(to_jsonb(f) - 'ambiente' order by f.frente) from molh_cont_frentes f where f.ambiente = p_ambiente), '[]');
end $$;
revoke all on function public.molh_cont_frente_salvar(text,text,int,text,text) from public;
grant execute on function public.molh_cont_frente_salvar(text,text,int,text,text) to anon, authenticated;

-- a lista passa a levar os padrões das frentes
create or replace function public.molh_cont_lista(p_token text, p_ambiente text, p_de date default null, p_ate date default null)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; hoje date := (now() at time zone 'America/Sao_Paulo')::date;
begin
  u := molh__cont_usuario(p_token, p_ambiente, false);
  return jsonb_build_object('hoje', hoje, 'agora', now(),
    'frentes', coalesce((select jsonb_agg(to_jsonb(f) - 'ambiente' order by f.frente) from molh_cont_frentes f where f.ambiente = p_ambiente), '[]'),
    'registros', coalesce((select jsonb_agg(to_jsonb(c) - 'ambiente' order by c.dia desc, c.numero_dia desc)
      from molh_contingencias c where c.ambiente = p_ambiente
       and c.dia between coalesce(p_de, hoje - 30) and coalesce(p_ate, hoje)), '[]'));
end $$;

-- salvar a contingência também atualiza o padrão da frente (ordem de corte e fazenda)
create or replace function public.molh_cont_salvar(p_token text, p_ambiente text, p_dados jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; d jsonb := coalesce(p_dados,'{}'::jsonb); hoje date := (now() at time zone 'America/Sao_Paulo')::date;
  v_fr int; v_ini timestamptz; v_fim timestamptz; v_n int; v_nd int; r molh_contingencias;
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  v_fr := nullif(d->>'frente','')::int;
  if v_fr is null then raise exception 'CONT_SEM_FRENTE'; end if;
  v_ini := nullif(d->>'carga_ini','')::timestamptz; v_fim := nullif(d->>'carga_fim','')::timestamptz;
  if v_ini is null or v_fim is null or v_fim < v_ini then raise exception 'CONT_SEM_HORARIO'; end if;
  if jsonb_typeof(d->'maquinas') <> 'array' or jsonb_array_length(d->'maquinas') = 0 then raise exception 'CONT_SEM_MAQUINAS'; end if;
  perform pg_advisory_xact_lock(hashtext('molh_contingencias|' || p_ambiente || '|' || hoje));
  select coalesce(max(numero),0) + 1 into v_n from molh_contingencias where ambiente = p_ambiente and dia = hoje and frente = v_fr;
  select coalesce(max(numero_dia),0) + 1 into v_nd from molh_contingencias where ambiente = p_ambiente and dia = hoje;
  insert into molh_contingencias (ambiente, dia, frente, numero, numero_dia, carga_ini, carga_fim, caminhao, motorista, ordem_corte,
      fazenda, motivo, obs, maquinas, descartadas, monit, criado_por, criado_por_nome)
  values (p_ambiente, hoje, v_fr, v_n, v_nd, v_ini, v_fim, left(coalesce(d->>'caminhao',''),20), left(coalesce(d->>'motorista',''),30),
      left(coalesce(d->>'ordem_corte',''),30), left(coalesce(d->>'fazenda',''),40), left(coalesce(d->>'motivo',''),120), left(coalesce(d->>'obs',''),300),
      d->'maquinas', coalesce(d->'descartadas','[]'::jsonb), d->'monit', u.id, coalesce(u.nome, u.usuario))
  returning * into r;
  if r.ordem_corte <> '' or r.fazenda <> '' then
    perform molh__cont_frente_gravar(p_ambiente, v_fr, r.ordem_corte, r.fazenda, coalesce(u.nome, u.usuario));
  end if;
  return to_jsonb(r) - 'ambiente';
end $$;

-- ===== turnos por frente (07/12/2026) =====
-- Cada frente troca de turno num horário (F1 05:20/13:20/21:20, F2 06:20/14:20/22:20...): guarda-se a 1ª troca do dia
-- (turno A); B e C são 8 e 16 horas depois. A contingência guarda o turno da carga; sem leitura no monit no horário,
-- o operador vem do monit do turno.
alter table public.molh_cont_frentes add column if not exists troca_turno text not null default '';
alter table public.molh_contingencias add column if not exists turno text not null default '';
alter table public.molh_contingencias add column if not exists turno_ini timestamptz;
insert into public.molh_cont_frentes (ambiente, frente, troca_turno, atualizado_por)
values ('oficial',1,'05:20','Central COA'),('oficial',2,'06:20','Central COA'),('teste',1,'05:20','Central COA'),('teste',2,'06:20','Central COA')
on conflict (ambiente, frente) do update set troca_turno = excluded.troca_turno where public.molh_cont_frentes.troca_turno = '';

drop function if exists public.molh_cont_frente_salvar(text,text,int,text,text);
create or replace function public.molh_cont_frente_salvar(p_token text, p_ambiente text, p_frente int, p_ordem_corte text, p_fazenda text, p_troca_turno text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; v_t text := trim(coalesce(p_troca_turno,''));
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  if p_frente is null then raise exception 'CONT_SEM_FRENTE'; end if;
  if v_t <> '' and v_t !~ '^([01][0-9]|2[0-3]):[0-5][0-9]$' then raise exception 'CONT_TURNO_INVALIDO'; end if;
  insert into molh_cont_frentes (ambiente, frente, ordem_corte, fazenda, troca_turno, atualizado_em, atualizado_por)
  values (p_ambiente, p_frente, left(trim(coalesce(p_ordem_corte,'')),30), left(trim(coalesce(p_fazenda,'')),40), v_t, now(), coalesce(u.nome, u.usuario))
  on conflict (ambiente, frente) do update set ordem_corte = excluded.ordem_corte, fazenda = excluded.fazenda, troca_turno = excluded.troca_turno,
    atualizado_em = now(), atualizado_por = excluded.atualizado_por;
  return coalesce((select jsonb_agg(to_jsonb(f) - 'ambiente' order by f.frente) from molh_cont_frentes f where f.ambiente = p_ambiente), '[]');
end $$;
revoke all on function public.molh_cont_frente_salvar(text,text,int,text,text,text) from public;
grant execute on function public.molh_cont_frente_salvar(text,text,int,text,text,text) to anon, authenticated;

create or replace function public.molh_cont_salvar(p_token text, p_ambiente text, p_dados jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; d jsonb := coalesce(p_dados,'{}'::jsonb); hoje date := (now() at time zone 'America/Sao_Paulo')::date;
  v_fr int; v_ini timestamptz; v_fim timestamptz; v_n int; v_nd int; r molh_contingencias;
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  v_fr := nullif(d->>'frente','')::int;
  if v_fr is null then raise exception 'CONT_SEM_FRENTE'; end if;
  v_ini := nullif(d->>'carga_ini','')::timestamptz; v_fim := nullif(d->>'carga_fim','')::timestamptz;
  if v_ini is null or v_fim is null or v_fim < v_ini then raise exception 'CONT_SEM_HORARIO'; end if;
  if jsonb_typeof(d->'maquinas') <> 'array' or jsonb_array_length(d->'maquinas') = 0 then raise exception 'CONT_SEM_MAQUINAS'; end if;
  perform pg_advisory_xact_lock(hashtext('molh_contingencias|' || p_ambiente || '|' || hoje));
  select coalesce(max(numero),0) + 1 into v_n from molh_contingencias where ambiente = p_ambiente and dia = hoje and frente = v_fr;
  select coalesce(max(numero_dia),0) + 1 into v_nd from molh_contingencias where ambiente = p_ambiente and dia = hoje;
  insert into molh_contingencias (ambiente, dia, frente, numero, numero_dia, carga_ini, carga_fim, caminhao, motorista, ordem_corte,
      fazenda, motivo, obs, maquinas, descartadas, monit, turno, turno_ini, criado_por, criado_por_nome)
  values (p_ambiente, hoje, v_fr, v_n, v_nd, v_ini, v_fim, left(coalesce(d->>'caminhao',''),20), left(coalesce(d->>'motorista',''),30),
      left(coalesce(d->>'ordem_corte',''),30), left(coalesce(d->>'fazenda',''),40), left(coalesce(d->>'motivo',''),120), left(coalesce(d->>'obs',''),300),
      d->'maquinas', coalesce(d->'descartadas','[]'::jsonb), d->'monit', left(coalesce(d->>'turno',''),2), nullif(d->>'turno_ini','')::timestamptz,
      u.id, coalesce(u.nome, u.usuario))
  returning * into r;
  if r.ordem_corte <> '' or r.fazenda <> '' then
    perform molh__cont_frente_gravar(p_ambiente, v_fr, r.ordem_corte, r.fazenda, coalesce(u.nome, u.usuario));
  end if;
  return to_jsonb(r) - 'ambiente';
end $$;

-- ===== número único no dia (07/12/2026) =====
-- Pedido do usuário: a contagem é independente da frente (F1 nº 1, a próxima de qualquer frente nº 2...). O número
-- da contingência passa a ser o nº do dia (numero = numero_dia) e zera à meia-noite.
create or replace function public.molh_cont_salvar(p_token text, p_ambiente text, p_dados jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; d jsonb := coalesce(p_dados,'{}'::jsonb); hoje date := (now() at time zone 'America/Sao_Paulo')::date;
  v_fr int; v_ini timestamptz; v_fim timestamptz; v_nd int; r molh_contingencias;
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  v_fr := nullif(d->>'frente','')::int;
  if v_fr is null then raise exception 'CONT_SEM_FRENTE'; end if;
  v_ini := nullif(d->>'carga_ini','')::timestamptz; v_fim := nullif(d->>'carga_fim','')::timestamptz;
  if v_ini is null or v_fim is null or v_fim < v_ini then raise exception 'CONT_SEM_HORARIO'; end if;
  if jsonb_typeof(d->'maquinas') <> 'array' or jsonb_array_length(d->'maquinas') = 0 then raise exception 'CONT_SEM_MAQUINAS'; end if;
  perform pg_advisory_xact_lock(hashtext('molh_contingencias|' || p_ambiente || '|' || hoje));
  select coalesce(max(numero_dia),0) + 1 into v_nd from molh_contingencias where ambiente = p_ambiente and dia = hoje;
  insert into molh_contingencias (ambiente, dia, frente, numero, numero_dia, carga_ini, carga_fim, caminhao, motorista, ordem_corte,
      fazenda, motivo, obs, maquinas, descartadas, monit, turno, turno_ini, criado_por, criado_por_nome)
  values (p_ambiente, hoje, v_fr, v_nd, v_nd, v_ini, v_fim, left(coalesce(d->>'caminhao',''),20), left(coalesce(d->>'motorista',''),30),
      left(coalesce(d->>'ordem_corte',''),30), left(coalesce(d->>'fazenda',''),40), left(coalesce(d->>'motivo',''),120), left(coalesce(d->>'obs',''),300),
      d->'maquinas', coalesce(d->'descartadas','[]'::jsonb), d->'monit', left(coalesce(d->>'turno',''),2), nullif(d->>'turno_ini','')::timestamptz,
      u.id, coalesce(u.nome, u.usuario))
  returning * into r;
  if r.ordem_corte <> '' or r.fazenda <> '' then
    perform molh__cont_frente_gravar(p_ambiente, v_fr, r.ordem_corte, r.fazenda, coalesce(u.nome, u.usuario));
  end if;
  return to_jsonb(r) - 'ambiente';
end $$;

-- ===== códigos dos operadores e último operador de cada frota (07/12/2026) =====
-- Pedido do usuário: a imagem traz o código do operador (lista código + nome importada na Central; o monit só tem o nome)
-- e, sem operador no monit, o último operador que rodou na frota (guardado a cada monit usado na contingência).
create table if not exists public.molh_cont_operadores (
  ambiente text not null check (ambiente in ('oficial','teste')),
  codigo text not null,
  nome text not null,
  primary key (ambiente, codigo));
alter table public.molh_cont_operadores enable row level security;
create table if not exists public.molh_cont_operadores_info (
  ambiente text primary key check (ambiente in ('oficial','teste')),
  total int not null default 0, arquivo text not null default '', importado_por text, importado_em timestamptz);
alter table public.molh_cont_operadores_info enable row level security;
create table if not exists public.molh_cont_ultimo_oper (
  ambiente text not null check (ambiente in ('oficial','teste')),
  frota text not null,
  operador text not null,
  visto_em timestamptz not null,
  atualizado_em timestamptz not null default now(),
  primary key (ambiente, frota));
alter table public.molh_cont_ultimo_oper enable row level security;

create or replace function public.molh_cont_oper_lista(p_token text, p_ambiente text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__cont_usuario(p_token, p_ambiente, false);
  return jsonb_build_object(
    'info', (select to_jsonb(i) - 'ambiente' from molh_cont_operadores_info i where i.ambiente = p_ambiente),
    'lista', coalesce((select jsonb_agg(jsonb_build_array(o.codigo, o.nome) order by o.nome) from molh_cont_operadores o where o.ambiente = p_ambiente), '[]'::jsonb));
end $$;

-- troca a lista inteira (p_lista = [[codigo, nome], ...])
create or replace function public.molh_cont_oper_importar(p_token text, p_ambiente text, p_lista jsonb, p_arquivo text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; n int;
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  if jsonb_typeof(p_lista) <> 'array' then raise exception 'CONT_LISTA_INVALIDA'; end if;
  n := jsonb_array_length(p_lista);
  if n < 1 or n > 20000 then raise exception 'CONT_LISTA_INVALIDA'; end if;
  if exists (select 1 from jsonb_array_elements(p_lista) e
             where coalesce(trim(e->>0),'') !~ '^[0-9]{1,12}$' or coalesce(trim(e->>1),'') = '') then raise exception 'CONT_LISTA_INVALIDA'; end if;
  delete from molh_cont_operadores where ambiente = p_ambiente;
  insert into molh_cont_operadores (ambiente, codigo, nome)
    select distinct on (trim(e->>0)) p_ambiente, trim(e->>0), left(trim(e->>1), 80) from jsonb_array_elements(p_lista) e
    on conflict (ambiente, codigo) do update set nome = excluded.nome;
  select count(*) into n from molh_cont_operadores where ambiente = p_ambiente;
  insert into molh_cont_operadores_info (ambiente, total, arquivo, importado_por, importado_em)
    values (p_ambiente, n, left(coalesce(p_arquivo,''), 120), coalesce(u.nome, u.usuario), now())
    on conflict (ambiente) do update set total = excluded.total, arquivo = excluded.arquivo, importado_por = excluded.importado_por, importado_em = excluded.importado_em;
  return molh_cont_oper_lista(p_token, p_ambiente);
end $$;

-- guarda o último operador de cada frota (só se for mais recente) e devolve todos (p_lista = [{frota, operador, visto_em}])
create or replace function public.molh_cont_ultimos(p_token text, p_ambiente text, p_lista jsonb default '[]'::jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; tem boolean := jsonb_typeof(p_lista) = 'array' and jsonb_array_length(p_lista) > 0;
begin
  u := molh__cont_usuario(p_token, p_ambiente, tem);
  if tem then
    if jsonb_array_length(p_lista) > 2000 then raise exception 'CONT_LISTA_INVALIDA'; end if;
    insert into molh_cont_ultimo_oper as o (ambiente, frota, operador, visto_em)
      select distinct on (left(trim(e->>'frota'),20)) p_ambiente, left(trim(e->>'frota'),20), left(trim(e->>'operador'),80), (e->>'visto_em')::timestamptz
        from jsonb_array_elements(p_lista) e
       where coalesce(trim(e->>'frota'),'') <> '' and coalesce(trim(e->>'operador'),'') <> '' and (e->>'visto_em') is not null
         and (e->>'visto_em')::timestamptz <= now() + interval '1 hour'
       order by left(trim(e->>'frota'),20), (e->>'visto_em')::timestamptz desc
    on conflict (ambiente, frota) do update set operador = excluded.operador, visto_em = excluded.visto_em, atualizado_em = now()
      where excluded.visto_em > o.visto_em;
  end if;
  return coalesce((select jsonb_agg(jsonb_build_object('frota', o.frota, 'operador', o.operador, 'visto_em', o.visto_em))
                     from molh_cont_ultimo_oper o where o.ambiente = p_ambiente), '[]'::jsonb);
end $$;

revoke all on function public.molh_cont_oper_lista(text,text) from public;
revoke all on function public.molh_cont_oper_importar(text,text,jsonb,text) from public;
revoke all on function public.molh_cont_ultimos(text,text,jsonb) from public;
grant execute on function public.molh_cont_oper_lista(text,text) to anon, authenticated;
grant execute on function public.molh_cont_oper_importar(text,text,jsonb,text) to anon, authenticated;
grant execute on function public.molh_cont_ultimos(text,text,jsonb) to anon, authenticated;

-- ===== máquinas fixas por frente (07/12/2026) =====
-- Pedido do usuário: frentes 11 e 20 usam sempre as mesmas máquinas e operadores (conforme as abas CONTIG FRENTE 11/20 da
-- planilha ENTRADA DE CANA). Frente com "fixas" não sorteia: a contingência sai com essas máquinas e códigos, na ordem.
alter table public.molh_cont_frentes add column if not exists fixas jsonb not null default '[]'::jsonb;

create or replace function public.molh_cont_frente_fixas(p_token text, p_ambiente text, p_frente int, p_fixas jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; v jsonb := coalesce(p_fixas, '[]'::jsonb);
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  if p_frente is null then raise exception 'CONT_SEM_FRENTE'; end if;
  if jsonb_typeof(v) <> 'array' or jsonb_array_length(v) > 24 then raise exception 'CONT_FIXAS_INVALIDAS'; end if;
  if exists (select 1 from jsonb_array_elements(v) e
             where coalesce(e->>'tipo','') not in ('Colhedora','Transbordo') or coalesce(trim(e->>'frota'),'') !~ '^[0-9]{1,10}$'
                or coalesce(trim(e->>'codigo'),'') !~ '^[0-9]{0,12}$') then raise exception 'CONT_FIXAS_INVALIDAS'; end if;
  v := coalesce((select jsonb_agg(jsonb_build_object('tipo', e->>'tipo', 'frota', trim(e->>'frota'), 'codigo', coalesce(trim(e->>'codigo'),'')) order by o)
                   from jsonb_array_elements(v) with ordinality x(e, o)), '[]'::jsonb);
  insert into molh_cont_frentes (ambiente, frente, fixas, atualizado_em, atualizado_por)
    values (p_ambiente, p_frente, v, now(), coalesce(u.nome, u.usuario))
    on conflict (ambiente, frente) do update set fixas = excluded.fixas, atualizado_em = now(), atualizado_por = excluded.atualizado_por;
  return (select to_jsonb(f) - 'ambiente' from molh_cont_frentes f where f.ambiente = p_ambiente and f.frente = p_frente);
end $$;
revoke all on function public.molh_cont_frente_fixas(text,text,int,jsonb) from public;
grant execute on function public.molh_cont_frente_fixas(text,text,int,jsonb) to anon, authenticated;

-- padrão da planilha (abas CONTIG FRENTE 11 e 20, linhas visíveis; turno 07:00 - 15:20 / 15:00 - 23:20 / 23:00 - 07:00)
insert into public.molh_cont_frentes (ambiente, frente, ordem_corte, fazenda, troca_turno, fixas, atualizado_por)
select a.amb, f.frente, f.oc, f.faz, '07:00', f.fixas, 'Planilha ENTRADA DE CANA'
from (values ('oficial'),('teste')) a(amb),
     (values (11, '2594', '9398', '[{"tipo":"Colhedora","frota":"46526","codigo":"6025360"},{"tipo":"Transbordo","frota":"46545","codigo":"6025359"},{"tipo":"Transbordo","frota":"46547","codigo":"6025359"},{"tipo":"Transbordo","frota":"46548","codigo":"6025359"}]'::jsonb),
             (20, '2588', '9379', '[{"tipo":"Colhedora","frota":"22510","codigo":"6025447"},{"tipo":"Colhedora","frota":"22525","codigo":"6024799"},{"tipo":"Transbordo","frota":"22271","codigo":"6025454"},{"tipo":"Transbordo","frota":"22270","codigo":"6024798"},{"tipo":"Transbordo","frota":"22220","codigo":"6024807"}]'::jsonb)) f(frente, oc, faz, fixas)
on conflict (ambiente, frente) do update set fixas = excluded.fixas, troca_turno = excluded.troca_turno,
  ordem_corte = case when public.molh_cont_frentes.ordem_corte = '' then excluded.ordem_corte else public.molh_cont_frentes.ordem_corte end,
  fazenda = case when public.molh_cont_frentes.fazenda = '' then excluded.fazenda else public.molh_cont_frentes.fazenda end,
  atualizado_em = now(), atualizado_por = excluded.atualizado_por;
