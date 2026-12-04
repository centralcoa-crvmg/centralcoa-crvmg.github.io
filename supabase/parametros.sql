-- Parâmetros operacionais (colhedora e trator) por frente e turno (04/12/2026). Migração "molh_parametros".
-- Substitui a planilha "Parâmetros_Operacionais.xlsm" (aba Parametros + Base). ambiente separa oficial e base de teste.
-- Acesso por liberação de usuário (molh_usuarios.rel_parametros), como os relatórios.
alter table public.molh_usuarios add column if not exists rel_parametros boolean not null default false;
create table if not exists public.molh_parametros (
  id bigserial primary key,
  ambiente text not null default 'oficial' check (ambiente in ('oficial','teste')),
  data date not null, frente int not null, turno text not null check (turno in ('A','B','C')), fazenda text not null default '',
  extr_primario int, rpm_colhedora int, vel_colhedora numeric(5,1), obs_colhedora text not null default '',
  rpm_basculhando int, rpm_trator int, vel_trator numeric(5,1), obs_trator text not null default '',
  monitor text not null default '', responsavel text not null default '',
  origem text not null default 'sistema',
  criado_em timestamptz not null default now(), criado_por text not null default '',
  atualizado_em timestamptz, atualizado_por text not null default '');
create index if not exists molh_parametros_amb_data on public.molh_parametros(ambiente, data desc, frente);
alter table public.molh_parametros enable row level security;

create or replace function public.molh__par_usuario(p_token text, p_ambiente text)
returns molh_usuarios language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__sessao(p_token);
  if not coalesce(u.rel_parametros,false) then raise exception 'SEM_PERMISSAO'; end if;
  if p_ambiente not in ('oficial','teste') then raise exception 'AMBIENTE_INVALIDO'; end if;
  return u;
end $$;
revoke all on function public.molh__par_usuario(text,text) from public, anon, authenticated;

create or replace function public.molh_par_lista(p_token text, p_ambiente text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__par_usuario(p_token, p_ambiente);
  return jsonb_build_object('hoje', (now() at time zone 'America/Sao_Paulo')::date,
    'registros', coalesce((select jsonb_agg(to_jsonb(p) - 'ambiente' order by p.data desc, p.frente, p.id desc)
      from molh_parametros p where p.ambiente = p_ambiente), '[]'));
end $$;

create or replace function public.molh_par_salvar(p_token text, p_ambiente text, p_id bigint, p_dados jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; d jsonb := coalesce(p_dados,'{}'::jsonb); v_id bigint;
  f_int text[] := array['extr_primario','rpm_colhedora','rpm_basculhando','rpm_trator'];
begin
  u := molh__par_usuario(p_token, p_ambiente);
  if nullif(d->>'data','') is null then raise exception 'PAR_SEM_DATA'; end if;
  if nullif(d->>'frente','') is null then raise exception 'PAR_SEM_FRENTE'; end if;
  if coalesce(d->>'turno','') not in ('A','B','C') then raise exception 'PAR_SEM_TURNO'; end if;
  if p_id is null then
    insert into molh_parametros (ambiente,data,frente,turno,fazenda,extr_primario,rpm_colhedora,vel_colhedora,obs_colhedora,
      rpm_basculhando,rpm_trator,vel_trator,obs_trator,monitor,responsavel,criado_por)
    values (p_ambiente,(d->>'data')::date,(d->>'frente')::int,d->>'turno',coalesce(d->>'fazenda',''),
      nullif(d->>'extr_primario','')::int,nullif(d->>'rpm_colhedora','')::int,nullif(d->>'vel_colhedora','')::numeric,coalesce(d->>'obs_colhedora',''),
      nullif(d->>'rpm_basculhando','')::int,nullif(d->>'rpm_trator','')::int,nullif(d->>'vel_trator','')::numeric,coalesce(d->>'obs_trator',''),
      coalesce(d->>'monitor',''),coalesce(d->>'responsavel',''),u.nome) returning id into v_id;
  else
    update molh_parametros set data=(d->>'data')::date,frente=(d->>'frente')::int,turno=d->>'turno',fazenda=coalesce(d->>'fazenda',''),
      extr_primario=nullif(d->>'extr_primario','')::int,rpm_colhedora=nullif(d->>'rpm_colhedora','')::int,vel_colhedora=nullif(d->>'vel_colhedora','')::numeric,obs_colhedora=coalesce(d->>'obs_colhedora',''),
      rpm_basculhando=nullif(d->>'rpm_basculhando','')::int,rpm_trator=nullif(d->>'rpm_trator','')::int,vel_trator=nullif(d->>'vel_trator','')::numeric,obs_trator=coalesce(d->>'obs_trator',''),
      monitor=coalesce(d->>'monitor',''),responsavel=coalesce(d->>'responsavel',''),atualizado_em=now(),atualizado_por=u.nome
      where id=p_id and ambiente=p_ambiente returning id into v_id;
    if v_id is null then raise exception 'NAO_ENCONTRADO'; end if;
  end if;
  return jsonb_build_object('id',v_id);
end $$;

create or replace function public.molh_par_excluir(p_token text, p_ambiente text, p_id bigint)
returns void language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios;
begin
  u := molh__par_usuario(p_token, p_ambiente);
  delete from molh_parametros where id=p_id and ambiente=p_ambiente;
  if not found then raise exception 'NAO_ENCONTRADO'; end if;
end $$;
grant execute on function public.molh_par_lista(text,text), public.molh_par_salvar(text,text,bigint,jsonb), public.molh_par_excluir(text,text,bigint) to anon, authenticated;

-- perfil, lista de usuários e liberação com a caixa "Parâmetros"
create or replace function public.molh__perfil(u molh_usuarios)
returns jsonb language sql immutable as $$
  select jsonb_build_object('id',u.id,'usuario',u.usuario,'nome',u.nome,'papel',u.papel,'troca_senha',u.troca_senha,
    'ocorrencias',coalesce(u.ocorrencias,false),'rel_consumo',coalesce(u.rel_consumo,false),'rel_excessos',coalesce(u.rel_excessos,false),
    'rel_abastecimento',coalesce(u.rel_abastecimento,false),'rel_parametros',coalesce(u.rel_parametros,false))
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
    'rel_consumo',x.rel_consumo,'rel_excessos',x.rel_excessos,'rel_abastecimento',x.rel_abastecimento,'rel_parametros',x.rel_parametros) order by x.ativo desc, x.nome)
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
  elsif p_tipo = 'abastecimento' then update molh_usuarios set rel_abastecimento = coalesce(p_liberar,false) where id = p_usuario_id and not excluido;
  elsif p_tipo = 'parametros' then update molh_usuarios set rel_parametros = coalesce(p_liberar,false) where id = p_usuario_id and not excluido;
  else raise exception 'TIPO_INVALIDO'; end if;
  if not found then raise exception 'NAO_ENCONTRADO'; end if;
end $$;
