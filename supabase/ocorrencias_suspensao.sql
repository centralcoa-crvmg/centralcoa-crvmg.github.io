-- Ocorrências de vídeo: dias de suspensão e medida obrigatória na tratativa (03/12/2026)
-- Aplicada como migrações "molh_ocorrencias_suspensao_dias" e "molh_ocorrencias_tratada_exige_medida"
-- (a tela salva a tratativa direto como 'encerrada' = tratada).
alter table public.molh_ocorrencias add column if not exists suspensao_dias int
  check (suspensao_dias between 1 and 365);

create or replace function public.molh_oc_etapa(p_token text, p_ambiente text, p_id bigint, p_etapa text, p_dados jsonb, p_obs text)
returns void language plpgsql security definer set search_path to 'public' as $$
declare u molh_usuarios; o molh_ocorrencias; d jsonb := coalesce(p_dados, '{}'::jsonb); v_medida text; v_dias int;
begin
  u := molh__oc_usuario(p_token, p_ambiente);
  if p_etapa not in ('identificada','analise','tratativa','rh','aplicada','encerrada','descartada') then raise exception 'ETAPA_INVALIDA'; end if;
  select * into o from molh_ocorrencias where id = p_id and ambiente = p_ambiente for update;
  if o.id is null then raise exception 'NAO_ENCONTRADO'; end if;
  if p_etapa = 'descartada' and coalesce(trim(d->>'motivo_descarte'),'') = '' then raise exception 'OC_SEM_MOTIVO_DESCARTE'; end if;
  v_medida := case when d ? 'medida' then coalesce(d->>'medida','') else o.medida end;
  v_dias := case when d ? 'suspensao_dias' then nullif(trim(d->>'suspensao_dias'),'')::int else o.suspensao_dias end;
  if p_etapa in ('tratativa','encerrada') and v_medida = '' then raise exception 'OC_SEM_MEDIDA'; end if;
  if v_medida <> 'Suspensão' then v_dias := null; end if;
  if v_medida = 'Suspensão' and v_dias is null then raise exception 'OC_SEM_DIAS_SUSPENSAO'; end if;
  if v_dias is not null and (v_dias < 1 or v_dias > 365) then raise exception 'OC_DIAS_SUSPENSAO_INVALIDO'; end if;
  update molh_ocorrencias set
      etapa = p_etapa,
      etapa_desde = case when p_etapa <> o.etapa then now() else etapa_desde end,
      responsavel = case when d ? 'responsavel' then coalesce(d->>'responsavel','') else responsavel end,
      medida = v_medida,
      suspensao_dias = v_dias,
      prazo = case when d ? 'prazo' then nullif(d->>'prazo','')::date else prazo end,
      rh_enviado_em = case when d ? 'rh_enviado_em' then nullif(d->>'rh_enviado_em','')::date else rh_enviado_em end,
      rh_protocolo = case when d ? 'rh_protocolo' then coalesce(d->>'rh_protocolo','') else rh_protocolo end,
      rh_retorno = case when d ? 'rh_retorno' then coalesce(d->>'rh_retorno','') else rh_retorno end,
      ciencia_em = case when d ? 'ciencia_em' then nullif(d->>'ciencia_em','')::date else ciencia_em end,
      motivo_descarte = case when d ? 'motivo_descarte' then coalesce(d->>'motivo_descarte','') else motivo_descarte end,
      atualizado_em = now(), atualizado_por = u.nome
    where id = o.id;
  insert into molh_ocorrencias_hist (ocorrencia_id, etapa, obs, por) values (o.id, p_etapa, coalesce(p_obs,''), u.nome);
end $$;
