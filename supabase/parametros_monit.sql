-- Limites de RPM dos Parâmetros para a aba Monit (04/12/2026). Migração "molh_parametros_limites_monit".
-- O Monit cobra, em cada leitura, o RPM dos Parâmetros da frente e do turno (colhedora, trator e trator basculando).
-- Qualquer usuário logado lê só os RPMs (sem fazenda, monitor etc.), sempre do ambiente oficial (a base de teste também lê o oficial, só leitura).
-- Volta os registros do período e, para cada frente, os 5 últimos antes dele (o parâmetro vale até ser trocado).
create or replace function public.molh_par_limites(p_token text, p_de date, p_ate date)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  if p_de is null or p_ate is null or p_ate < p_de or p_ate - p_de > 120 then raise exception 'PERIODO_INVALIDO'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id',x.id,'data',x.data,'turno',x.turno,'frente',x.frente,
      'rpm_colhedora',x.rpm_colhedora,'rpm_trator',x.rpm_trator,'rpm_basculhando',x.rpm_basculhando) order by x.frente, x.data, x.turno, x.id)
    from (select p.id,p.data,p.turno,p.frente,p.rpm_colhedora,p.rpm_trator,p.rpm_basculhando from molh_parametros p
            where p.ambiente='oficial' and p.data between p_de and p_ate
          union all
          select a.id,a.data,a.turno,a.frente,a.rpm_colhedora,a.rpm_trator,a.rpm_basculhando from (
            select p.*, row_number() over (partition by p.frente order by p.data desc, p.turno desc, p.id desc) n
              from molh_parametros p where p.ambiente='oficial' and p.data < p_de) a where a.n <= 5) x), '[]'::jsonb);
end $$;
revoke all on function public.molh_par_limites(text,date,date) from public;
grant execute on function public.molh_par_limites(text,date,date) to anon, authenticated;
