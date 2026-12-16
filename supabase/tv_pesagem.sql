-- Modo TV, página 2 (16/12/2026): densidade por frente.
-- Guarda a última exportação do CHB "Entrada de Cana por Hora" (RSC0165R), por ambiente ('teste' separado do 'oficial').
create table if not exists public.tv_pesagem(
  ambiente text primary key check (ambiente in ('oficial','teste')),
  dados jsonb not null,            -- [{faz,v,p,b,t,e}]: fazenda, veículo, nº da pesagem, bruto e tara em kg (tara 0 = ainda não saiu), entrada
  relatorio_em timestamptz not null,
  importado_por_nome text, importado_em timestamptz not null default now());
alter table public.tv_pesagem enable row level security;
revoke all on table public.tv_pesagem from anon, authenticated;

-- fazendas que a disponibilidade não mostra: frente informada à mão
create table if not exists public.tv_fazenda_frente(fazenda text primary key, frente int not null, obs text);
alter table public.tv_fazenda_frente enable row level security;
revoke all on table public.tv_fazenda_frente from anon, authenticated;
insert into public.tv_fazenda_frente values
  ('9471', 1, 'A disponibilidade mostra a F1 na 9306; na ENTRADA DE CANA as viagens da 9471 estão na F1 (16/12/2026, a confirmar)'),
  ('9847', 11, 'Na ENTRADA DE CANA a viagem da 9847 está na F11 (16/12/2026, a confirmar)') on conflict do nothing;

create or replace function public.molh_monit_pesagem_salvar(p_token text, p_ambiente text, p_dados jsonb, p_relatorio_em timestamptz)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  if p_ambiente not in ('oficial','teste') then raise exception 'AMBIENTE_INVALIDO'; end if;
  if jsonb_typeof(p_dados) is distinct from 'array' or jsonb_array_length(p_dados) not between 1 and 3000 or length(p_dados::text) > 600000
     or p_relatorio_em is null or p_relatorio_em > now() + interval '1 hour' then raise exception 'PESAGEM_INVALIDA'; end if;
  insert into tv_pesagem values (p_ambiente, p_dados, p_relatorio_em, u.nome, now())
    on conflict (ambiente) do update set dados = excluded.dados, relatorio_em = excluded.relatorio_em,
      importado_por_nome = excluded.importado_por_nome, importado_em = excluded.importado_em
      where tv_pesagem.relatorio_em <= excluded.relatorio_em; -- um relatório mais velho não apaga o mais novo
  if not found then raise exception 'PESAGEM_ANTIGA'; end if;
  return jsonb_build_object('ok', true);
end $$;

-- pesagens + frente de cada fazenda: 1) informada à mão; 2) disponibilidade de agora e códigos da ENTRADA DE CANA;
-- 3) histórico de local das máquinas nos últimos 10 dias (frente com mais máquinas). A Frente 4 (oculta na planilha) não conta.
create or replace function public.molh_monit_pesagem(p_token text, p_ambiente text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; r tv_pesagem;
begin
  u := molh__sessao(p_token);
  select * into r from tv_pesagem where ambiente = p_ambiente;
  if r.ambiente is null then return null; end if;
  return jsonb_build_object('dados', r.dados, 'relatorio_em', r.relatorio_em, 'importado_em', r.importado_em, 'por', r.importado_por_nome,
    'frentes', (
      with fz as (select distinct x->>'faz' faz from jsonb_array_elements(r.dados) x),
      agora as (
        select a.local faz, a.frente from disp_maquina_atual a where a.frente <> 4 and a.local ~ '^\d+$' group by 1, 2 having count(*) > 1 or bool_or(a.tipo = 'Colhedora')
        union select f->>'faz', (f->>'f')::int from tv_entrada_cana, jsonb_array_elements(dados->'frentes') f where (f->>'f')::int <> 4),
      hist as (
        select distinct on (h.local) h.local faz, a.frente
          from disp_local_hist h join disp_maquina_atual a on a.frota = h.frota and a.tipo = h.tipo
         where a.frente <> 4 and h.visto_em > now() - interval '10 days'
         group by h.local, a.frente order by h.local, count(distinct h.frota) desc)
      select coalesce(jsonb_object_agg(fz.faz, coalesce(
        (select jsonb_build_array(m.frente) from tv_fazenda_frente m where m.fazenda = fz.faz),
        (select jsonb_agg(distinct g.frente) from agora g where g.faz = fz.faz),
        (select jsonb_build_array(h.frente) from hist h where h.faz = fz.faz), '[]'::jsonb)), '{}') from fz));
end $$;
revoke all on function public.molh_monit_pesagem_salvar(text, text, jsonb, timestamptz), public.molh_monit_pesagem(text, text) from public;
grant execute on function public.molh_monit_pesagem_salvar(text, text, jsonb, timestamptz), public.molh_monit_pesagem(text, text) to anon, authenticated;
