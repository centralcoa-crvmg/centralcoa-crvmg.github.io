-- AINDA NÃO APLICADO no banco (aguarda autorização do usuário).
-- Modo TV (16/12/2026). Resumo da planilha ENTRADA DE CANA, lido de 5 em 5 minutos pela função cana-coleta.
create table if not exists public.tv_entrada_cana(
  id int primary key check (id = 1),
  dados jsonb, planilha_em timestamptz, lido_em timestamptz, erro text, erro_em timestamptz);
alter table public.tv_entrada_cana enable row level security;
revoke all on table public.tv_entrada_cana from anon, authenticated;
insert into public.tv_entrada_cana(id) values (1) on conflict do nothing;

do $$ begin
  if not exists (select 1 from vault.secrets where name = 'cana_coleta_chave') then
    perform vault.create_secret(encode(extensions.gen_random_bytes(24), 'hex'), 'cana_coleta_chave', 'Chave do agendamento da função cana-coleta');
  end if; end $$;

-- só a própria função (service_role) confere a chave
create or replace function public.tv__cana_chave_ok(p_chave text) returns boolean
language sql security definer set search_path to '' as $$
  select exists (select 1 from vault.decrypted_secrets where name = 'cana_coleta_chave' and decrypted_secret = p_chave) $$;
revoke all on function public.tv__cana_chave_ok(text) from public, anon, authenticated;
grant execute on function public.tv__cana_chave_ok(text) to service_role;

-- entrada de cana para a TV (só leitura, precisa estar logado)
create or replace function public.molh_tv_cana(p_token text) returns jsonb
language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  return (select jsonb_build_object('dados', dados, 'planilha_em', planilha_em, 'lido_em', lido_em, 'erro', erro, 'erro_em', erro_em) from tv_entrada_cana where id = 1);
end $$;
revoke all on function public.molh_tv_cana(text) from public;
grant execute on function public.molh_tv_cana(text) to anon, authenticated;

create or replace function privado.disparar_coleta_cana() returns bigint
language plpgsql security definer set search_path to '' as $$
declare ch text; rid bigint;
begin
  select decrypted_secret into ch from vault.decrypted_secrets where name = 'cana_coleta_chave';
  if ch is null then raise exception 'CHAVE_AUSENTE'; end if;
  select net.http_post(
    url := 'https://xafbnwjxypdzizntkboh.supabase.co/functions/v1/cana-coleta',
    headers := jsonb_build_object('x-chave', ch, 'Content-Type', 'application/json'),
    body := '{}'::jsonb, timeout_milliseconds := 60000) into rid;
  return rid;
end $$;
revoke all on function privado.disparar_coleta_cana() from public;

-- leitura de 5 em 5 minutos (minutos 2, 7, 12...)
select cron.schedule('cana-coleta-5min', '2-59/5 * * * *', 'select privado.disparar_coleta_cana()');
