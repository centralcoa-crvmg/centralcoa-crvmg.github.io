-- Relatórios (consumo e excessos de velocidade) dentro da Central COA: acesso por liberação de usuário (04/12/2026).
-- Aplicada como migração "molh_relatorios_acesso". Ninguém tem acesso automático; o administrador marca na tela Usuários.
alter table public.molh_usuarios add column if not exists rel_consumo boolean not null default false;
alter table public.molh_usuarios add column if not exists rel_excessos boolean not null default false;

create or replace function public.molh__perfil(u molh_usuarios)
returns jsonb language sql immutable as $$
  select jsonb_build_object('id',u.id,'usuario',u.usuario,'nome',u.nome,'papel',u.papel,'troca_senha',u.troca_senha,
    'ocorrencias',coalesce(u.ocorrencias,false),'rel_consumo',coalesce(u.rel_consumo,false),'rel_excessos',coalesce(u.rel_excessos,false))
$$;

create or replace function public.molh_usuarios_lista(p_token text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  if u.papel <> 'admin' then raise exception 'SEM_PERMISSAO'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id',x.id,'usuario',x.usuario,'nome',x.nome,'papel',x.papel,
    'ativo',x.ativo,'troca_senha',x.troca_senha,'criado_em',x.criado_em,
    'acesso_inicio',to_char(x.acesso_inicio,'HH24:MI'),'acesso_fim',to_char(x.acesso_fim,'HH24:MI'),
    'acesso_dias',x.acesso_dias,'horario',molh__horario_txt(x),'ocorrencias',x.ocorrencias,
    'rel_consumo',x.rel_consumo,'rel_excessos',x.rel_excessos) order by x.ativo desc, x.nome)
    from molh_usuarios x where not x.excluido), '[]');
end $$;

create or replace function public.molh_rel_acesso(p_token text, p_usuario_id bigint, p_tipo text, p_liberar boolean)
returns void language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  if u.papel <> 'admin' then raise exception 'SEM_PERMISSAO'; end if;
  if p_tipo = 'consumo' then update molh_usuarios set rel_consumo = coalesce(p_liberar,false) where id = p_usuario_id and not excluido;
  elsif p_tipo = 'excessos' then update molh_usuarios set rel_excessos = coalesce(p_liberar,false) where id = p_usuario_id and not excluido;
  else raise exception 'TIPO_INVALIDO'; end if;
  if not found then raise exception 'NAO_ENCONTRADO'; end if;
end $$;
grant execute on function public.molh_rel_acesso(text,bigint,text,boolean) to anon, authenticated;

-- 04/12/2026, migração "molh_relatorios_acesso_abastecimento": coluna rel_abastecimento (projeto de abastecimento da frota,
-- de juliagusmao-crv, aberto dentro da Central COA em Frota › Abastecimento). molh__perfil, molh_usuarios_lista e
-- molh_rel_acesso (p_tipo 'abastecimento') foram refeitas com essa coluna.
alter table public.molh_usuarios add column if not exists rel_abastecimento boolean not null default false;
