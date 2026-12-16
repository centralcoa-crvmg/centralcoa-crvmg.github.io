-- Modo TV (16/12/2026). Disponibilidade por frente, canavieiros, dedicados e reboques, lida de 5 em 5 minutos pela função tv-manutencao.
create table if not exists public.tv_manutencao(
  id int primary key check (id = 1),
  dados jsonb, planilha_em timestamptz, lido_em timestamptz, erro text, erro_em timestamptz);
alter table public.tv_manutencao enable row level security;
revoke all on table public.tv_manutencao from anon, authenticated;
insert into public.tv_manutencao(id) values (1) on conflict do nothing;

create or replace function public.molh_tv_manut(p_token text) returns jsonb
language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  return (select jsonb_build_object('dados', dados, 'planilha_em', planilha_em, 'lido_em', lido_em, 'erro', erro, 'erro_em', erro_em) from tv_manutencao where id = 1);
end $$;
revoke all on function public.molh_tv_manut(text) from public;
grant execute on function public.molh_tv_manut(text) to anon, authenticated;

-- usa a mesma chave do cofre da cana-coleta
create or replace function privado.disparar_tv_manutencao() returns bigint
language plpgsql security definer set search_path to '' as $$
declare ch text; rid bigint;
begin
  select decrypted_secret into ch from vault.decrypted_secrets where name = 'cana_coleta_chave';
  if ch is null then raise exception 'CHAVE_AUSENTE'; end if;
  select net.http_post(
    url := 'https://xafbnwjxypdzizntkboh.supabase.co/functions/v1/tv-manutencao',
    headers := jsonb_build_object('x-chave', ch, 'Content-Type', 'application/json'),
    body := '{}'::jsonb, timeout_milliseconds := 60000) into rid;
  return rid;
end $$;
revoke all on function privado.disparar_tv_manutencao() from public;

-- leitura de 5 em 5 minutos (minutos 1, 6, 11...)
select cron.schedule('tv-manutencao-5min', '1-59/5 * * * *', 'select privado.disparar_tv_manutencao()');
