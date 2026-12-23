-- 23/12/2026: Turno: inclusão em lote (10 linhas por área) e relatório por período; áreas Comboio e Apoio (stand-by, sem frota).
alter table public.manob_turno drop constraint if exists manob_turno_area_check;
alter table public.manob_turno add constraint manob_turno_area_check check (area in ('pipa','prancha','comboio','cacamba','preparo','apoio'));
create or replace function public.molh_cont_turno_gravar(p_token text, p_ambiente text, p_acao text, p jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; c molh_colaboradores; t manob_turno; v_id bigint := nullif(p->>'id','')::bigint; v_campo text := p->>'campo';
  v_q timestamptz := nullif(p->>'quando','')::timestamptz; n int; l jsonb; v_mat int; v_err jsonb := '[]';
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  if p_acao = 'incluir' then
    if coalesce(p->>'area','') not in ('pipa','prancha','comboio','cacamba','preparo','apoio') or coalesce(p->>'turno','') not in ('1','2','3') then raise exception 'TURNO_DADOS'; end if;
    select * into c from molh_colaboradores where ambiente = p_ambiente and matricula = nullif(p->>'matricula','')::int;
    if c.matricula is null then raise exception 'TURNO_MATRICULA'; end if;
    insert into manob_turno(ambiente,dia,turno,area,matricula,nome,funcao,frota,lancado_por)
      values (p_ambiente,(p->>'dia')::date,p->>'turno',p->>'area',c.matricula,c.nome,c.funcao,nullif(left(btrim(coalesce(p->>'frota','')),30),''),u.nome) returning id into v_id;
    return jsonb_build_object('id', v_id);
  elsif p_acao = 'incluir_lote' then
    -- p.linhas = [{matricula, frota}, ...]: grava as válidas e devolve as que não entraram, com o motivo
    if coalesce(p->>'area','') not in ('pipa','prancha','comboio','cacamba','preparo','apoio') or coalesce(p->>'turno','') not in ('1','2','3') then raise exception 'TURNO_DADOS'; end if;
    for l in select * from jsonb_array_elements(coalesce(p->'linhas','[]')) loop
      v_mat := nullif(regexp_replace(coalesce(l->>'matricula',''),'\D','','g'),'')::int;
      continue when v_mat is null;
      select * into c from molh_colaboradores where ambiente = p_ambiente and matricula = v_mat;
      if c.matricula is null then v_err := v_err || jsonb_build_object('matricula', v_mat, 'motivo', 'não está na lista de ativos'); continue; end if;
      if exists (select 1 from manob_turno x where x.ambiente = p_ambiente and x.dia = (p->>'dia')::date and x.turno = p->>'turno' and x.matricula = v_mat) then
        v_err := v_err || jsonb_build_object('matricula', v_mat, 'motivo', 'já está neste turno'); continue; end if;
      insert into manob_turno(ambiente,dia,turno,area,matricula,nome,funcao,frota,lancado_por)
        values (p_ambiente,(p->>'dia')::date,p->>'turno',p->>'area',c.matricula,c.nome,c.funcao,nullif(left(btrim(coalesce(l->>'frota','')),30),''),u.nome);
      n := coalesce(n,0) + 1;
    end loop;
    return jsonb_build_object('n', coalesce(n,0), 'erros', v_err);
  elsif p_acao = 'repetir' then
    insert into manob_turno(ambiente,dia,turno,area,matricula,nome,funcao,frota,lancado_por)
      select p_ambiente,(p->>'dia')::date,t.turno,t.area,t.matricula,coalesce(c.nome,t.nome),coalesce(c.funcao,t.funcao),t.frota,u.nome
        from manob_turno t left join molh_colaboradores c on c.ambiente = p_ambiente and c.matricula = t.matricula
       where t.ambiente = p_ambiente and t.dia = (p->>'de_dia')::date and t.turno = p->>'turno'
      on conflict do nothing;
    get diagnostics n = row_count;
    return jsonb_build_object('n', n);
  end if;
  select * into t from manob_turno where id = v_id and ambiente = p_ambiente for update;
  if t.id is null then raise exception 'TURNO_NAO_ACHADO'; end if;
  if p_acao = 'editar' then
    if coalesce(p->>'area','') not in ('pipa','prancha','comboio','cacamba','preparo','apoio') then raise exception 'TURNO_DADOS'; end if;
    update manob_turno set area=p->>'area', frota=nullif(left(btrim(coalesce(p->>'frota','')),30),''), obs=nullif(left(btrim(coalesce(p->>'obs','')),200),''), alterado_por=u.nome, alterado_em=now() where id = t.id;
  elsif p_acao = 'marcar' then
    if v_campo not in ('alm_ini','alm_fim','int_ini','int_fim') then raise exception 'TURNO_DADOS'; end if;
    if v_q > now() + interval '10 minutes' then raise exception 'MANOB_FUTURO'; end if;
    if v_q is not null and v_campo = 'alm_fim' and (t.alm_ini is null or v_q < t.alm_ini) then raise exception 'TURNO_HORA'; end if;
    if v_q is not null and v_campo = 'int_fim' and (t.int_ini is null or v_q < t.int_ini) then raise exception 'TURNO_HORA'; end if;
    if v_q is not null and v_campo = 'alm_ini' and t.alm_fim is not null and v_q > t.alm_fim then raise exception 'TURNO_HORA'; end if;
    if v_q is not null and v_campo = 'int_ini' and t.int_fim is not null and v_q > t.int_fim then raise exception 'TURNO_HORA'; end if;
    if v_q is null and v_campo = 'alm_ini' and t.alm_fim is not null then raise exception 'TURNO_HORA'; end if;
    if v_q is null and v_campo = 'int_ini' and t.int_fim is not null then raise exception 'TURNO_HORA'; end if;
    execute format('update manob_turno set %I = $1, alterado_por = $2, alterado_em = now() where id = $3', v_campo) using v_q, u.nome, t.id;
  elsif p_acao = 'excluir' then
    delete from manob_turno where id = t.id;
  else raise exception 'TURNO_DADOS';
  end if;
  return jsonb_build_object('id', t.id);
exception when unique_violation then raise exception 'TURNO_REPETIDO';
end $$;

-- relatório: tudo que foi lançado entre dois dias (até 400 dias)
create or replace function public.molh_cont_turno_relatorio(p_token text, p_ambiente text, p_de date, p_ate date)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
begin
  perform molh__cont_usuario(p_token, p_ambiente, false);
  if p_ate < p_de or p_ate - p_de > 400 then raise exception 'TURNO_PERIODO'; end if;
  return coalesce((select jsonb_agg(to_jsonb(t) - 'ambiente' order by t.dia, t.turno, t.area, t.nome) from manob_turno t
    where t.ambiente = p_ambiente and t.dia between p_de and p_ate), '[]');
end $$;

revoke all on function public.molh_cont_turno_relatorio(text,text,date,date) from public;
grant execute on function public.molh_cont_turno_relatorio(text,text,date,date) to anon, authenticated;
