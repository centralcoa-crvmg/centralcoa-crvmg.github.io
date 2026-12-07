"""Mudança (07/12/2026): Frota › Contingência — gera a contingência de cargas sozinha (substitui as abas "CONTIG FRENTE N" e
"CONTROLE DE CONTIG" da planilha ENTRADA DE CANA). Pedidos do usuário (07/12/2026):
- Prático: escolhe a frente, digita o caminhão e o código do motorista e clica em "Gerar contingência". Sem escolher frota:
  o sistema sorteia e já salva, com a imagem e o texto prontos.
- Sorteio que distribui: 2 colhedoras e 4 transbordos da frente (quantidades editáveis), primeiro as que estavam operando
  no horário da carga, entre as frotas e operadores menos usados no turno, sem repetir operador na mesma contingência.
  Completa com as frotas da frente sem leitura no horário (do turno e da planilha de disponibilidade).
- Fora do sorteio: frota em manutenção no horário (MAN, PREV ou REF na planilha de disponibilidade do Google Drive, lida a
  cada 5 min, histórico em disp_maquina_hist; ou grupo de manutenção no monit).
- Operador pelo monit (o mesmo salvo para todos na aba Monit RPM): quem operou na hora da carga; sem leitura no monit na
  última hora, o operador do turno (turnos por frente: F1 troca 05:20/13:20/21:20, F2 06:20/14:20/22:20; editável).
- Ordem de corte, fazenda e troca de turno guardadas por frente no sistema (iguais para todos) e já preenchidas; gerar
  uma contingência com outra ordem de corte ou fazenda atualiza o padrão da frente.
- Horário da carga: a última hora, atualizada sozinha (dá para mudar; "Agora" volta para a última hora).
- Contador do dia (total e por frente, com o turno atual) que zera à meia-noite; número do dia por frente e geral.
- Histórico com turno, ver de novo, excluir (sai do contador; o número não volta), "Desfazer" logo após gerar e CSV.
- Banco: supabase/contingencia.sql (molh_contingencias, molh_cont_frentes, disp_maquina_hist, molh_cont_*); ambiente
  separa oficial e teste. Todos os perfis veem; gerar e excluir: operador e administrador."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
def ic(d):return f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
PRANCHETA='<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 3h6v3H9z"/><path d="M9 11h6M9 15h4"/>'
# ---------- menu ----------
R('<span>Monit RPM</span></button>',f'<span>Monit RPM</span></button>\n      <button data-v="contingencia" id="tabCont">{ic(PRANCHETA)}<span>Contingência</span></button>')
R('function allowed(){const v=["painel","historico","monit"];','function allowed(){const v=["painel","historico","monit","contingencia"];')
R('const LY_PAG={','const LY_PAG={contingencia:["Frota","Contingência de cargas"],')
R('''$("#v-parametros").hidden=v!=="parametros";''','''$("#v-parametros").hidden=v!=="parametros";$("#v-contingencia").hidden=v!=="contingencia";''')
R('if(v==="parametros")parCarregar();','if(v==="parametros")parCarregar();if(v==="contingencia")ctCarregar();')
# ---------- mensagens ----------
R('PAR_SEM_DATA:"Informe a data.",','''PAR_SEM_DATA:"Informe a data.",
  CONT_SEM_FRENTE:"Escolha a frente.",CONT_SEM_HORARIO:"Informe o horário da carga (de e até).",CONT_SEM_MAQUINAS:"Nenhuma frota disponível nessa frente.",CONT_TURNO_INVALIDO:"Troca de turno inválida: use HH:MM (ex.: 05:20).",''')
# ---------- tela ----------
R('''  <section id="v-parametros" class="sec" hidden>''','''  <section id="v-contingencia" class="sec" hidden>
    <div class="ct-topo">
      <div class="ct-cont" id="ctContador"><b id="ctHoje">0</b><span>contingências hoje<small id="ctDia">zera à meia-noite</small></span></div>
      <div class="ct-porfr" id="ctPorFrente"></div>
    </div>
    <details class="ct-padroes" id="ctPadroes"><summary>Turno, ordem de corte e fazenda de cada frente <span class="note" id="ctPadNota"></span></summary>
      <div class="tablebox"><table id="ctPadTab"></table></div><span class="msg" id="ctPadMsg"></span></details>
    <div class="ct-form" id="ctForm">
      <div class="ct-frentes"><span>Frente <small id="ctTurnoAgora"></small></span><div role="radiogroup" aria-label="Frente" id="ctFrente"></div></div>
      <label class="ct-obr">Caminhão<input id="ctCam" inputmode="numeric" maxlength="10" autocomplete="off"></label>
      <label class="ct-obr">Cód. do motorista<input id="ctMot" inputmode="numeric" maxlength="14" autocomplete="off"></label>
      <label class="ct-mot">Motivo<select id="ctMotivo"></select></label>
      <label>Nº ordem de corte<input id="ctOC" inputmode="numeric" maxlength="14"><small class="ct-pad" id="ctOCpad"></small></label>
      <label>Fazenda<input id="ctFaz" maxlength="30"><small class="ct-pad" id="ctFazpad"></small></label>
      <label>Data da carga<input type="date" id="ctData"></label>
      <label>De<input type="time" id="ctDe"></label>
      <label>Até<input type="time" id="ctAte"><small class="ct-pad" id="ctHoraNota"></small></label>
      <label class="ct-q">Colhedoras<input type="number" id="ctQC" min="0" max="8" step="1" value="2"></label>
      <label class="ct-q">Transbordos<input type="number" id="ctQT" min="0" max="12" step="1" value="4"></label>
    </div>
    <div class="actions"><button class="btn big" type="button" id="ctGerar">Gerar contingência</button><button class="btn ghost small" type="button" id="ctAgora" hidden>Agora (última hora)</button><span class="msg" id="ctMsg"></span></div>
    <p class="ct-fontes" id="ctFontes"></p>
    <div class="ct-res" id="ctRes" hidden>
      <div class="ct-res-h"><b id="ctResTit">Contingência</b><span class="spacer"></span><button class="btn small" type="button" id="ctComp" hidden>Compartilhar</button><button class="btn ghost small" type="button" id="ctCopImg">Copiar imagem</button><button class="btn ghost small" type="button" id="ctBaixar">Baixar imagem</button><button class="btn ghost small" type="button" id="ctCopTxt">Copiar texto</button><button class="btn danger small" type="button" id="ctDesfazer" hidden>Desfazer</button><button class="btn ghost small" type="button" id="ctFechar">Fechar</button></div>
      <p class="ct-fontes" id="ctResNota"></p>
      <div class="ct-res-c"><canvas id="ctCanvas" aria-label="Imagem da contingência"></canvas><textarea id="ctTexto" rows="14" aria-label="Texto da contingência"></textarea></div>
    </div>
    <div class="sec-head" style="margin-top:8px"><h2>Contingências geradas</h2><span class="note" id="ctHistNota"></span></div>
    <div class="filters">
      <label>De<input type="date" id="ctfDe"></label><label>Até<input type="date" id="ctfAte"></label>
      <label>Frente<select id="ctfFrente"><option value="">Todas</option></select></label>
      <label>Turno<select id="ctfTurno"><option value="">Todos</option><option>A</option><option>B</option><option>C</option></select></label>
      <label class="ct-chk"><span><input type="checkbox" id="ctfExc"> Mostrar excluídas</span></label>
      <div style="align-self:flex-end"><button class="btn ghost" type="button" id="ctExportar">Exportar Excel (CSV)</button></div>
    </div>
    <div class="tablebox" id="ctHist"></div>
  </section>

  <section id="v-parametros" class="sec" hidden>''')
R('</style>\n</head>','''.ct-topo{display:flex;flex-wrap:wrap;gap:12px;align-items:stretch}
.ct-cont{display:flex;align-items:center;gap:12px;background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:10px 16px;box-shadow:var(--sombra,none)}
.ct-cont b{font:700 40px/1 var(--body);color:var(--water);font-variant-numeric:tabular-nums}
.ct-cont span{display:flex;flex-direction:column;font-weight:600;font-size:14px}.ct-cont small{font-weight:400;font-size:12px;color:var(--muted)}
.ct-porfr{display:flex;flex-wrap:wrap;gap:8px;align-items:center;flex:1 1 300px}
.ct-porfr span{background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:6px 12px;font-size:13px;color:var(--muted);white-space:nowrap}
.ct-porfr span b{color:var(--fg);font-variant-numeric:tabular-nums}.ct-porfr span.tem{border-color:var(--water);color:var(--fg)}.ct-porfr span small{color:var(--muted)}
.ct-padroes{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:10px 14px;box-shadow:var(--sombra,none)}
.ct-padroes summary{cursor:pointer;font-weight:600;font-size:14px}.ct-padroes summary .note{font-weight:400;color:var(--muted);font-size:13px;margin-left:6px}
.ct-padroes .tablebox{margin-top:10px}.ct-padroes td{padding:6px 8px;vertical-align:middle}.ct-padroes td input{max-width:200px;padding:7px 8px}.ct-padroes td input[type=time]{max-width:130px}
.ct-padroes td.fr{font-weight:700;white-space:nowrap}.ct-padroes td small{color:var(--muted)}.ct-padroes input.mudou{background:color-mix(in srgb,#f1c232 30%,var(--bg));border-color:#d6a400}
.ct-padroes td.sem small{color:var(--warn)}
.ct-form{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;align-items:start;background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:12px 14px;box-shadow:var(--sombra,none)}
.ct-form[hidden]{display:none}.ct-form .ct-frentes{grid-column:1/-1}.ct-form .ct-mot{grid-column:span 2}
.ct-form .ct-obr input{border-color:var(--water);font-size:17px;font-weight:600}
.ct-frentes{display:flex;flex-direction:column;gap:4px;font-size:13px;font-weight:500;color:var(--muted)}.ct-frentes>span small{font-weight:400;margin-left:6px}
.ct-frentes>div{display:flex;flex-wrap:wrap;gap:6px}
.ct-frentes button{min-width:72px;padding:9px 10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg);font:600 15px var(--body);cursor:pointer}
.ct-frentes button small{display:block;font-weight:400;font-size:11px;color:var(--muted)}
.ct-frentes button[aria-checked="true"]{background:var(--water);border-color:var(--water);color:#fff}.ct-frentes button[aria-checked="true"] small{color:#e6f0ff}
.ct-pad{font-weight:400;font-size:11px;color:var(--muted);min-height:14px}
.ct-fontes{margin:0;font-size:13px;color:var(--muted)}.ct-fontes .av{color:var(--warn)}.ct-fontes .er{color:var(--late)}
.ct-res{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:12px;box-shadow:var(--sombra,none);display:flex;flex-direction:column;gap:10px}
.ct-res-h{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.ct-res-h .spacer{flex:1}
.ct-res-c{display:grid;grid-template-columns:minmax(0,640px) minmax(240px,1fr);gap:12px;align-items:start}
.ct-res-c canvas{width:100%;height:auto;background:#fff;border-radius:6px;border:1px solid var(--line)}
.ct-res-c textarea{font:400 13px/1.45 ui-monospace,SFMono-Regular,Menlo,monospace;min-height:260px}
@media (max-width:900px){.ct-res-c{grid-template-columns:1fr}}
.ct-chk span{display:flex;align-items:center;gap:6px;min-height:40px;color:var(--fg)}.ct-chk input{width:18px;height:18px}
#ctHist td{white-space:nowrap}#ctHist td.maq{white-space:normal;min-width:220px;font-size:13px}#ctHist tr.exc td{opacity:.5;text-decoration:line-through}#ctHist tr.exc td:first-child{text-decoration:none;opacity:1}
</style>
</head>''')
JS=r'''/* ===== Contingência de cargas: sorteio que distribui as frotas da frente, sem as em manutenção, operador pelo monit (hora ou turno) ===== */
const CT={lista:[],frentes:[],frente:null,disp:null,atual:null,blob:null,carregado:false,diaVisto:"",horaManual:false};
const CT_FRENTES=[1,2,3,4,5,11,20];
const CT_TROCA_PADRAO="07:20";
const CT_MOTIVOS=["Sistema travou ou não puxou","Apontamento da frente","Apontamento do caminhão","Bordo com problema","Computador balança travou","Outro"];
const CT_MANUT={MAN:"manutenção",PREV:"preventiva",REF:"reforma"};
const ctHojeLocal=()=>new Intl.DateTimeFormat("en-CA",{timeZone:"America/Sao_Paulo",year:"numeric",month:"2-digit",day:"2-digit"}).format(new Date());
const ctHM=t=>{const d=new Date(t);return isNaN(d)?"":String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0");};
const ctDM=t=>{const d=new Date(t);return isNaN(d)?"":String(d.getDate()).padStart(2,"0")+"/"+String(d.getMonth()+1).padStart(2,"0");};
const ctDataBR=d=>d?String(d).slice(0,10).split("-").reverse().join("/"):"";
const ctDiaLocal=t=>{const d=new Date(t);return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");};
const ctTipo=t=>/colhedora/i.test(t||"")?"Colhedora":/transbordo|trator/i.test(t||"")?"Transbordo":null;
const ctNorm=t=>String(t||"").normalize("NFD").replace(/[̀-ͯ]/g,"").trim().toUpperCase();
const ctPad=f=>(CT.frentes||[]).find(x=>x.frente===f)||null;
$("#ctMotivo").innerHTML=CT_MOTIVOS.map(m=>`<option>${esc(m)}</option>`).join("");
$("#ctfFrente").innerHTML='<option value="">Todas</option>'+CT_FRENTES.map(f=>`<option value="${f}">Frente ${f}</option>`).join("");
function ctAtivas(){return CT.lista.filter(x=>!x.excluido_em);}
/* turno da frente: a 1ª troca do dia é o início do turno A; B e C vêm 8 e 16 horas depois */
function ctTurnoDe(f,t){const p=ctPad(f),tr=p&&p.troca_turno?p.troca_turno:CT_TROCA_PADRAO,[h,m]=tr.split(":").map(Number),base=h*60+m;
  const d=new Date(t),min=d.getHours()*60+d.getMinutes(),off=((min-base)%1440+1440)%1440,k=Math.floor(off/480);
  const ini=new Date(d.getFullYear(),d.getMonth(),d.getDate(),d.getHours(),d.getMinutes()-(off-k*480)).getTime();
  return {letra:"ABC"[k],ini,fim:ini+8*36e5,troca:tr,padrao:!(p&&p.troca_turno)};}
const ctTurnoTxt=T=>`turno ${T.letra} (${ctHM(T.ini)}–${ctHM(T.fim)})`;
function ctNoTurno(x,T){const t=new Date(x.carga_fim||x.carga_ini).getTime();return t>T.ini&&t<=T.fim;}
function ctSetFrente(f){CT.frente=f;ctPreencher();ctContador();}
/* ordem de corte e fazenda: o padrão guardado da frente */
function ctPreencher(){const P=CT.frente?ctPad(CT.frente):null;$("#ctOC").value=P?P.ordem_corte:"";$("#ctFaz").value=P?P.fazenda:"";ctPadNotas();}
function ctPadNotas(){const P=CT.frente?ctPad(CT.frente):null,n=(id,campo)=>{const v=$(id).value.trim();$(id+"pad").textContent=!CT.frente?"":!P||!P[campo]?"sem padrão: gerar guarda para a frente":v===P[campo]?"padrão da frente":"diferente do padrão: gerar atualiza a frente";};
  n("#ctOC","ordem_corte");n("#ctFaz","fazenda");}
["#ctOC","#ctFaz"].forEach(id=>$(id).addEventListener("input",ctPadNotas));
/* horário da carga: a última hora, atualizada sozinha até alguém mexer */
function ctHoraAuto(){if(CT.horaManual)return;const fim=new Date(Math.floor(Date.now()/6e4)*6e4),ini=new Date(fim.getTime()-36e5);
  $("#ctData").value=ctDiaLocal(ini);$("#ctDe").value=ctHM(ini);$("#ctAte").value=ctHM(fim);$("#ctHoraNota").textContent="última hora (atualiza sozinho)";$("#ctAgora").hidden=true;}
["#ctData","#ctDe","#ctAte"].forEach(id=>$(id).addEventListener("input",()=>{CT.horaManual=true;$("#ctHoraNota").textContent="horário escolhido à mão";$("#ctAgora").hidden=false;ctContador();}));
$("#ctAgora").addEventListener("click",()=>{CT.horaManual=false;ctHoraAuto();ctContador();});
function ctPadRender(){const pode=canReg(),F=CT.frentes||[],setadas=F.filter(x=>x.ordem_corte||x.fazenda).length,semT=CT_FRENTES.filter(f=>!(ctPad(f)||{}).troca_turno);
  $("#ctPadNota").textContent=`${setadas} de ${CT_FRENTES.length} com ordem de corte/fazenda${semT.length?` · sem troca de turno: F${semT.join(", F")} (usando ${CT_TROCA_PADRAO})`:""}`;
  if((!setadas||semT.length)&&pode&&!CT.padAberto){CT.padAberto=true;$("#ctPadroes").open=true;}
  const tt=t=>{if(!t)return "";const [h,m]=t.split(":").map(Number);return [0,8,16].map(k=>String((h+k)%24).padStart(2,"0")+":"+String(m).padStart(2,"0")).join(" / ");};
  $("#ctPadTab").innerHTML=`<thead><tr><th>Frente</th><th>Troca de turno (A)</th><th>Turnos A / B / C</th><th>Nº ordem de corte</th><th>Fazenda</th><th>Atualizado</th>${pode?"<th></th>":""}</tr></thead><tbody>${CT_FRENTES.map(f=>{const P=ctPad(f)||{};
    return `<tr data-padf="${f}"><td class="fr">Frente ${f}</td><td>${pode?`<input type="time" data-padk="troca_turno" value="${esc(P.troca_turno||"")}" aria-label="Troca de turno da frente ${f}">`:esc(P.troca_turno||"—")}</td><td class="${P.troca_turno?"":"sem"}"><small>${P.troca_turno?tt(P.troca_turno):`não informado (usando ${tt(CT_TROCA_PADRAO)})`}</small></td><td>${pode?`<input data-padk="ordem_corte" value="${esc(P.ordem_corte||"")}" inputmode="numeric" maxlength="14" aria-label="Ordem de corte da frente ${f}">`:esc(P.ordem_corte||"—")}</td><td>${pode?`<input data-padk="fazenda" value="${esc(P.fazenda||"")}" maxlength="30" aria-label="Fazenda da frente ${f}">`:esc(P.fazenda||"—")}</td><td><small>${P.atualizado_em?`${esc(P.atualizado_por||"—")} ${ctDM(P.atualizado_em)} ${ctHM(P.atualizado_em)}`:"—"}</small></td>${pode?`<td><button class="btn small" type="button" data-padsalvar="${f}" hidden>Salvar</button></td>`:""}</tr>`;}).join("")}</tbody>`;}
$("#ctPadTab").addEventListener("input",e=>{const tr=e.target.closest("tr[data-padf]");if(!tr)return;const P=ctPad(+tr.dataset.padf)||{};let mud=false;
  tr.querySelectorAll("input[data-padk]").forEach(i=>{const m=i.value.trim()!==(P[i.dataset.padk]||"");i.classList.toggle("mudou",m);mud=mud||m;});tr.querySelector("[data-padsalvar]").hidden=!mud;});
$("#ctPadTab").addEventListener("keydown",e=>{if(e.key==="Enter"){const b=e.target.closest("tr")&&e.target.closest("tr").querySelector("[data-padsalvar]");if(b&&!b.hidden)b.click();}});
$("#ctPadTab").addEventListener("click",async e=>{const b=e.target.closest("[data-padsalvar]");if(!b)return;const f=+b.dataset.padsalvar,tr=b.closest("tr"),v=k=>tr.querySelector(`input[data-padk="${k}"]`).value.trim();
  b.disabled=true;try{CT.frentes=await rpc("molh_cont_frente_salvar",{p_token:token,p_ambiente:OC_AMBIENTE,p_frente:f,p_ordem_corte:v("ordem_corte"),p_fazenda:v("fazenda"),p_troca_turno:v("troca_turno")})||[];
    ctPadRender();if(CT.frente===f)ctPreencher();ctContador();setMsg("#ctPadMsg",`Frente ${f} salva: a contingência já usa esses dados.`);}catch(err){setMsg("#ctPadMsg",msgErr(err),true);b.disabled=false;}});
async function ctCarregar(){if(!CT.carregado){CT.carregado=true;ctHoraAuto();const h=ctHojeLocal();$("#ctfDe").value=h;$("#ctfAte").value=h;
    $("#ctGerar").hidden=!canReg();$("#ctForm").hidden=!canReg();if(!canReg())setMsg("#ctMsg","Seu perfil só consulta: gerar contingência é para operador e administrador.",true);}
  await ctCarregarLista();ctPadRender();if(CT.frente)ctPreencher();ctFontes();}
async function ctCarregarLista(quieto){try{const de=$("#ctfDe").value||null;const hoje=ctHojeLocal();
    const r=await rpc("molh_cont_lista",{p_token:token,p_ambiente:OC_AMBIENTE,p_de:de&&de<hoje?de:hoje,p_ate:null});
    CT.lista=r.registros||[];CT.diaVisto=hoje;const fr0=JSON.stringify(CT.frentes||[]);CT.frentes=r.frentes||[];
    if(JSON.stringify(CT.frentes)!==fr0){if(!document.querySelector("#ctPadTab input.mudou"))ctPadRender();if(CT.frente&&!$("#ctOC").matches(":focus")&&!$("#ctFaz").matches(":focus"))ctPreencher();}ctContador();ctHist();}
  catch(err){if(!quieto)$("#ctHist").innerHTML=`<p class="hint err" style="padding:12px">${esc(msgErr(err))}</p>`;}}
/* contador do dia (zera à meia-noite) e, por frente, quantas no turno de agora */
function ctContador(){const hoje=ctHojeLocal(),H=ctAtivas().filter(x=>x.dia===hoje),agora=Date.now();$("#ctHoje").textContent=H.length;
  $("#ctDia").textContent=`${ctDataBR(hoje)} · zera à meia-noite`;
  $("#ctPorFrente").innerHTML=CT_FRENTES.map(f=>{const T=ctTurnoDe(f,agora),n=H.filter(x=>x.frente===f).length,nt=ctAtivas().filter(x=>x.frente===f&&ctNoTurno(x,T)).length;
    return `<span class="${n?"tem":""}">Frente ${f} <b>${n}</b> <small>· turno ${T.letra}: ${nt}</small></span>`;}).join("");
  $("#ctFrente").innerHTML=CT_FRENTES.map(f=>{const n=CT.lista.filter(x=>x.dia===hoje&&x.frente===f).reduce((m,x)=>Math.max(m,x.numero),0),T=ctTurnoDe(f,agora);
    return `<button type="button" role="radio" data-f="${f}" aria-checked="${CT.frente===f}">F${f}<small>turno ${T.letra} · nº ${n+1}</small></button>`;}).join("");
  const iv=ctIntervalo();$("#ctTurnoAgora").textContent=CT.frente&&iv?`· carga no ${ctTurnoTxt(ctTurnoDe(CT.frente,iv.fim))}`:"";}
$("#ctFrente").addEventListener("click",e=>{const b=e.target.closest("button[data-f]");if(b)ctSetFrente(+b.dataset.f);});
/* a cada 30 s: horário da última hora; vira o dia (zera o contador); com a aba aberta, traz o que os outros geraram */
let ctTick=0;setInterval(()=>{if(!token||!CT.carregado)return;const hoje=ctHojeLocal(),aberta=!$("#v-contingencia").hidden&&document.visibilityState==="visible";ctHoraAuto();
  if(hoje!==CT.diaVisto){CT.diaVisto=hoje;if($("#ctfAte").value<hoje){$("#ctfDe").value=hoje;$("#ctfAte").value=hoje;}}
  ctContador();if(aberta&&(++ctTick%2===0))ctCarregarLista(true);},30000);
function ctIntervalo(){const D=$("#ctData").value,a=$("#ctDe").value,b=$("#ctAte").value;if(!D||!a||!b)return null;
  const ini=new Date(D+"T"+a).getTime();let fim=new Date(D+"T"+b).getTime();if(fim<=ini)fim+=864e5;return {ini,fim};}
function ctMonitInfo(){let t0=Infinity,t1=-Infinity;for(const r of MN.rows){if(r.t<t0)t0=r.t;if(r.t>t1)t1=r.t;}return {n:MN.rows.length,t0,t1};}
function ctFontes(av){const I=ctMonitInfo(),D=CT.disp,p=[];
  p.push(I.n?`Monit: ${MN.salvoInfo?`importado por ${esc(MN.salvoInfo.nome||"—")} ${mnQuando(MN.salvoInfo.em)}, `:""}leituras de ${ctDM(I.t0)} ${ctHM(I.t0)} a ${ctDM(I.t1)} ${ctHM(I.t1)}`:`<span class="av">Nenhum monit carregado: importe na aba Monit RPM para trazer os operadores.</span>`);
  if(D){const c=D.ultima_coleta;p.push(`Disponibilidade (planilha do Drive): ${c?`lida às ${ctHM(c.em)}${c.arquivo_modificado?`, planilha alterada ${ctDM(c.arquivo_modificado)} ${ctHM(c.arquivo_modificado)}`:""}${c.ok?"":' <span class="er">(a última leitura deu erro)</span>'}`:"sem leitura"}`);}
  if(av)p.push(`<span class="av">${esc(av)}</span>`);$("#ctFontes").innerHTML=p.join(" · ");}
async function ctMonit(){if(typeof mnRestaurar==="function"){await mnRestaurar();for(let i=0;i<60&&MN.restaurando;i++)await new Promise(r=>setTimeout(r,500));}}
/* frotas da frente: monit (no horário da carga e no turno) + planilha de disponibilidade (manutenção) */
function ctCandidatos(F,ini,fim,T){const W0=ini-3e5,W1=fim+3e5,A0=Math.min(T.ini,W0),M=new Map(),porEq=new Map(),manMon=new Map();
  for(const r of MN.rows){if(r.t<A0-6e5||r.t>W1)continue;(porEq.get(r.eq)||porEq.set(r.eq,[]).get(r.eq)).push(r);}
  const opsInt=new Map(),opsTur=new Map(),add=(mp,eq,o,v,t)=>{const m=mp.get(eq)||mp.set(eq,new Map()).get(eq),a=m.get(o)||{v:0,t:0};a.v+=v;a.t=Math.max(a.t,t);m.set(o,a);};
  for(const [eq,L] of porEq){L.sort((a,b)=>a.t-b.t);
    for(let i=0;i<L.length;i++){const r=L[i],tp=ctTipo(r.tipo);if(!tp)continue;const prox=i+1<L.length?L[i+1].t:r.t+6e4,fimL=Math.min(prox,r.t+6e5);
      const o=r.oper&&r.oper!=="Sem Operador"?r.oper:null,noInt=fimL>W0&&r.t<=W1,noTur=fimL>T.ini&&r.t<=W1;
      const dInt=noInt?Math.max(0,Math.min(fimL,W1)-Math.max(r.t,W0))/6e4:0,dTur=noTur?Math.max(0,Math.min(fimL,W1)-Math.max(r.t,T.ini))/6e4:0;
      if(o&&noInt)add(opsInt,String(eq),o,(r.lig?dInt:0)+.001,r.t);if(o&&noTur)add(opsTur,String(eq),o,(r.lig?dTur:0)+.001,r.t);
      if(noInt&&/manuten|reforma/i.test(r.g||""))manMon.set(String(eq),r.g);
      if(!(mnEhFrente(r.g)&&mnFrN(r.g)===F)||!noTur)continue;
      const k=tp+"|"+eq;let c=M.get(k);if(!c){c={tipo:tp,frota:String(eq),min:0,leitInt:0};M.set(k,c);}
      if(noInt){c.leitInt++;if(r.lig)c.min+=dInt;}}}
  const D=CT.disp||{maquinas:[],manutencao:[]};
  for(const m of D.maquinas||[]){if(m.frente!==F)continue;const tp=m.tipo==="Colhedora"?"Colhedora":"Transbordo",k=tp+"|"+m.frota;
    if(!M.has(k))M.set(k,{tipo:tp,frota:String(m.frota),min:0,leitInt:0,soPlanilha:true});}
  const man=new Map();for(const h of D.manutencao||[]){const k=String(h.frota);if(!man.has(k))man.set(k,h);}
  const usos=new Map(),usosOp=new Map();
  for(const x of ctAtivas()){if(!ctNoTurno(x,T))continue;for(const m of x.maquinas||[]){usos.set(String(m.frota),(usos.get(String(m.frota))||0)+1);if(m.operador){const k=ctNorm(m.operador);usosOp.set(k,(usosOp.get(k)||0)+1);}}}
  const top=mp=>mp?[...mp.entries()].sort((a,b)=>b[1].v-a[1].v||b[1].t-a[1].t)[0]:null;
  return [...M.values()].map(c=>{const h=man.get(c.frota),ti=top(opsInt.get(c.frota)),tt=top(opsTur.get(c.frota));let nivel,motivo="";
    if(h){nivel=9;motivo=`${CT_MANUT[h.status]||h.status} desde ${ctDM(h.desde)} ${ctHM(h.desde)}${h.ate?` até ${ctDM(h.ate)} ${ctHM(h.ate)}`:""}${h.motivo?" · "+h.motivo:""}`;}
    else if(manMon.has(c.frota)){nivel=9;motivo="no monit: "+mnCap(manMon.get(c.frota));}
    else if(c.leitInt&&c.min>=1)nivel=0;else if(c.soPlanilha)nivel=2;else nivel=1;
    const oper=ti?ti[0]:tt?tt[0]:"",fonte=ti?"hora":tt?"turno":"";
    return {tipo:c.tipo,frota:c.frota,oper,fonte,min:Math.round(c.min),usos:usos.get(c.frota)||0,usosOp:oper?usosOp.get(ctNorm(oper))||0:0,nivel,motivo,esc:false};});}
/* sorteio: primeiro as que operaram no horário; entre elas, as frotas e operadores menos usados no turno; sem repetir operador */
const ctAleat=n=>{try{const u=new Uint32Array(1);crypto.getRandomValues(u);return u[0]/4294967296*n|0;}catch(e){return Math.random()*n|0;}};
function ctSortear(L,q){const ops=new Set();
  for(const tp of ["Colhedora","Transbordo"]){const pool=L.filter(x=>x.tipo===tp&&x.nivel<9);
    for(let i=pool.length-1;i>0;i--){const j=ctAleat(i+1);[pool[i],pool[j]]=[pool[j],pool[i]];}
    const peso=x=>Math.max(x.usos,x.usosOp||0);pool.sort((a,b)=>a.nivel-b.nivel||peso(a)-peso(b));let n=0;
    for(const x of pool){if(n>=q[tp])break;const o=x.oper?ctNorm(x.oper):"";if(o&&ops.has(o))continue;x.esc=true;n++;if(o)ops.add(o);}}}
$("#ctGerar").addEventListener("click",async()=>{const F=CT.frente;if(!F)return setMsg("#ctMsg",ERROS.CONT_SEM_FRENTE,true);
  const cam=$("#ctCam").value.trim(),mot=$("#ctMot").value.trim();if(!cam){$("#ctCam").focus();return setMsg("#ctMsg","Digite o caminhão.",true);}if(!mot){$("#ctMot").focus();return setMsg("#ctMsg","Digite o código do motorista.",true);}
  ctHoraAuto();const iv=ctIntervalo();if(!iv)return setMsg("#ctMsg",ERROS.CONT_SEM_HORARIO,true);if(iv.fim-iv.ini>12*36e5)return setMsg("#ctMsg","O intervalo passa de 12 horas. Confira o de/até.",true);
  const b=$("#ctGerar");b.disabled=true;setMsg("#ctMsg","Gerando…");
  try{await ctMonit();CT.disp=await rpc("molh_cont_disp",{p_token:token,p_ambiente:OC_AMBIENTE,p_ini:new Date(iv.ini).toISOString(),p_fim:new Date(iv.fim).toISOString()});
    await ctCarregarLista(true);const T=ctTurnoDe(F,iv.fim),L=ctCandidatos(F,iv.ini,iv.fim,T),q={Colhedora:Math.max(0,+$("#ctQC").value||0),Transbordo:Math.max(0,+$("#ctQT").value||0)};
    ctSortear(L,q);const esc_=L.filter(x=>x.esc);if(!esc_.length)throw new Error("CONT_SEM_MAQUINAS");
    const I=ctMonitInfo();let av="";if(!I.n)av="Sem monit carregado: frotas da planilha de disponibilidade, sem operador.";else if(I.t1<iv.ini)av=`O monit vai só até ${ctDM(I.t1)} ${ctHM(I.t1)}: importe um mais novo no Monit RPM para trazer quem operou na hora.`;
    const ord=x=>(x.tipo==="Colhedora"?0:1),maq=esc_.sort((a,c)=>ord(a)-ord(c)).map(x=>({tipo:x.tipo,frota:x.frota,operador:x.oper||"",fonte:x.fonte,operando:x.nivel===0,minutos:x.min}));
    const d={frente:F,turno:T.letra,turno_ini:new Date(T.ini).toISOString(),carga_ini:new Date(iv.ini).toISOString(),carga_fim:new Date(iv.fim).toISOString(),caminhao:cam,motorista:mot,
      ordem_corte:$("#ctOC").value.trim(),fazenda:$("#ctFaz").value.trim(),motivo:$("#ctMotivo").value,maquinas:maq,
      descartadas:L.filter(x=>x.nivel===9).map(x=>({tipo:x.tipo,frota:x.frota,motivo:x.motivo})),
      monit:I.n?{arqs:MN.arqs,t0:new Date(I.t0).toISOString(),t1:new Date(I.t1).toISOString(),importado_por:MN.salvoInfo&&MN.salvoInfo.nome,importado_em:MN.salvoInfo&&MN.salvoInfo.em}:null};
    const r=await rpc("molh_cont_salvar",{p_token:token,p_ambiente:OC_AMBIENTE,p_dados:d});
    $("#ctCam").value="";$("#ctMot").value="";CT.horaManual=false;ctHoraAuto();await ctCarregarLista(true);ctPadRender();ctPreencher();
    const nota=["Colhedora","Transbordo"].map(tp=>{const T2=L.filter(x=>x.tipo===tp),mn=T2.filter(x=>x.nivel===9).length,e=T2.filter(x=>x.esc),n=k=>e.filter(x=>x.nivel===k).length,semOp=e.filter(x=>!x.oper).length;
      return `${tp==="Colhedora"?"Colhedoras":"Transbordos"}: ${e.length} de ${q[tp]} (${[n(0)?`${n(0)} operando no horário`:"",n(1)?`${n(1)} parada${n(1)>1?"s":""} no horário`:"",n(2)?`${n(2)} sem leitura no monit`:""].filter(Boolean).join(", ")})${semOp?` · ${semOp} sem operador no monit no turno`:""}${mn?` · ${mn} em manutenção, fora`:""}`;}).join(" · ");
    ctFontes(av);await ctMostrar(r,nota);$("#ctDesfazer").hidden=false;setMsg("#ctMsg",`Contingência nº ${r.numero} da Frente ${r.frente} gerada (${r.numero_dia}ª do dia).`);$("#ctCam").focus();}
  catch(err){setMsg("#ctMsg",msgErr(err),true);}finally{b.disabled=false;}});
$("#ctCam").addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();$("#ctMot").focus();}});
$("#ctMot").addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();$("#ctGerar").click();}});
/* imagem no modelo da planilha (CONTINGÊNCIA DE CARGAS) */
function ctDesenhar(cv,x,k){const col=(x.maquinas||[]).filter(m=>m.tipo==="Colhedora"),tra=(x.maquinas||[]).filter(m=>m.tipo!=="Colhedora"),temTurno=(x.maquinas||[]).some(m=>m.fonte==="turno");
  const info=[["Nº contingência",`${x.numero}  (Frente ${x.frente} · ${x.numero_dia}ª do dia)`],["Data",ctDataBR(x.dia)],["Turno",x.turno?`${x.turno}${x.turno_ini?` (${ctHM(x.turno_ini)}–${ctHM(new Date(x.turno_ini).getTime()+8*36e5)})`:""}`:"—"],
    ["Horário da carga",`${ctDM(x.carga_ini)} ${ctHM(x.carga_ini)} às ${ctHM(x.carga_fim)}`],["Nº ordem de corte",x.ordem_corte||"—"],["Frente",String(x.frente)],["Fazenda",x.fazenda||"—"],
    ["Caminhão",x.caminhao||"—"],["Cód. do motorista",x.motorista||"—"],["Motivo",x.motivo||"—"]];
  const W=640,rh=30,top=10,cab=74,x0=12,x1=W-12,xl=x0+190,xf=xl+86,secs=(col.length?col.length+1:0)+(tra.length?tra.length+1:0),H=top+cab+rh*(info.length+secs)+(temTurno?54:40);k=k||2;
  cv.width=W*k;cv.height=H*k;const c=cv.getContext("2d");c.setTransform(k,0,0,k,0,0);c.fillStyle="#fff";c.fillRect(0,0,W,H);c.textBaseline="middle";
  const F=(w,sz)=>`${w} ${sz}px 'IBM Plex Sans',Arial,sans-serif`,fit=(t,max,w,sz)=>{let f=sz;c.font=F(w,f);while(c.measureText(t).width>max&&f>9){f--;c.font=F(w,f);}};
  const L=typeof PAR_IMGS!=="undefined"&&PAR_IMGS["logo-crv"];if(L&&L.complete&&L.naturalWidth){const lw=104;c.drawImage(L,x0+2,top+(cab-lw*L.naturalHeight/L.naturalWidth)/2,lw,lw*L.naturalHeight/L.naturalWidth);}
  c.fillStyle="#1f3864";c.textAlign="center";c.font=F(700,21);c.fillText("CONTINGÊNCIA DE CARGAS",W/2+20,top+24);c.font=F(500,13);c.fillStyle="#44546a";c.fillText("C.O.A · Centro de Operações Agrícolas",W/2+20,top+48);
  c.fillStyle="#1f3864";c.fillRect(x1-92,top+6,92,cab-14);c.fillStyle="#fff";c.font=F(500,12);c.fillText("Nº",x1-46,top+18);c.font=F(700,28);c.fillText(String(x.numero),x1-46,top+42);c.font=F(500,11);c.fillText("Frente "+x.frente,x1-46,top+60);
  let y=top+cab;const linha=(a,b,bg)=>{c.fillStyle=bg;c.fillRect(x0,y,x1-x0,rh);c.fillStyle="#111";c.textAlign="left";c.font=F(500,14);c.fillText(a,x0+8,y+rh/2+1);
    fit(b,x1-xl-14,600,15);c.fillText(b,xl+8,y+rh/2+1);y+=rh;};
  const y0=y;info.forEach(([a,b])=>linha(a,b,"#f2f2f2"));
  const sec=(tit,L2,bg,nome)=>{if(!L2.length)return;c.fillStyle=bg;c.fillRect(x0,y,x1-x0,rh);c.fillStyle="#1f3864";c.textAlign="left";c.font=F(700,14);c.fillText(tit,x0+8,y+rh/2+1);
    c.font=F(600,12);c.fillText("FROTA",xl+8,y+rh/2+1);c.fillText("OPERADOR",xf+8,y+rh/2+1);y+=rh;
    L2.forEach((m,i)=>{c.fillStyle="#fff";c.fillRect(x0,y,x1-x0,rh);c.fillStyle="#111";c.font=F(500,14);c.fillText(`${nome} ${String(i+1).padStart(2,"0")}`,x0+8,y+rh/2+1);
      c.font=F(700,15);c.fillText(String(m.frota),xl+8,y+rh/2+1);const op=(m.operador||"—").toUpperCase()+(m.fonte==="turno"?" *":"");fit(op,x1-xf-14,500,14);c.fillText(op,xf+8,y+rh/2+1);y+=rh;});};
  sec("COLHEDORAS",col,"#e2efda","Colhedora");sec("TRANSBORDOS",tra,"#dae3f3","Transbordo");
  c.strokeStyle="#1b1b1b";c.lineWidth=1.2;c.strokeRect(x0,y0,x1-x0,y-y0);c.beginPath();for(let yy=y0+rh;yy<y;yy+=rh){c.moveTo(x0,yy);c.lineTo(x1,yy);}c.moveTo(xl,y0);c.lineTo(xl,y);c.stroke();
  let ys=y0+rh*info.length;c.beginPath();if(col.length){c.moveTo(xf,ys+rh);c.lineTo(xf,ys+rh*(col.length+1));ys+=rh*(col.length+1);}if(tra.length){c.moveTo(xf,ys+rh);c.lineTo(xf,ys+rh*(tra.length+1));}c.stroke();
  c.lineWidth=2.4;c.beginPath();c.moveTo(x0,y0+rh*info.length);c.lineTo(x1,y0+rh*info.length);if(col.length&&tra.length){const yt=y0+rh*(info.length+col.length+1);c.moveTo(x0,yt);c.lineTo(x1,yt);}c.stroke();
  c.fillStyle="#6b7280";c.font=F(400,11);c.textAlign="left";const mo=x.monit&&x.monit.importado_em?` · operadores pelo monit (importado ${ctDM(x.monit.importado_em)} ${ctHM(x.monit.importado_em)})`:x.monit?" · operadores pelo monit":"";
  let yr=y+20;if(temTurno){c.fillText("* operador do turno (sem leitura no monit na hora da carga)",x0,yr);yr+=15;}
  c.fillText(`Gerado na Central COA por ${x.criado_por_nome||"—"} em ${ctDM(x.criado_em)} ${ctHM(x.criado_em)}${mo}`,x0,yr);}
function ctTexto(x){const col=(x.maquinas||[]).filter(m=>m.tipo==="Colhedora"),tra=(x.maquinas||[]).filter(m=>m.tipo!=="Colhedora"),l=[],op=m=>(m.operador||"sem operador no monit")+(m.fonte==="turno"?" (turno)":"");
  l.push(`*CONTINGÊNCIA DE CARGAS Nº ${x.numero} – FRENTE ${x.frente}*`);l.push(`DATA: ${ctDataBR(x.dia)} · TURNO ${x.turno||"—"} · CARGA: ${ctDM(x.carga_ini)} ${ctHM(x.carga_ini)} ÀS ${ctHM(x.carga_fim)}`);
  l.push(`ORDEM DE CORTE: ${x.ordem_corte||"—"} · FAZENDA: ${x.fazenda||"—"}`);l.push(`CAMINHÃO: ${x.caminhao||"—"} · MOTORISTA: ${x.motorista||"—"}`);l.push(`MOTIVO: ${x.motivo||"—"}`);
  if(col.length){l.push("");l.push("*COLHEDORAS*");col.forEach(m=>l.push(`${m.frota} – ${op(m)}`));}
  if(tra.length){l.push("");l.push("*TRANSBORDOS*");tra.forEach(m=>l.push(`${m.frota} – ${op(m)}`));}
  l.push("");l.push(`${x.numero_dia}ª CONTINGÊNCIA DO DIA (TODAS AS FRENTES)`);return l.join("\n").toUpperCase();}
async function ctMostrar(x,nota){if(document.fonts&&document.fonts.ready)await document.fonts.ready;CT.atual=x;const cv=$("#ctCanvas");ctDesenhar(cv,x,2.5);
  CT.blob=await new Promise(r=>cv.toBlob(r,"image/png"));$("#ctTexto").value=ctTexto(x);$("#ctResTit").textContent=`Contingência nº ${x.numero} · Frente ${x.frente} · ${ctDataBR(x.dia)}${x.turno?" · turno "+x.turno:""}${x.excluido_em?" (excluída)":""}`;
  $("#ctResNota").textContent=nota||"";$("#ctDesfazer").hidden=true;
  const f=new File([CT.blob],ctNomeArq(x),{type:"image/png"});$("#ctComp").hidden=!(navigator.canShare&&navigator.canShare({files:[f]}));$("#ctRes").hidden=false;$("#ctRes").scrollIntoView({behavior:"smooth",block:"nearest"});}
const ctNomeArq=x=>`Contingencia_F${x.frente}_${x.dia}_n${x.numero}.png`;
$("#ctBaixar").addEventListener("click",()=>{if(CT.blob)baixarArquivo(CT.blob,ctNomeArq(CT.atual));});
$("#ctCopImg").addEventListener("click",async()=>{try{await navigator.clipboard.write([new ClipboardItem({"image/png":CT.blob})]);setMsg("#ctMsg","Imagem copiada. Cole no WhatsApp (Ctrl+V).");}catch(e){setMsg("#ctMsg","Este navegador não deixou copiar. Use Baixar imagem.",true);}});
$("#ctCopTxt").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("#ctTexto").value);setMsg("#ctMsg","Texto copiado.");}catch(e){$("#ctTexto").select();setMsg("#ctMsg","Selecione o texto e copie (Ctrl+C).",true);}});
$("#ctComp").addEventListener("click",async()=>{try{await navigator.share({files:[new File([CT.blob],ctNomeArq(CT.atual),{type:"image/png"})],text:$("#ctTexto").value});}catch(e){}});
$("#ctFechar").addEventListener("click",()=>{$("#ctRes").hidden=true;});
$("#ctDesfazer").addEventListener("click",async e=>{const b=e.currentTarget,x=CT.atual;if(!x)return;if(b.dataset.arm!=="1"){b.dataset.arm="1";b.textContent="Confirmar: excluir esta";setTimeout(()=>{b.dataset.arm="";b.textContent="Desfazer";},4000);return;}
  try{await rpc("molh_cont_excluir",{p_token:token,p_ambiente:OC_AMBIENTE,p_id:x.id});b.dataset.arm="";b.textContent="Desfazer";$("#ctRes").hidden=true;await ctCarregarLista();setMsg("#ctMsg",`Contingência nº ${x.numero} da Frente ${x.frente} desfeita (excluída).`);}catch(err){setMsg("#ctMsg",msgErr(err),true);}});
/* histórico */
function ctFiltrados(){const de=$("#ctfDe").value,ate=$("#ctfAte").value,fr=$("#ctfFrente").value,tu=$("#ctfTurno").value,exc=$("#ctfExc").checked;
  return CT.lista.filter(x=>(!de||x.dia>=de)&&(!ate||x.dia<=ate)&&(!fr||String(x.frente)===fr)&&(!tu||x.turno===tu)&&(exc||!x.excluido_em));}
const ctMaqTxt=(x,tp)=>(x.maquinas||[]).filter(m=>(m.tipo==="Colhedora")===(tp==="Colhedora")).map(m=>`${m.frota}${m.operador?" – "+m.operador+(m.fonte==="turno"?" (turno)":""):""}`).join(", ");
function ctHist(){const L=ctFiltrados();$("#ctHistNota").textContent=`${L.length} no filtro`;
  $("#ctHist").innerHTML=L.length?`<table><thead><tr><th></th><th>Nº</th><th>Dia</th><th>Frente</th><th>Turno</th><th>Carga</th><th>Caminhão</th><th>Motorista</th><th>Ordem de corte</th><th>Fazenda</th><th>Motivo</th><th>Colhedoras</th><th>Transbordos</th><th>Gerado por</th></tr></thead><tbody>${L.map(x=>`<tr class="${x.excluido_em?"exc":""}"><td><button class="btn ghost small" type="button" data-ctver="${x.id}">Ver</button>${!x.excluido_em&&canReg()?` <button class="btn danger small" type="button" data-ctdel="${x.id}">Excluir</button>`:""}</td><td><b>${x.numero}</b> <small class="hint">(${x.numero_dia}ª)</small></td><td>${ctDataBR(x.dia)}</td><td>${x.frente}</td><td>${esc(x.turno||"—")}</td><td>${ctDM(x.carga_ini)} ${ctHM(x.carga_ini)}–${ctHM(x.carga_fim)}</td><td>${esc(x.caminhao)}</td><td>${esc(x.motorista)}</td><td>${esc(x.ordem_corte)}</td><td>${esc(x.fazenda)}</td><td>${esc(x.motivo)}</td><td class="maq">${esc(ctMaqTxt(x,"Colhedora"))}</td><td class="maq">${esc(ctMaqTxt(x,"Transbordo"))}</td><td>${esc(x.criado_por_nome)} ${ctHM(x.criado_em)}${x.excluido_em?`<br><small>excluída por ${esc(x.excluido_por||"—")}</small>`:""}</td></tr>`).join("")}</tbody></table>`:'<p class="hint" style="padding:12px">Nenhuma contingência nesse filtro.</p>';}
["#ctfAte","#ctfFrente","#ctfTurno","#ctfExc"].forEach(id=>$(id).addEventListener("change",ctHist));
$("#ctfDe").addEventListener("change",()=>ctCarregarLista());
$("#ctHist").addEventListener("click",async e=>{const v=e.target.closest("[data-ctver]"),dl=e.target.closest("[data-ctdel]");
  if(v){const x=CT.lista.find(r=>String(r.id)===v.dataset.ctver);if(x)await ctMostrar(x);}
  if(dl){if(dl.dataset.arm!=="1"){dl.dataset.arm="1";dl.textContent="Confirmar";setTimeout(()=>{dl.dataset.arm="";dl.textContent="Excluir";},4000);return;}
    try{await rpc("molh_cont_excluir",{p_token:token,p_ambiente:OC_AMBIENTE,p_id:+dl.dataset.ctdel});await ctCarregarLista();setMsg("#ctMsg","Contingência excluída: saiu do contador.");}catch(err){setMsg("#ctMsg",msgErr(err),true);}}});
$("#ctExportar").addEventListener("click",()=>{const L=ctFiltrados(),q=v=>`"${String(v??"").replace(/"/g,'""')}"`,cab=["Dia","Nº na frente","Nº do dia","Frente","Turno","Carga início","Carga fim","Caminhão","Motorista","Ordem de corte","Fazenda","Motivo","Colhedoras","Transbordos","Gerado por","Gerado em","Excluída"];
  const linhas=L.map(x=>[ctDataBR(x.dia),x.numero,x.numero_dia,x.frente,x.turno||"",`${ctDataBR(ctDiaLocal(x.carga_ini))} ${ctHM(x.carga_ini)}`,`${ctDataBR(ctDiaLocal(x.carga_fim))} ${ctHM(x.carga_fim)}`,x.caminhao,x.motorista,x.ordem_corte,x.fazenda,x.motivo,ctMaqTxt(x,"Colhedora"),ctMaqTxt(x,"Transbordo"),x.criado_por_nome,`${ctDM(x.criado_em)} ${ctHM(x.criado_em)}`,x.excluido_em?"sim":""].map(q).join(";"));
  baixarArquivo(new Blob(["﻿"+[cab.join(";")].concat(linhas).join("\r\n")],{type:"text/csv;charset=utf-8"}),"Contingencias.csv");});
function allowed(){'''
R('function allowed(){',JS)
open(p,'w').write(s)
