"""Mudança (07/12/2026): Frota › Contingência — gera a contingência de cargas (substitui as abas "CONTIG FRENTE N" e
"CONTROLE DE CONTIG" da planilha ENTRADA DE CANA). Pedido do usuário: quando falta a informação no sistema da cana,
o operador preenchia à mão quem operou; agora a Central gera sozinha.
- Escolhe a frente, a data e o horário da carga (de/até) e preenche caminhão, motorista, ordem de corte, fazenda e motivo.
- "Gerar contingência" sorteia 2 colhedoras e 4 transbordos da frente (quantidades editáveis), distribuindo: o sorteio
  é entre as frotas e operadores menos usados em contingências no dia, sem repetir operador na mesma contingência
  ("Sortear de novo" troca o sorteio). Pedido do usuário (07/12/2026): seleção aleatória, tentando não repetir.
- Ordem de corte e fazenda ficam guardadas por frente no sistema (iguais para todos) e já vêm preenchidas; salvar uma
  contingência com outra ordem de corte ou fazenda atualiza o padrão da frente (quadro "Ordem de corte e fazenda de cada frente").
- Ficam de fora as frotas em manutenção no intervalo: MAN, PREV ou REF na planilha de disponibilidade do Google Drive
  (lida a cada 5 min; histórico em disp_maquina_hist) ou grupo de manutenção no monit. Também ficam desmarcadas as que
  estavam com o motor desligado ou sem leitura no monit. Tudo dá para trocar antes de salvar (marcar/desmarcar, incluir frota).
- O operador de cada frota vem do monit (o mesmo salvo para todos na aba Monit RPM): quem mais operou no intervalo.
- Salvar dá o número (nº do dia na frente e nº do dia geral), a imagem no modelo da planilha e o texto para o WhatsApp.
- Contador de contingências do dia (total e por frente) no topo; zera à meia-noite (horário de Brasília).
- Histórico com filtro, ver de novo, excluir (sai do contador; o número não volta) e exportar CSV.
- Banco: supabase/contingencia.sql (molh_contingencias, disp_maquina_hist, molh_cont_*); ambiente separa oficial e teste.
  Todos os perfis veem; gerar e excluir: operador e administrador."""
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
  CONT_SEM_FRENTE:"Escolha a frente.",CONT_SEM_HORARIO:"Informe o horário da carga (de e até).",CONT_SEM_MAQUINAS:"Marque pelo menos uma frota.",''')
# ---------- tela ----------
R('''  <section id="v-parametros" class="sec" hidden>''','''  <section id="v-contingencia" class="sec" hidden>
    <div class="ct-topo">
      <div class="ct-cont" id="ctContador"><b id="ctHoje">0</b><span>contingências hoje<small id="ctDia">zera à meia-noite</small></span></div>
      <div class="ct-porfr" id="ctPorFrente"></div>
    </div>
    <details class="ct-padroes" id="ctPadroes"><summary>Ordem de corte e fazenda de cada frente <span class="note" id="ctPadNota"></span></summary>
      <div class="tablebox"><table id="ctPadTab"></table></div><span class="msg" id="ctPadMsg"></span></details>
    <div class="ct-form" id="ctForm">
      <div class="ct-frentes"><span>Frente</span><div role="radiogroup" aria-label="Frente" id="ctFrente"></div></div>
      <label>Data da carga<input type="date" id="ctData"></label>
      <label>De<input type="time" id="ctDe"></label>
      <label>Até<input type="time" id="ctAte"></label>
      <label>Caminhão<input id="ctCam" inputmode="numeric" maxlength="10"></label>
      <label>Cód. do motorista<input id="ctMot" inputmode="numeric" maxlength="14"></label>
      <label>Nº ordem de corte<input id="ctOC" inputmode="numeric" maxlength="14"><small class="ct-pad" id="ctOCpad"></small></label>
      <label>Fazenda<input id="ctFaz" maxlength="30"><small class="ct-pad" id="ctFazpad"></small></label>
      <label class="ct-mot">Motivo<select id="ctMotivo"></select></label>
      <label class="ct-q">Colhedoras<input type="number" id="ctQC" min="0" max="8" step="1" value="2"></label>
      <label class="ct-q">Transbordos<input type="number" id="ctQT" min="0" max="12" step="1" value="4"></label>
    </div>
    <div class="actions"><button class="btn" type="button" id="ctGerar">Gerar contingência</button><span class="msg" id="ctMsg"></span></div>
    <p class="ct-fontes" id="ctFontes"></p>
    <div class="ct-prev" id="ctPrev" hidden>
      <div class="ct-prev-h"><b id="ctPrevTit">Frotas do rateio</b><span class="note" id="ctPrevNota"></span></div>
      <div class="ct-grupos" id="ctGrupos"></div>
      <div class="ct-add"><select id="ctAddTipo" aria-label="Tipo da frota"><option>Colhedora</option><option>Transbordo</option></select><input id="ctAddFrota" inputmode="numeric" maxlength="8" placeholder="Incluir outra frota" aria-label="Incluir outra frota"><button class="btn ghost small" type="button" id="ctAddBtn">Incluir</button></div>
      <div class="actions"><button class="btn" type="button" id="ctSalvar">Salvar contingência</button><button class="btn ghost" type="button" id="ctSortear">Sortear de novo</button><button class="btn ghost" type="button" id="ctCancelar">Cancelar</button><span class="msg" id="ctPrevMsg"></span></div>
    </div>
    <div class="ct-res" id="ctRes" hidden>
      <div class="ct-res-h"><b id="ctResTit">Contingência</b><span class="spacer"></span><button class="btn small" type="button" id="ctComp" hidden>Compartilhar</button><button class="btn ghost small" type="button" id="ctCopImg">Copiar imagem</button><button class="btn ghost small" type="button" id="ctBaixar">Baixar imagem</button><button class="btn ghost small" type="button" id="ctCopTxt">Copiar texto</button><button class="btn ghost small" type="button" id="ctFechar">Fechar</button></div>
      <div class="ct-res-c"><canvas id="ctCanvas" aria-label="Imagem da contingência"></canvas><textarea id="ctTexto" rows="14" aria-label="Texto da contingência"></textarea></div>
    </div>
    <div class="sec-head" style="margin-top:8px"><h2>Contingências geradas</h2><span class="note" id="ctHistNota"></span></div>
    <div class="filters">
      <label>De<input type="date" id="ctfDe"></label><label>Até<input type="date" id="ctfAte"></label>
      <label>Frente<select id="ctfFrente"><option value="">Todas</option></select></label>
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
.ct-porfr span b{color:var(--fg);font-variant-numeric:tabular-nums}.ct-porfr span.tem{border-color:var(--water);color:var(--fg)}
.ct-form{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;align-items:end;background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:12px 14px;box-shadow:var(--sombra,none)}
.ct-form[hidden]{display:none}.ct-form .ct-frentes{grid-column:1/-1}.ct-form .ct-mot{grid-column:span 2}
.ct-frentes{display:flex;flex-direction:column;gap:4px;font-size:13px;font-weight:500;color:var(--muted)}
.ct-frentes>div{display:flex;flex-wrap:wrap;gap:6px}
.ct-frentes button{min-width:64px;padding:9px 10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg);font:600 15px var(--body);cursor:pointer}
.ct-frentes button small{display:block;font-weight:400;font-size:11px;color:var(--muted)}
.ct-frentes button[aria-checked="true"]{background:var(--water);border-color:var(--water);color:#fff}.ct-frentes button[aria-checked="true"] small{color:#e6f0ff}
.ct-padroes{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:10px 14px;box-shadow:var(--sombra,none)}
.ct-padroes summary{cursor:pointer;font-weight:600;font-size:14px}.ct-padroes summary .note{font-weight:400;color:var(--muted);font-size:13px;margin-left:6px}
.ct-padroes .tablebox{margin-top:10px}.ct-padroes td{padding:6px 8px;vertical-align:middle}.ct-padroes td input{max-width:200px;padding:7px 8px}
.ct-padroes td.fr{font-weight:700;white-space:nowrap}.ct-padroes td small{color:var(--muted)}.ct-padroes input.mudou{background:color-mix(in srgb,#f1c232 30%,var(--bg));border-color:#d6a400}
.ct-pad{font-weight:400;font-size:11px;color:var(--muted);min-height:14px}
.ct-fontes{margin:0;font-size:13px;color:var(--muted)}.ct-fontes .av{color:var(--warn)}.ct-fontes .er{color:var(--late)}
.ct-prev,.ct-res{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:12px;box-shadow:var(--sombra,none);display:flex;flex-direction:column;gap:10px}
.ct-prev-h{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:baseline}.ct-prev-h .note{color:var(--muted);font-size:13px}
.ct-grupos{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:12px}
.ct-grupo h3{margin:0 0 6px;font-size:14px}.ct-grupo h3 small{font-weight:400;color:var(--muted)}
.ct-m{display:flex;flex-direction:row;align-items:center;gap:10px;text-align:left;font-weight:400;padding:8px 10px;border:1px solid var(--line);border-radius:8px;margin-bottom:6px;background:var(--bg);font-size:14px;color:var(--fg);cursor:pointer}
.ct-m input{width:20px;height:20px;flex:none}.ct-m b{font-variant-numeric:tabular-nums;min-width:52px}.ct-m .op{flex:1;min-width:0}
.ct-m small{color:var(--muted);font-size:12px;white-space:nowrap}.ct-m.esc{border-color:var(--water);background:var(--water-soft)}
.ct-m.fora{opacity:.75;cursor:default}.ct-m.fora .op{color:var(--muted)}.ct-m.manut{border-style:dashed}.ct-m.manut .op{color:var(--late)}
.ct-add{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.ct-add select{width:auto}.ct-add input{max-width:200px}
.ct-res-h{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.ct-res-h .spacer{flex:1}
.ct-res-c{display:grid;grid-template-columns:minmax(0,640px) minmax(240px,1fr);gap:12px;align-items:start}
.ct-res-c canvas{width:100%;height:auto;background:#fff;border-radius:6px;border:1px solid var(--line)}
.ct-res-c textarea{font:400 13px/1.45 ui-monospace,SFMono-Regular,Menlo,monospace;min-height:260px}
@media (max-width:900px){.ct-res-c{grid-template-columns:1fr}}
.ct-chk span{display:flex;align-items:center;gap:6px;min-height:40px;color:var(--fg)}.ct-chk input{width:18px;height:18px}
#ctHist td{white-space:nowrap}#ctHist td.maq{white-space:normal;min-width:220px;font-size:13px}#ctHist tr.exc td{opacity:.5;text-decoration:line-through}#ctHist tr.exc td:first-child{text-decoration:none;opacity:1}
</style>
</head>''')
JS=r'''/* ===== Contingência de cargas: rateio das frotas da frente, sem as que estão em manutenção, operador pelo monit ===== */
const CT={lista:[],hoje:"",frente:null,prev:null,disp:null,atual:null,blob:null,carregado:false,diaVisto:""};
const CT_FRENTES=[1,2,3,4,5,11,20];
const CT_MOTIVOS=["Sistema travou ou não puxou","Apontamento da frente","Apontamento do caminhão","Bordo com problema","Computador balança travou","Outro"];
const CT_MANUT={MAN:"manutenção",PREV:"preventiva",REF:"reforma"};
const ctHojeLocal=()=>new Intl.DateTimeFormat("en-CA",{timeZone:"America/Sao_Paulo",year:"numeric",month:"2-digit",day:"2-digit"}).format(new Date());
const ctHM=t=>{const d=new Date(t);return isNaN(d)?"":String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0");};
const ctDM=t=>{const d=new Date(t);return isNaN(d)?"":String(d.getDate()).padStart(2,"0")+"/"+String(d.getMonth()+1).padStart(2,"0");};
const ctDataBR=d=>d?String(d).slice(0,10).split("-").reverse().join("/"):"";
const ctDiaLocal=t=>{const d=new Date(t);return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");};
const ctTipo=t=>/colhedora/i.test(t||"")?"Colhedora":/transbordo|trator/i.test(t||"")?"Transbordo":null;
const ctNorm=t=>String(t||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").trim().toUpperCase();
const ctPad=f=>(CT.frentes||[]).find(x=>x.frente===f)||null;
$("#ctMotivo").innerHTML=CT_MOTIVOS.map(m=>`<option>${esc(m)}</option>`).join("");
$("#ctfFrente").innerHTML='<option value="">Todas</option>'+CT_FRENTES.map(f=>`<option value="${f}">Frente ${f}</option>`).join("");
function ctAtivas(){return CT.lista.filter(x=>!x.excluido_em);}
function ctSetFrente(f){CT.frente=f;document.querySelectorAll("#ctFrente button").forEach(b=>b.setAttribute("aria-checked",+b.dataset.f===f?"true":"false"));
  ctPreencher();ctContador();}
/* ordem de corte e fazenda: o padrão guardado da frente */
function ctPreencher(){const P=CT.frente?ctPad(CT.frente):null;$("#ctOC").value=P?P.ordem_corte:"";$("#ctFaz").value=P?P.fazenda:"";ctPadNotas();}
function ctPadNotas(){const P=CT.frente?ctPad(CT.frente):null,n=(id,campo)=>{const v=$(id).value.trim();$(id+"pad").textContent=!CT.frente?"":!P||!P[campo]?"sem padrão: salvar guarda para a frente":v===P[campo]?"padrão da frente":"diferente do padrão: salvar atualiza a frente";};
  n("#ctOC","ordem_corte");n("#ctFaz","fazenda");}
["#ctOC","#ctFaz"].forEach(id=>$(id).addEventListener("input",ctPadNotas));
function ctPadRender(){const pode=canReg(),F=CT.frentes||[],setadas=F.filter(x=>x.ordem_corte||x.fazenda).length;
  $("#ctPadNota").textContent=`${setadas} de ${CT_FRENTES.length} frentes preenchidas · já vêm na contingência`;if(!setadas&&pode&&!CT.padAberto){CT.padAberto=true;$("#ctPadroes").open=true;}
  $("#ctPadTab").innerHTML=`<thead><tr><th>Frente</th><th>Nº ordem de corte</th><th>Fazenda</th><th>Atualizado</th>${pode?"<th></th>":""}</tr></thead><tbody>${CT_FRENTES.map(f=>{const P=ctPad(f)||{};
    return `<tr data-padf="${f}"><td class="fr">Frente ${f}</td><td>${pode?`<input data-padk="ordem_corte" value="${esc(P.ordem_corte||"")}" inputmode="numeric" maxlength="14" aria-label="Ordem de corte da frente ${f}">`:esc(P.ordem_corte||"—")}</td><td>${pode?`<input data-padk="fazenda" value="${esc(P.fazenda||"")}" maxlength="30" aria-label="Fazenda da frente ${f}">`:esc(P.fazenda||"—")}</td><td><small>${P.atualizado_em?`${esc(P.atualizado_por||"—")} ${ctDM(P.atualizado_em)} ${ctHM(P.atualizado_em)}`:"—"}</small></td>${pode?`<td><button class="btn small" type="button" data-padsalvar="${f}" hidden>Salvar</button></td>`:""}</tr>`;}).join("")}</tbody>`;}
$("#ctPadTab").addEventListener("input",e=>{const tr=e.target.closest("tr[data-padf]");if(!tr)return;const P=ctPad(+tr.dataset.padf)||{};let mud=false;
  tr.querySelectorAll("input[data-padk]").forEach(i=>{const m=i.value.trim()!==(P[i.dataset.padk]||"");i.classList.toggle("mudou",m);mud=mud||m;});tr.querySelector("[data-padsalvar]").hidden=!mud;});
$("#ctPadTab").addEventListener("keydown",e=>{if(e.key==="Enter"){const b=e.target.closest("tr")&&e.target.closest("tr").querySelector("[data-padsalvar]");if(b&&!b.hidden)b.click();}});
$("#ctPadTab").addEventListener("click",async e=>{const b=e.target.closest("[data-padsalvar]");if(!b)return;const f=+b.dataset.padsalvar,tr=b.closest("tr"),v=k=>tr.querySelector(`input[data-padk="${k}"]`).value.trim();
  b.disabled=true;try{CT.frentes=await rpc("molh_cont_frente_salvar",{p_token:token,p_ambiente:OC_AMBIENTE,p_frente:f,p_ordem_corte:v("ordem_corte"),p_fazenda:v("fazenda")})||[];
    ctPadRender();if(CT.frente===f)ctPreencher();setMsg("#ctPadMsg",`Frente ${f} salva: a contingência já abre com esses dados.`);}catch(err){setMsg("#ctPadMsg",msgErr(err),true);b.disabled=false;}});
function ctHorarioPadrao(){const n=new Date(),r=new Date(Math.floor(n.getTime()/3e5)*3e5),a=new Date(r.getTime()-36e5);
  $("#ctData").value=ctDiaLocal(a);$("#ctDe").value=ctHM(a);$("#ctAte").value=ctHM(r);}
async function ctCarregar(){if(!CT.carregado){CT.carregado=true;ctHorarioPadrao();const h=ctHojeLocal();$("#ctfDe").value=h;$("#ctfAte").value=h;
    $("#ctGerar").hidden=!canReg();$("#ctForm").hidden=!canReg();if(!canReg())setMsg("#ctMsg","Seu perfil só consulta: gerar contingência é para operador e administrador.",true);}
  await ctCarregarLista();ctPadRender();if(CT.frente)ctPreencher();ctFontes();}
async function ctCarregarLista(quieto){try{const de=$("#ctfDe").value||null;const hoje=ctHojeLocal();
    const r=await rpc("molh_cont_lista",{p_token:token,p_ambiente:OC_AMBIENTE,p_de:de&&de<hoje?de:hoje,p_ate:null});
    CT.lista=r.registros||[];CT.hoje=r.hoje||hoje;CT.diaVisto=hoje;const fr0=JSON.stringify(CT.frentes||[]);CT.frentes=r.frentes||[];
    if(JSON.stringify(CT.frentes)!==fr0){const ab=$("#ctPadTab input.mudou");if(!ab)ctPadRender();if(CT.frente&&!$("#ctOC").matches(":focus")&&!$("#ctFaz").matches(":focus")&&!(CT.prev))ctPreencher();}ctContador();ctHist();}
  catch(err){if(!quieto)$("#ctHist").innerHTML=`<p class="hint err" style="padding:12px">${esc(msgErr(err))}</p>`;}}
/* contador do dia: conta as contingências de hoje (horário de Brasília); vira o dia, zera */
function ctContador(){const hoje=ctHojeLocal(),H=ctAtivas().filter(x=>x.dia===hoje);$("#ctHoje").textContent=H.length;
  $("#ctDia").textContent=`${ctDataBR(hoje)} · zera à meia-noite`;
  $("#ctPorFrente").innerHTML=CT_FRENTES.map(f=>{const n=H.filter(x=>x.frente===f).length;return `<span class="${n?"tem":""}">Frente ${f} <b>${n}</b></span>`;}).join("");
  $("#ctFrente").innerHTML=CT_FRENTES.map(f=>{const n=CT.lista.filter(x=>x.dia===hoje&&x.frente===f).reduce((m,x)=>Math.max(m,x.numero),0);
    return `<button type="button" role="radio" data-f="${f}" aria-checked="${CT.frente===f}">F${f}<small>próx. nº ${n+1}</small></button>`;}).join("");}
$("#ctFrente").addEventListener("click",e=>{const b=e.target.closest("button[data-f]");if(b){ctSetFrente(+b.dataset.f);$("#ctPrev").hidden=true;}});
/* uma vez por minuto: vira o dia (zera o contador) e, com a aba aberta, traz o que os outros geraram */
setInterval(()=>{if(!token||!CT.carregado)return;const hoje=ctHojeLocal(),aberta=!$("#v-contingencia").hidden&&document.visibilityState==="visible";
  if(hoje!==CT.diaVisto){CT.diaVisto=hoje;if($("#ctfAte").value<hoje){$("#ctfDe").value=hoje;$("#ctfAte").value=hoje;}ctContador();}
  if(aberta)ctCarregarLista(true);},60000);
function ctIntervalo(){const D=$("#ctData").value,a=$("#ctDe").value,b=$("#ctAte").value;if(!D||!a||!b)return null;
  const ini=new Date(D+"T"+a).getTime();let fim=new Date(D+"T"+b).getTime();if(fim<=ini)fim+=864e5;return {ini,fim};}
function ctMonitInfo(){let t0=Infinity,t1=-Infinity;for(const r of MN.rows){if(r.t<t0)t0=r.t;if(r.t>t1)t1=r.t;}return {n:MN.rows.length,t0,t1};}
function ctFontes(av){const I=ctMonitInfo(),D=CT.disp,p=[];
  p.push(I.n?`Monit: ${MN.salvoInfo?`importado por ${esc(MN.salvoInfo.nome||"—")} ${mnQuando(MN.salvoInfo.em)}, `:""}leituras de ${ctDM(I.t0)} ${ctHM(I.t0)} a ${ctDM(I.t1)} ${ctHM(I.t1)}`:`<span class="av">Nenhum monit carregado: importe na aba Monit RPM para trazer os operadores.</span>`);
  if(D){const c=D.ultima_coleta;p.push(`Disponibilidade (planilha do Drive): ${c?`lida às ${ctHM(c.em)}${c.arquivo_modificado?`, planilha alterada ${ctDM(c.arquivo_modificado)} ${ctHM(c.arquivo_modificado)}`:""}${c.ok?"":' <span class="er">(a última leitura deu erro)</span>'}`:"sem leitura"}`);}
  if(av)p.push(`<span class="av">${av}</span>`);$("#ctFontes").innerHTML=p.join(" · ");}
async function ctMonit(){if(typeof mnRestaurar==="function"){await mnRestaurar();for(let i=0;i<60&&MN.restaurando;i++)await new Promise(r=>setTimeout(r,500));}}
/* candidatos da frente no intervalo: monit (frente, operador, motor ligado) + planilha de disponibilidade (manutenção) */
function ctCandidatos(F,ini,fim){const W0=ini-6e5,W1=fim+6e5,M=new Map(),porEq=new Map(),manMon=new Map(),opsTodas=new Map();
  for(const r of MN.rows){if(r.t<W0-6e5||r.t>W1)continue;(porEq.get(r.eq)||porEq.set(r.eq,[]).get(r.eq)).push(r);}
  for(const [eq,L] of porEq){L.sort((a,b)=>a.t-b.t);
    for(let i=0;i<L.length;i++){const r=L[i],tp=ctTipo(r.tipo);if(!tp)continue;const prox=i+1<L.length?L[i+1].t:r.t+6e4;
      if(prox<W0&&i+1<L.length)continue;const a=Math.max(r.t,W0),b=Math.min(prox,r.t+6e5,W1),dur=b>a?(b-a)/6e4:0;
      const o=r.oper&&r.oper!=="Sem Operador"?r.oper:null;if(o){const m=opsTodas.get(eq)||opsTodas.set(eq,new Map()).get(eq);m.set(o,(m.get(o)||0)+(r.lig?dur:0)+.001);}
      if(/manuten|reforma/i.test(r.g||""))manMon.set(String(eq),r.g);
      if(!(mnEhFrente(r.g)&&mnFrN(r.g)===F))continue;
      const k=tp+"|"+eq;let c=M.get(k);if(!c){c={tipo:tp,frota:String(eq),min:0,leit:0,ops:new Map()};M.set(k,c);}
      c.leit++;if(r.lig)c.min+=dur;if(o)c.ops.set(o,(c.ops.get(o)||0)+(r.lig?dur:0)+.001);}}
  const D=CT.disp||{maquinas:[],manutencao:[]},stAtual=new Map();
  for(const m of D.maquinas||[]){if(m.frente!==F)continue;const tp=m.tipo==="Colhedora"?"Colhedora":"Transbordo",k=tp+"|"+m.frota;stAtual.set(String(m.frota),m);
    if(!M.has(k))M.set(k,{tipo:tp,frota:String(m.frota),min:0,leit:0,ops:new Map(),soPlanilha:true});}
  const man=new Map();for(const h of D.manutencao||[]){const k=String(h.frota);if(!man.has(k))man.set(k,h);}
  const I=ctMonitInfo(),cobre=I.n>0&&I.t0<=fim&&I.t1>=ini,hoje=ctHojeLocal(),usos=new Map(),usosOp=new Map();
  for(const x of ctAtivas()){if(x.dia!==hoje)continue;const t=new Date(x.criado_em).getTime();for(const m of x.maquinas||[]){const u=usos.get(String(m.frota))||{n:0,ult:0};u.n++;u.ult=Math.max(u.ult,t);usos.set(String(m.frota),u);
    if(m.operador){const k=ctNorm(m.operador);usosOp.set(k,(usosOp.get(k)||0)+1);}}}
  const L=[...M.values()].map(c=>{const top=[...c.ops.entries()].sort((a,b)=>b[1]-a[1])[0],u=usos.get(c.frota)||{n:0,ult:0},h=man.get(c.frota),s=stAtual.get(c.frota);
    let st="ok",motivo="";
    if(h){st="manut";motivo=`${CT_MANUT[h.status]||h.status} desde ${ctDM(h.desde)} ${ctHM(h.desde)}${h.ate?` até ${ctDM(h.ate)} ${ctHM(h.ate)}`:""}${h.motivo?" · "+h.motivo:""}`;}
    else if(manMon.has(c.frota)){st="manut";motivo="no monit: "+mnCap(manMon.get(c.frota));}
    else if(cobre&&!c.leit){st="semmon";motivo="sem leitura no monit nesse horário";}
    else if(cobre&&c.min<1){st="semop";motivo="motor desligado no intervalo";}
    return {tipo:c.tipo,frota:c.frota,oper:top?top[0]:"",min:Math.round(c.min),usos:u.n,usosOp:top?usosOp.get(ctNorm(top[0]))||0:0,ult:u.ult,st,motivo,planilha:s?s.status:"",esc:false};});
  return {L,cobre,I};}
function ctOrdenar(a,b){return a.usos-b.usos||a.ult-b.ult||b.min-a.min||a.frota.localeCompare(b.frota,"pt",{numeric:true});}
/* sorteio: embaralha e escolhe primeiro entre as frotas e operadores menos usados hoje; não repete operador na mesma contingência */
const ctAleat=n=>{try{const u=new Uint32Array(1);crypto.getRandomValues(u);return u[0]/4294967296*n|0;}catch(e){return Math.random()*n|0;}};
function ctSortear(P){P.L.forEach(x=>{if(x.motivo!=="incluída à mão")x.esc=false;});const ops=new Set(P.L.filter(x=>x.esc&&x.oper).map(x=>ctNorm(x.oper)));
  for(const tp of ["Colhedora","Transbordo"]){const pool=P.L.filter(x=>x.tipo===tp&&x.st==="ok"&&!x.esc);
    for(let i=pool.length-1;i>0;i--){const j=ctAleat(i+1);[pool[i],pool[j]]=[pool[j],pool[i]];}
    const peso=x=>Math.max(x.usos,x.usosOp||0);pool.sort((a,b)=>peso(a)-peso(b));
    let n=P.L.filter(x=>x.tipo===tp&&x.esc).length;
    for(const x of pool){if(n>=P.q[tp])break;const o=x.oper?ctNorm(x.oper):"";if(o&&ops.has(o))continue;x.esc=true;n++;if(o)ops.add(o);}}}
$("#ctGerar").addEventListener("click",async()=>{const F=CT.frente;if(!F)return setMsg("#ctMsg",ERROS.CONT_SEM_FRENTE,true);
  const iv=ctIntervalo();if(!iv)return setMsg("#ctMsg",ERROS.CONT_SEM_HORARIO,true);if(iv.fim-iv.ini>12*36e5)return setMsg("#ctMsg","O intervalo passa de 12 horas. Confira o de/até.",true);
  const b=$("#ctGerar");b.disabled=true;setMsg("#ctMsg","Buscando o monit e a disponibilidade…");$("#ctRes").hidden=true;
  try{await ctMonit();CT.disp=await rpc("molh_cont_disp",{p_token:token,p_ambiente:OC_AMBIENTE,p_ini:new Date(iv.ini).toISOString(),p_fim:new Date(iv.fim).toISOString()});
    await ctCarregarLista(true);const {L,cobre,I}=ctCandidatos(F,iv.ini,iv.fim);
    let av="";if(!I.n)av="Sem monit: as frotas vêm da planilha de disponibilidade, sem operador.";
    else if(!cobre)av=`O monit carregado vai de ${ctDM(I.t0)} ${ctHM(I.t0)} a ${ctDM(I.t1)} ${ctHM(I.t1)} e não cobre esse horário: importe um monit mais novo na aba Monit RPM para trazer os operadores.`;
    else if(I.t1<iv.fim)av=`O monit carregado vai só até ${ctHM(I.t1)}: o fim do intervalo ficou sem leitura.`;
    const q={Colhedora:Math.max(0,+$("#ctQC").value||0),Transbordo:Math.max(0,+$("#ctQT").value||0)};
    CT.prev={F,ini:iv.ini,fim:iv.fim,L,q,cobre};ctSortear(CT.prev);ctPrevRender();ctFontes(av);setMsg("#ctMsg","");$("#ctPrev").hidden=false;$("#ctPrev").scrollIntoView({behavior:"smooth",block:"start"});}
  catch(err){setMsg("#ctMsg",msgErr(err),true);}finally{b.disabled=false;}});
function ctPrevRender(){const P=CT.prev;if(!P)return;const lin=x=>{const fora=x.st!=="ok",u=x.st==="manut"?"":`frota ${x.usos}× hoje${x.oper?` · operador ${x.usosOp||0}×`:""}`;
    const info=x.st==="manut"||x.st==="semmon"?x.motivo:[x.oper||(P.cobre?"sem operador no monit":"operador: sem monit"),fora?x.motivo:""].filter(Boolean).join(" · ");
    return `<label class="ct-m ${x.esc?"esc":""} ${fora?"fora":""} ${x.st==="manut"?"manut":""}"><input type="checkbox" data-k="${esc(x.tipo+"|"+x.frota)}"${x.esc?" checked":""}${x.st==="manut"?" disabled":""}><b>${esc(x.frota)}</b><span class="op">${esc(info)}</span><small>${u}${P.cobre&&x.st!=="manut"&&x.st!=="semmon"?` · ${x.min} min ligada`:""}</small></label>`;};
  $("#ctGrupos").innerHTML=["Colhedora","Transbordo"].map(tp=>{const T=P.L.filter(x=>x.tipo===tp).sort((a,b)=>(b.esc-a.esc)||((a.st==="ok"?0:a.st==="manut"?2:1)-(b.st==="ok"?0:b.st==="manut"?2:1))||ctOrdenar(a,b));
    const n=T.filter(x=>x.esc).length,disp=T.filter(x=>x.st==="ok").length;
    return `<div class="ct-grupo"><h3>${tp==="Colhedora"?"Colhedoras":"Transbordos"} <small>${n} marcada${n===1?"":"s"} de ${P.q[tp]} · ${disp} disponíve${disp===1?"l":"is"}${T.some(x=>x.st==="manut")?` · ${T.filter(x=>x.st==="manut").length} em manutenção`:""}</small></h3>${T.length?T.map(lin).join(""):'<p class="hint">Nenhuma frota dessa frente no monit nem na planilha.</p>'}</div>`;}).join("");
  const nc=P.L.filter(x=>x.esc).length;$("#ctPrevTit").textContent=`Frente ${P.F} · carga de ${ctDM(P.ini)} ${ctHM(P.ini)} às ${ctHM(P.fim)}`;
  $("#ctPrevNota").textContent=`Sorteio entre as frotas e operadores menos usados hoje, sem repetir operador. ${nc} frota${nc===1?"":"s"} marcada${nc===1?"":"s"}; marque, desmarque ou sorteie de novo.`;}
$("#ctGrupos").addEventListener("change",e=>{const i=e.target.closest("input[data-k]");if(!i||!CT.prev)return;const x=CT.prev.L.find(y=>y.tipo+"|"+y.frota===i.dataset.k);if(x){x.esc=i.checked;ctPrevRender();}});
$("#ctAddBtn").addEventListener("click",()=>{const P=CT.prev,fr=$("#ctAddFrota").value.trim(),tp=$("#ctAddTipo").value;if(!P||!/^\d{3,8}$/.test(fr))return setMsg("#ctPrevMsg","Digite o número da frota.",true);
  let x=P.L.find(y=>y.frota===fr);if(x){if(x.st==="manut")return setMsg("#ctPrevMsg",`A ${fr} está em manutenção nesse horário (${x.motivo}).`,true);x.esc=true;}
  else{const ops=new Map();for(const r of MN.rows){if(String(r.eq)!==fr||r.t<P.ini-6e5||r.t>P.fim+6e5)continue;const o=r.oper&&r.oper!=="Sem Operador"?r.oper:null;if(o)ops.set(o,(ops.get(o)||0)+1);}
    const top=[...ops.entries()].sort((a,b)=>b[1]-a[1])[0];P.L.push({tipo:tp,frota:fr,oper:top?top[0]:"",min:0,usos:0,ult:0,st:"ok",motivo:"incluída à mão",esc:true});}
  $("#ctAddFrota").value="";setMsg("#ctPrevMsg","");ctPrevRender();});
$("#ctCancelar").addEventListener("click",()=>{CT.prev=null;$("#ctPrev").hidden=true;});
$("#ctSortear").addEventListener("click",()=>{if(!CT.prev)return;ctSortear(CT.prev);ctPrevRender();setMsg("#ctPrevMsg","Novo sorteio feito.");});
$("#ctSalvar").addEventListener("click",async()=>{const P=CT.prev;if(!P)return;const esc_=P.L.filter(x=>x.esc);if(!esc_.length)return setMsg("#ctPrevMsg",ERROS.CONT_SEM_MAQUINAS,true);
  const ord=x=>(x.tipo==="Colhedora"?0:1);const maq=esc_.sort((a,b)=>ord(a)-ord(b)).map(x=>({tipo:x.tipo,frota:x.frota,operador:x.oper||"",minutos:x.min,usos_antes:x.usos}));
  const I=ctMonitInfo(),d={frente:P.F,carga_ini:new Date(P.ini).toISOString(),carga_fim:new Date(P.fim).toISOString(),caminhao:$("#ctCam").value.trim(),motorista:$("#ctMot").value.trim(),
    ordem_corte:$("#ctOC").value.trim(),fazenda:$("#ctFaz").value.trim(),motivo:$("#ctMotivo").value,maquinas:maq,
    descartadas:P.L.filter(x=>!x.esc&&x.st!=="ok").map(x=>({tipo:x.tipo,frota:x.frota,motivo:x.motivo})),
    monit:I.n?{arqs:MN.arqs,t0:new Date(I.t0).toISOString(),t1:new Date(I.t1).toISOString(),importado_por:MN.salvoInfo&&MN.salvoInfo.nome,importado_em:MN.salvoInfo&&MN.salvoInfo.em}:null};
  const b=$("#ctSalvar");b.disabled=true;setMsg("#ctPrevMsg","Salvando…");
  try{const r=await rpc("molh_cont_salvar",{p_token:token,p_ambiente:OC_AMBIENTE,p_dados:d});
    CT.prev=null;$("#ctPrev").hidden=true;$("#ctCam").value="";$("#ctMot").value="";setMsg("#ctPrevMsg","");
    await ctCarregarLista(true);ctPadRender();ctPreencher();await ctMostrar(r);setMsg("#ctMsg",`Contingência nº ${r.numero} da Frente ${r.frente} salva (${r.numero_dia}ª do dia).`);}
  catch(err){setMsg("#ctPrevMsg",msgErr(err),true);}finally{b.disabled=false;}});
/* imagem no modelo da planilha (CONTINGÊNCIA DE CARGAS) */
function ctDesenhar(cv,x,k){const col=(x.maquinas||[]).filter(m=>m.tipo==="Colhedora"),tra=(x.maquinas||[]).filter(m=>m.tipo!=="Colhedora");
  const info=[["Nº contingência",`${x.numero}  (Frente ${x.frente} · ${x.numero_dia}ª do dia)`],["Data",ctDataBR(x.dia)],["Horário da carga",`${ctDM(x.carga_ini)} ${ctHM(x.carga_ini)} às ${ctHM(x.carga_fim)}`],
    ["Nº ordem de corte",x.ordem_corte||"—"],["Frente",String(x.frente)],["Fazenda",x.fazenda||"—"],["Caminhão",x.caminhao||"—"],["Cód. do motorista",x.motorista||"—"],["Motivo",x.motivo||"—"]];
  const W=640,rh=30,top=10,cab=74,x0=12,x1=W-12,xl=x0+190,xf=xl+86,secs=(col.length?col.length+1:0)+(tra.length?tra.length+1:0),H=top+cab+rh*(info.length+secs)+40;k=k||2;
  cv.width=W*k;cv.height=H*k;const c=cv.getContext("2d");c.setTransform(k,0,0,k,0,0);c.fillStyle="#fff";c.fillRect(0,0,W,H);c.textBaseline="middle";
  const F=(w,sz)=>`${w} ${sz}px 'IBM Plex Sans',Arial,sans-serif`,fit=(t,max,w,sz)=>{let f=sz;c.font=F(w,f);while(c.measureText(t).width>max&&f>9){f--;c.font=F(w,f);}};
  const L=typeof PAR_IMGS!=="undefined"&&PAR_IMGS["logo-crv"];if(L&&L.complete&&L.naturalWidth){const lw=104;c.drawImage(L,x0+2,top+(cab-lw*L.naturalHeight/L.naturalWidth)/2,lw,lw*L.naturalHeight/L.naturalWidth);}
  c.fillStyle="#1f3864";c.textAlign="center";c.font=F(700,21);c.fillText("CONTINGÊNCIA DE CARGAS",W/2+20,top+24);c.font=F(500,13);c.fillStyle="#44546a";c.fillText("C.O.A · Centro de Operações Agrícolas",W/2+20,top+48);
  c.fillStyle="#1f3864";c.fillRect(x1-92,top+6,92,cab-14);c.fillStyle="#fff";c.font=F(500,12);c.fillText("Nº",x1-46,top+18);c.font=F(700,28);c.fillText(String(x.numero),x1-46,top+42);c.font=F(500,11);c.fillText("Frente "+x.frente,x1-46,top+60);
  let y=top+cab;const linha=(a,b,bg,bold)=>{c.fillStyle=bg;c.fillRect(x0,y,x1-x0,rh);c.fillStyle="#111";c.textAlign="left";c.font=F(bold?700:500,14);c.fillText(a,x0+8,y+rh/2+1);
    fit(b,x1-xl-14,600,15);c.fillText(b,xl+8,y+rh/2+1);y+=rh;};
  const y0=y;info.forEach(([a,b])=>linha(a,b,"#f2f2f2"));
  const sec=(tit,L2,bg,nome)=>{if(!L2.length)return;c.fillStyle=bg;c.fillRect(x0,y,x1-x0,rh);c.fillStyle="#1f3864";c.textAlign="left";c.font=F(700,14);c.fillText(tit,x0+8,y+rh/2+1);
    c.font=F(600,12);c.fillText("FROTA",xl+8,y+rh/2+1);c.fillText("OPERADOR",xf+8,y+rh/2+1);y+=rh;
    L2.forEach((m,i)=>{c.fillStyle="#fff";c.fillRect(x0,y,x1-x0,rh);c.fillStyle="#111";c.font=F(500,14);c.fillText(`${nome} ${String(i+1).padStart(2,"0")}`,x0+8,y+rh/2+1);
      c.font=F(700,15);c.fillText(String(m.frota),xl+8,y+rh/2+1);const op=(m.operador||"—").toUpperCase();fit(op,x1-xf-14,500,14);c.fillText(op,xf+8,y+rh/2+1);y+=rh;});};
  sec("COLHEDORAS",col,"#e2efda","Colhedora");sec("TRANSBORDOS",tra,"#dae3f3","Transbordo");
  c.strokeStyle="#1b1b1b";c.lineWidth=1.2;c.strokeRect(x0,y0,x1-x0,y-y0);c.beginPath();for(let yy=y0+rh;yy<y;yy+=rh){c.moveTo(x0,yy);c.lineTo(x1,yy);}c.moveTo(xl,y0);c.lineTo(xl,y);c.stroke();
  let ys=y0+rh*info.length;c.beginPath();if(col.length){c.moveTo(xf,ys+rh);c.lineTo(xf,ys+rh*(col.length+1));ys+=rh*(col.length+1);}if(tra.length){c.moveTo(xf,ys+rh);c.lineTo(xf,ys+rh*(tra.length+1));}c.stroke();
  c.lineWidth=2.4;c.beginPath();c.moveTo(x0,y0+rh*info.length);c.lineTo(x1,y0+rh*info.length);if(col.length&&tra.length){const yt=y0+rh*(info.length+col.length+1);c.moveTo(x0,yt);c.lineTo(x1,yt);}c.stroke();
  c.fillStyle="#6b7280";c.font=F(400,11);c.textAlign="left";const mo=x.monit&&x.monit.importado_em?` · operadores pelo monit (importado ${ctDM(x.monit.importado_em)} ${ctHM(x.monit.importado_em)})`:x.monit?" · operadores pelo monit":"";
  c.fillText(`Gerado na Central COA por ${x.criado_por_nome||"—"} em ${ctDM(x.criado_em)} ${ctHM(x.criado_em)}${mo}`,x0,y+20);}
function ctTexto(x){const col=(x.maquinas||[]).filter(m=>m.tipo==="Colhedora"),tra=(x.maquinas||[]).filter(m=>m.tipo!=="Colhedora"),l=[];
  l.push(`*CONTINGÊNCIA DE CARGAS Nº ${x.numero} – FRENTE ${x.frente}*`);l.push(`DATA: ${ctDataBR(x.dia)} · CARGA: ${ctDM(x.carga_ini)} ${ctHM(x.carga_ini)} ÀS ${ctHM(x.carga_fim)}`);
  l.push(`ORDEM DE CORTE: ${x.ordem_corte||"—"} · FAZENDA: ${x.fazenda||"—"}`);l.push(`CAMINHÃO: ${x.caminhao||"—"} · MOTORISTA: ${x.motorista||"—"}`);l.push(`MOTIVO: ${x.motivo||"—"}`);
  if(col.length){l.push("");l.push("*COLHEDORAS*");col.forEach(m=>l.push(`${m.frota} – ${m.operador||"SEM OPERADOR NO MONIT"}`));}
  if(tra.length){l.push("");l.push("*TRANSBORDOS*");tra.forEach(m=>l.push(`${m.frota} – ${m.operador||"SEM OPERADOR NO MONIT"}`));}
  l.push("");l.push(`${x.numero_dia}ª CONTINGÊNCIA DO DIA (TODAS AS FRENTES)`);return l.join("\n").toUpperCase();}
async function ctMostrar(x){if(document.fonts&&document.fonts.ready)await document.fonts.ready;CT.atual=x;const cv=$("#ctCanvas");ctDesenhar(cv,x,2.5);
  CT.blob=await new Promise(r=>cv.toBlob(r,"image/png"));$("#ctTexto").value=ctTexto(x);$("#ctResTit").textContent=`Contingência nº ${x.numero} · Frente ${x.frente} · ${ctDataBR(x.dia)}${x.excluido_em?" (excluída)":""}`;
  const f=new File([CT.blob],ctNomeArq(x),{type:"image/png"});$("#ctComp").hidden=!(navigator.canShare&&navigator.canShare({files:[f]}));$("#ctRes").hidden=false;$("#ctRes").scrollIntoView({behavior:"smooth",block:"start"});}
const ctNomeArq=x=>`Contingencia_F${x.frente}_${x.dia}_n${x.numero}.png`;
$("#ctBaixar").addEventListener("click",()=>{if(CT.blob)baixarArquivo(CT.blob,ctNomeArq(CT.atual));});
$("#ctCopImg").addEventListener("click",async()=>{try{await navigator.clipboard.write([new ClipboardItem({"image/png":CT.blob})]);setMsg("#ctMsg","Imagem copiada. Cole no WhatsApp (Ctrl+V).");}catch(e){setMsg("#ctMsg","Este navegador não deixou copiar. Use Baixar imagem.",true);}});
$("#ctCopTxt").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("#ctTexto").value);setMsg("#ctMsg","Texto copiado.");}catch(e){$("#ctTexto").select();setMsg("#ctMsg","Selecione o texto e copie (Ctrl+C).",true);}});
$("#ctComp").addEventListener("click",async()=>{try{await navigator.share({files:[new File([CT.blob],ctNomeArq(CT.atual),{type:"image/png"})],text:$("#ctTexto").value});}catch(e){}});
$("#ctFechar").addEventListener("click",()=>{$("#ctRes").hidden=true;});
/* histórico */
function ctFiltrados(){const de=$("#ctfDe").value,ate=$("#ctfAte").value,fr=$("#ctfFrente").value,exc=$("#ctfExc").checked;
  return CT.lista.filter(x=>(!de||x.dia>=de)&&(!ate||x.dia<=ate)&&(!fr||String(x.frente)===fr)&&(exc||!x.excluido_em));}
const ctMaqTxt=(x,tp)=>(x.maquinas||[]).filter(m=>(m.tipo==="Colhedora")===(tp==="Colhedora")).map(m=>`${m.frota}${m.operador?" – "+m.operador:""}`).join(", ");
function ctHist(){const L=ctFiltrados();$("#ctHistNota").textContent=`${L.length} no filtro`;
  $("#ctHist").innerHTML=L.length?`<table><thead><tr><th></th><th>Nº</th><th>Dia</th><th>Frente</th><th>Carga</th><th>Caminhão</th><th>Motorista</th><th>Ordem de corte</th><th>Fazenda</th><th>Motivo</th><th>Colhedoras</th><th>Transbordos</th><th>Gerado por</th></tr></thead><tbody>${L.map(x=>`<tr class="${x.excluido_em?"exc":""}"><td><button class="btn ghost small" type="button" data-ctver="${x.id}">Ver</button>${!x.excluido_em&&canReg()?` <button class="btn danger small" type="button" data-ctdel="${x.id}">Excluir</button>`:""}</td><td><b>${x.numero}</b> <small class="hint">(${x.numero_dia}ª)</small></td><td>${ctDataBR(x.dia)}</td><td>${x.frente}</td><td>${ctDM(x.carga_ini)} ${ctHM(x.carga_ini)}–${ctHM(x.carga_fim)}</td><td>${esc(x.caminhao)}</td><td>${esc(x.motorista)}</td><td>${esc(x.ordem_corte)}</td><td>${esc(x.fazenda)}</td><td>${esc(x.motivo)}</td><td class="maq">${esc(ctMaqTxt(x,"Colhedora"))}</td><td class="maq">${esc(ctMaqTxt(x,"Transbordo"))}</td><td>${esc(x.criado_por_nome)} ${ctHM(x.criado_em)}${x.excluido_em?`<br><small>excluída por ${esc(x.excluido_por||"—")}</small>`:""}</td></tr>`).join("")}</tbody></table>`:'<p class="hint" style="padding:12px">Nenhuma contingência nesse filtro.</p>';}
["#ctfAte","#ctfFrente","#ctfExc"].forEach(id=>$(id).addEventListener("change",ctHist));
$("#ctfDe").addEventListener("change",()=>ctCarregarLista());
$("#ctHist").addEventListener("click",async e=>{const v=e.target.closest("[data-ctver]"),dl=e.target.closest("[data-ctdel]");
  if(v){const x=CT.lista.find(r=>String(r.id)===v.dataset.ctver);if(x)await ctMostrar(x);}
  if(dl){if(dl.dataset.arm!=="1"){dl.dataset.arm="1";dl.textContent="Confirmar";setTimeout(()=>{dl.dataset.arm="";dl.textContent="Excluir";},4000);return;}
    try{await rpc("molh_cont_excluir",{p_token:token,p_ambiente:OC_AMBIENTE,p_id:+dl.dataset.ctdel});await ctCarregarLista();setMsg("#ctMsg","Contingência excluída: saiu do contador.");}catch(err){setMsg("#ctMsg",msgErr(err),true);}}});
$("#ctExportar").addEventListener("click",()=>{const L=ctFiltrados(),q=v=>`"${String(v??"").replace(/"/g,'""')}"`,cab=["Dia","Nº na frente","Nº do dia","Frente","Carga início","Carga fim","Caminhão","Motorista","Ordem de corte","Fazenda","Motivo","Colhedoras","Transbordos","Gerado por","Gerado em","Excluída"];
  const linhas=L.map(x=>[ctDataBR(x.dia),x.numero,x.numero_dia,x.frente,`${ctDataBR(ctDiaLocal(x.carga_ini))} ${ctHM(x.carga_ini)}`,`${ctDataBR(ctDiaLocal(x.carga_fim))} ${ctHM(x.carga_fim)}`,x.caminhao,x.motorista,x.ordem_corte,x.fazenda,x.motivo,ctMaqTxt(x,"Colhedora"),ctMaqTxt(x,"Transbordo"),x.criado_por_nome,`${ctDM(x.criado_em)} ${ctHM(x.criado_em)}`,x.excluido_em?"sim":""].map(q).join(";"));
  baixarArquivo(new Blob(["﻿"+[cab.join(";")].concat(linhas).join("\r\n")],{type:"text/csv;charset=utf-8"}),"Contingencias.csv");});
function allowed(){'''
R('function allowed(){',JS)
open(p,'w').write(s)
