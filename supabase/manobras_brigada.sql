-- 21/12/2026: Manobras fora da usina. Novos tipos comboio (611..) e caçamba (612..), posto da brigada (pipa) e frotas da base de teste pelo Relatório de Frotas por Programação (14/12/2026).
alter table public.manob_frotas drop constraint if exists manob_frotas_tipo_check;
alter table public.manob_frotas add constraint manob_frotas_tipo_check check (tipo in ('prancha','pipa','comboio','cacamba','imave'));
alter table public.manob_frotas add column if not exists posto text;
create or replace function public.molh_cont_manob_gravar(p_token text, p_ambiente text, p_acao text, p jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; f manob_frotas; m manob_manobras; v_id bigint := nullif(p->>'id','')::bigint;
  q timestamptz := coalesce(nullif(p->>'quando','')::timestamptz, now());
  tx jsonb; k text;
begin
  u := molh__cont_usuario(p_token, p_ambiente, true);
  -- textos: sem espaço sobrando, vazio vira nulo, no máximo 200 letras
  tx := '{}';
  foreach k in array array['tipo','numero','modelo','motorista','obs','motivo','local','posto','atividade','carga','origem','destino','pedido_por'] loop
    tx := tx || jsonb_build_object(k, nullif(left(btrim(coalesce(p->>k,'')),200),''));
  end loop;
  if q > now() + interval '10 minutes' then raise exception 'MANOB_FUTURO'; end if;

  if p_acao = 'frota_salvar' then
    if tx->>'numero' is null or coalesce(tx->>'tipo','') not in ('prancha','pipa','comboio','cacamba','imave') then raise exception 'MANOB_DADOS'; end if;
    if exists (select 1 from manob_frotas x where x.ambiente = p_ambiente and upper(x.numero) = upper(tx->>'numero') and x.id is distinct from v_id) then raise exception 'MANOB_REPETIDA'; end if;
    if v_id is null then
      insert into manob_frotas(ambiente,tipo,numero,modelo,motorista,obs,posto,local,criado_por) values (p_ambiente,tx->>'tipo',tx->>'numero',tx->>'modelo',tx->>'motorista',tx->>'obs',case when tx->>'tipo'='pipa' then tx->>'posto' end,'Base',u.nome) returning id into v_id;
    else
      update manob_frotas set tipo=tx->>'tipo', numero=tx->>'numero', modelo=tx->>'modelo', motorista=tx->>'motorista', obs=tx->>'obs', posto=case when tx->>'tipo'='pipa' then tx->>'posto' end where id=v_id and ambiente=p_ambiente;
      if not found then raise exception 'MANOB_NAO_ACHADA'; end if;
    end if;
    return jsonb_build_object('id', v_id);
  end if;

  if p_acao in ('lancar','alterar','encerrar','excluir') and p_acao <> 'lancar' then
    select * into m from manob_manobras where id = v_id and ambiente = p_ambiente for update;
    if m.id is null then raise exception 'MANOB_NAO_ACHADA'; end if;
  end if;
  select * into f from manob_frotas where id = case when p_acao = 'lancar' then nullif(p->>'frota_id','')::bigint when m.id is not null then m.frota_id else v_id end and ambiente = p_ambiente for update;
  if f.id is null then raise exception 'MANOB_NAO_ACHADA'; end if;

  if p_acao = 'frota_uso' then
    if exists (select 1 from manob_manobras x where x.frota_id = f.id and x.encerrada_em is null) then raise exception 'MANOB_OCUPADA'; end if;
    update manob_frotas set em_uso = not em_uso where id = f.id;
  elsif p_acao = 'frota_excluir' then
    if exists (select 1 from manob_manobras x where x.frota_id = f.id) then raise exception 'MANOB_TEM_HISTORICO'; end if;
    delete from manob_frotas where id = f.id;
  elsif p_acao = 'parar' then
    if exists (select 1 from manob_manobras x where x.frota_id = f.id and x.encerrada_em is null) then raise exception 'MANOB_OCUPADA'; end if;
    update manob_frotas set situacao='manutencao', motivo=tx->>'motivo', desde=q where id = f.id;
  elsif p_acao = 'liberar' then
    update manob_frotas set situacao='disponivel', motivo=null, desde=now() where id = f.id;
  elsif p_acao = 'lancar' then
    if tx->>'atividade' is null or tx->>'destino' is null then raise exception 'MANOB_DADOS'; end if;
    if not f.em_uso or f.situacao <> 'disponivel' or exists (select 1 from manob_manobras x where x.frota_id = f.id and x.encerrada_em is null) then raise exception 'MANOB_OCUPADA'; end if;
    insert into manob_manobras(ambiente,frota_id,atividade,carga,origem,destino,motorista,pedido_por,obs,saida,lancado_por)
      values (p_ambiente,f.id,tx->>'atividade',tx->>'carga',tx->>'origem',tx->>'destino',tx->>'motorista',tx->>'pedido_por',tx->>'obs',q,u.nome) returning id into v_id;
  elsif p_acao = 'alterar' then
    if tx->>'atividade' is null or tx->>'destino' is null then raise exception 'MANOB_DADOS'; end if;
    if m.encerrada_em is not null and q > m.encerrada_em then raise exception 'MANOB_HORA'; end if;
    update manob_manobras set atividade=tx->>'atividade', carga=tx->>'carga', origem=tx->>'origem', destino=tx->>'destino', motorista=tx->>'motorista',
      pedido_por=tx->>'pedido_por', obs=tx->>'obs', saida=q, alterado_por=u.nome, alterado_em=now() where id = m.id;
  elsif p_acao = 'encerrar' then
    if m.encerrada_em is not null then raise exception 'MANOB_JA_ENCERRADA'; end if;
    if q < m.saida then raise exception 'MANOB_HORA'; end if;
    update manob_manobras set encerrada_em=q, encerrado_por=u.nome where id = m.id;
    update manob_frotas set local=coalesce(tx->>'local', m.destino), desde=q where id = f.id;
  elsif p_acao = 'excluir' then
    if m.encerrada_em is not null and u.papel <> 'admin' then raise exception 'SEM_PERMISSAO'; end if;
    delete from manob_manobras where id = m.id;
  else raise exception 'MANOB_DADOS';
  end if;
  return jsonb_build_object('id', coalesce(v_id, f.id));
exception when unique_violation then raise exception 'MANOB_OCUPADA';
end $$;

-- base de teste: pipas do herbicida e da calda pronta e as que não estão no relatório saem (sem histórico); Imave fora de uso
delete from public.manob_frotas f where f.ambiente='teste' and f.tipo='pipa' and f.numero in ('46147','20909','60901','60902','60903','60904','60906','60911','60912','60913','60916','60917')
  and not exists (select 1 from public.manob_manobras m where m.frota_id=f.id);
-- Imave junto com as pranchas (pedido do usuário em 21/12/2026)
update public.manob_frotas set tipo='prancha', modelo=coalesce(modelo,'Imave'), em_uso=true where ambiente='teste' and tipo='imave';
insert into public.manob_frotas(ambiente,tipo,numero,modelo,criado_por)
select 'teste', t, n, md, 'Relatório de Frotas por Programação (14/12/2026)' from (values
 ('comboio','61149','VM 270'),('comboio','61150','VM 270'),('comboio','61151','VM 270'),('comboio','61152','VM 270'),('comboio','61153','VM 290'),
 ('cacamba','61250','VM 330'),('cacamba','61251','VM 330'),('cacamba','61252','VM 330'),('cacamba','61253','VM 360'),('cacamba','61254','VM 360')) x(t,n,md)
on conflict do nothing;
update public.manob_frotas set posto = case numero when '60905' then 'Apoio KM 90' when '60914' then 'Apoio Mamona' when '60915' then 'Apoio São Paulo (Ipiaçu)' when '60909' then 'Apoio R3' end
 where ambiente='teste' and tipo='pipa' and numero in ('60905','60914','60915','60909');
update public.manob_frotas set local='Base' where ambiente='teste' and local is null;
