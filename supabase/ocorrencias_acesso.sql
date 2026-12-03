-- Ocorrências de vídeo: acesso à aba para quem não é administrador (03/12/2026)
-- Aplicada como migração "molh_ocorrencias_acesso".
-- O administrador marca "Ocorrências" na aba Usuários; a pessoa passa a ver e tratar as ocorrências
-- (registrar, tratativa, vídeo, ficha), sem virar administrador do resto do sistema.
alter table public.molh_usuarios add column if not exists ocorrencias boolean not null default false;

create or replace function public.molh__perfil(u molh_usuarios)
returns jsonb language sql immutable as $$
  select jsonb_build_object('id',u.id,'usuario',u.usuario,'nome',u.nome,'papel',u.papel,'troca_senha',u.troca_senha,
    'ocorrencias',(u.papel = 'admin' or coalesce(u.ocorrencias,false)))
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
    'acesso_dias',x.acesso_dias,'horario',molh__horario_txt(x),'ocorrencias',x.ocorrencias) order by x.ativo desc, x.nome)
    from molh_usuarios x where not x.excluido), '[]');
end $$;

create or replace function public.molh__oc_usuario(p_token text, p_ambiente text)
returns molh_usuarios language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  if u.papel <> 'admin' and not coalesce(u.ocorrencias,false) then raise exception 'SEM_PERMISSAO'; end if;
  if p_ambiente not in ('oficial','teste') then raise exception 'AMBIENTE_INVALIDO'; end if;
  return u;
end $$;

-- liberar ou tirar o acesso (só administrador). p_ambiente só identifica de onde veio o pedido (a liberação vale nos dois).
create or replace function public.molh_oc_acesso(p_token text, p_ambiente text, p_usuario_id bigint, p_liberar boolean)
returns void language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  if u.papel <> 'admin' then raise exception 'SEM_PERMISSAO'; end if;
  if p_ambiente not in ('oficial','teste') then raise exception 'AMBIENTE_INVALIDO'; end if;
  update molh_usuarios set ocorrencias = coalesce(p_liberar,false) where id = p_usuario_id and not excluido;
  if not found then raise exception 'NAO_ENCONTRADO'; end if;
end $$;

revoke all on function public.molh__oc_usuario(text,text) from public, anon, authenticated;
grant execute on function public.molh_oc_acesso(text,text,bigint,boolean) to anon, authenticated;
