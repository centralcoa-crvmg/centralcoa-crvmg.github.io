"""Mudança (07/12/2026, direto para o oficial a pedido do usuário): Contingência — frentes com máquinas e operadores fixos.
- Frentes 11 e 20 usam sempre as mesmas máquinas e os mesmos operadores, como nas abas CONTIG FRENTE 11 e 20 da planilha
  ENTRADA DE CANA (linhas visíveis). Fica em molh_cont_frentes.fixas (supabase/contingencia.sql, já preenchido para as duas).
- Frente com máquinas fixas não sorteia nem olha o monit: a contingência sai com essas frotas e códigos, na ordem.
- Quadro "Turno, ordem de corte e fazenda de cada frente": coluna "Máquinas fixas" para ver e mudar
  (ex.: "C 46526 6025360; T 46545 6025359": C = colhedora, T = transbordo, depois a frota e o código do operador).
- Imagem: o código vem primeiro (operador sem nome na lista sai só com o código); o caminhão entra na linha em branco,
  como na planilha (célula C13 das abas CONTIG)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
R('''CONT_LISTA_INVALIDA:"Lista inválida''','''CONT_FIXAS_INVALIDAS:"Máquinas fixas inválidas: use C ou T, a frota e o código (ex.: C 46526 6025360; T 46545 6025359).",CONT_LISTA_INVALIDA:"Lista inválida''')
# nome pelo código (lista do RH)
R('''  CT.ops={ok:true,lista:L,m1,m2,info:(r&&r.info)||null};CT.codCache=new Map();ctOpsRender();}''',
  '''  CT.ops={ok:true,lista:L,m1,m2,porCod:new Map(L.map(([c,n])=>[String(c),n])),info:(r&&r.info)||null};CT.codCache=new Map();ctOpsRender();}
const ctNomeCod=c=>(c&&CT.ops.porCod&&CT.ops.porCod.get(String(c)))||"";''')
# imagem e textos: o código primeiro (fixas podem ter código sem nome)
R('''const ctOpCel=m=>m.operador?(ctCod(m)||String(m.operador).toUpperCase()):"";''',
  '''const ctOpCel=m=>m.codigo||(m.operador?(ctCodigo(m.operador)||String(m.operador).toUpperCase()):"");''')
R('''  const op=m=>{if(!m.operador)return `${m.frota} – sem operador`;const cod=ctCod(m);return `${m.frota} – ${cod?"cód. "+cod:"sem cód."} – ${m.operador}${ctFonteTxt(m)}`;};''',
  '''  const op=m=>{if(!m.operador&&!m.codigo)return `${m.frota} – sem operador`;const cod=ctCod(m);return `${m.frota} – ${cod?"cód. "+cod:"sem cód."}${m.operador?" – "+m.operador:""}${ctFonteTxt(m)}`;};''')
R('''map(m=>{const cod=m.operador?ctCod(m):"";return `${m.frota}${m.operador?` – ${cod?cod+" ":""}${m.operador}${m.fonte==="turno"?" (turno)":m.fonte==="ultimo"?" (último)":""}`:""}`;}).join(", ");''',
  '''map(m=>{const cod=m.codigo||(m.operador?ctCod(m):"");return `${m.frota}${cod||m.operador?` – ${[cod,m.operador].filter(Boolean).join(" ")}${m.fonte==="turno"?" (turno)":m.fonte==="ultimo"?" (último)":m.fonte==="fixa"?" (fixa)":""}`:""}`;}).join(", ");''')
# caminhão na linha em branco (como a célula C13 da planilha)
R('''  const yF=218+17*N;ret(33,88,2,yF-88,PR);''','''  txt(x.caminhao||"",149.5,205,11.7,PR,224);
  const yF=218+17*N;ret(33,88,2,yF-88,PR);''')
# gerar: frente com máquinas fixas
R('''  try{await ctMonit();await ctUltimosSync();''','''  try{const FX=((ctPad(F)||{}).fixas)||[];if(FX.length){await ctGerarFixa(F,iv,cam,mot,FX);return;}
    await ctMonit();await ctUltimosSync();''')
R('''/* imagem no modelo da planilha''','''/* frente com máquinas e operadores fixos (frentes 11 e 20, pedido do usuário em 07/12/2026): sem sorteio e sem monit */
async function ctGerarFixa(F,iv,cam,mot,FX){const T=ctTurnoDe(F,iv.fim),ord=x=>(x.tipo==="Colhedora"?0:1);
  const maq=FX.map(x=>({tipo:x.tipo==="Colhedora"?"Colhedora":"Transbordo",frota:String(x.frota),operador:ctNomeCod(x.codigo),codigo:String(x.codigo||""),fonte:"fixa",ult_em:null,operando:null,minutos:0})).sort((a,c)=>ord(a)-ord(c));
  const d={frente:F,turno:T.letra,turno_ini:new Date(T.ini).toISOString(),carga_ini:new Date(iv.ini).toISOString(),carga_fim:new Date(iv.fim).toISOString(),caminhao:cam,motorista:mot,
    ordem_corte:$("#ctOC").value.trim(),fazenda:$("#ctFaz").value.trim(),motivo:"",maquinas:maq,descartadas:[],monit:null};
  const r=await rpc("molh_cont_salvar",{p_token:token,p_ambiente:OC_AMBIENTE,p_dados:d});
  $("#ctCam").value="";$("#ctMot").value="";CT.horaManual=false;ctHoraAuto();await ctCarregarLista(true);ctPadRender();ctPreencher();
  const nc=maq.filter(m=>m.tipo==="Colhedora").length,nt=maq.length-nc;
  ctFontes("");await ctMostrar(r,`Frente ${F} com máquinas e operadores fixos (padrão da frente, quadro "Turno, ordem de corte e fazenda de cada frente"): ${nc} colhedora${nc!==1?"s":""} e ${nt} transbordo${nt!==1?"s":""}.`);
  $("#ctDesfazer").hidden=false;setMsg("#ctMsg",`Contingência nº ${r.numero} gerada (Frente ${r.frente}).`);$("#ctCam").focus();}
/* imagem no modelo da planilha''')
# quadro de padrões: coluna "Máquinas fixas"
R('''const tt=t=>{if(!t)return "";''','''const fxt=P=>(P.fixas||[]).map(x=>`${x.tipo==="Colhedora"?"C":"T"} ${x.frota}${x.codigo?" "+x.codigo:""}`).join("; ");
  const tt=t=>{if(!t)return "";''')
R('''<th>Fazenda</th><th>Atualizado</th>${pode?"<th></th>":""}</tr></thead>''','''<th>Fazenda</th><th>Máquinas fixas <small>(C/T frota código)</small></th><th>Atualizado</th>${pode?"<th></th>":""}</tr></thead>''')
R('''maxlength="30" aria-label="Fazenda da frente ${f}">`:esc(P.fazenda||"—")}</td>''','''maxlength="30" aria-label="Fazenda da frente ${f}">`:esc(P.fazenda||"—")}</td><td>${pode?`<input class="ct-fixas" data-padk="fixas" value="${esc(fxt(P))}" placeholder="sorteio (sem fixas)" aria-label="Máquinas fixas da frente ${f}">`:esc(fxt(P)||"sorteio")}</td>''')
R('''  tr.querySelectorAll("input[data-padk]").forEach(i=>{const m=i.value.trim()!==(P[i.dataset.padk]||"");''','''  tr.querySelectorAll("input[data-padk]").forEach(i=>{const m=i.dataset.padk==="fixas"?ctFixasTxt(i.value)!==ctFixasTxt((P.fixas||[]).map(x=>`${x.tipo==="Colhedora"?"C":"T"} ${x.frota}${x.codigo?" "+x.codigo:""}`).join("; ")):i.value.trim()!==(P[i.dataset.padk]||"");''')
R('''$("#ctPadTab").addEventListener("input",e=>{''','''/* máquinas fixas: "C 46526 6025360; T 46545 6025359" (C = colhedora, T = transbordo, frota, código do operador) */
function ctFixasLer(t){const L=[];for(const p of String(t||"").split(/[;\\n]+/).map(x=>x.trim()).filter(Boolean)){const m=p.match(/^([CT])\\s*[-:]?\\s*(\\d{1,10})(?:\\s*[-:\\/ ]\\s*(\\d{1,12}))?$/i);if(!m)return null;
  L.push({tipo:m[1].toUpperCase()==="C"?"Colhedora":"Transbordo",frota:m[2],codigo:m[3]||""});}return L;}
const ctFixasTxt=t=>{const L=ctFixasLer(t);return L?JSON.stringify(L):"?"+t;};
$("#ctPadTab").addEventListener("input",e=>{''')
R('''  b.disabled=true;try{CT.frentes=await rpc("molh_cont_frente_salvar",''','''  const P0=ctPad(f)||{},fxEl=tr.querySelector('input[data-padk="fixas"]'),fx=fxEl?ctFixasLer(fxEl.value):null;if(fxEl&&!fx)return setMsg("#ctPadMsg",ERROS.CONT_FIXAS_INVALIDAS,true);
  b.disabled=true;try{if(fxEl&&JSON.stringify(fx)!==JSON.stringify((P0.fixas||[]).map(x=>({tipo:x.tipo,frota:String(x.frota),codigo:String(x.codigo||"")}))))await rpc("molh_cont_frente_fixas",{p_token:token,p_ambiente:OC_AMBIENTE,p_frente:f,p_fixas:fx});
    CT.frentes=await rpc("molh_cont_frente_salvar",''')
R('''.ct-padroes td.sem small{color:var(--warn)}''','''.ct-padroes td.sem small{color:var(--warn)}.ct-padroes input.ct-fixas{min-width:260px}''')
open(p,'w').write(s)
