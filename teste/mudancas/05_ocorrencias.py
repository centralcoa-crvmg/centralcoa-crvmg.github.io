"""Mudança (03/12/2026): aba "Ocorrências" — ocorrências vistas nos vídeos do cartão de memória, fora do sistema de fadiga.
Registro (frota, data e hora, frente, operador sugerido pelo monit, tipo — "Outro" deixa digitar —, descrição), etapas com prazos
(identificada → em análise → tratativa → RH → medida aplicada → encerrada, ou descartada), reincidência do operador,
resumo para o RH e vídeo no Google Drive pela ponte (Apps Script): quem tem o link assiste e baixa.
Banco: molh_ocorrencias / molh_ocorrencias_hist, funções molh_oc_*. A coluna "ambiente" separa teste de oficial.
Por enquanto só o perfil admin vê a aba."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)

# ---------- aba ----------
R('''      <button data-v="monit" id="tabMonit">Monit (RPM)</button>''','''      <button data-v="monit" id="tabMonit">Monit (RPM)</button>
      <button data-v="ocorrencias" id="tabOc" hidden>Ocorrências</button>''')

# ---------- tela e janelas ----------
R('''  <section id="v-usuarios" class="sec" hidden>''','''  <section id="v-ocorrencias" class="sec" hidden>
    <div class="sec-head"><h2>Ocorrências de vídeo</h2><span class="note">Ocorrências vistas nos vídeos do cartão de memória, fora do sistema de fadiga: do registro até a medida do RH.</span></div>
    <div class="kpis" id="ocKpis"></div>
    <div class="actions"><button class="btn" type="button" id="ocNova">Nova ocorrência</button><button class="btn ghost" type="button" id="ocAtualizar">Atualizar</button><span class="msg" id="ocMsg"></span></div>
    <div class="filters" id="ocFiltros">
      <label>Etapa<select id="ocfEtapa"></select></label>
      <label>Tipo<select id="ocfTipo"></select></label>
      <label>Frente<select id="ocfFrente"></select></label>
      <label>Buscar<input type="search" id="ocfBusca" placeholder="Nº, frota ou operador"></label>
    </div>
    <div id="ocLista"></div>
  </section>

  <div class="ov" id="ocFormOv" hidden><div class="ovbox" role="dialog" aria-modal="true" aria-labelledby="ocFormTit" style="width:min(760px,100%)">
    <h2 id="ocFormTit">Nova ocorrência</h2>
    <form class="ocform" id="ocForm" novalidate>
      <label>Frota<input id="ocFrota" maxlength="20" placeholder="Ex.: 62525" autocomplete="off"></label>
      <label>Data e hora do fato (no vídeo)<input id="ocQuando" type="datetime-local"></label>
      <label>Frente<select id="ocFrente"></select></label>
      <label>Tipo de infração<select id="ocTipo"></select></label>
      <label class="full" id="ocTipoOutroL" style="display:none">Qual infração?<input id="ocTipoOutro" maxlength="80" placeholder="Digite o tipo de infração"></label>
      <label class="full">Operador<input id="ocOperador" maxlength="120" list="ocOps" placeholder="Nome do operador ou motorista" autocomplete="off"><datalist id="ocOps"></datalist></label>
      <p class="hint full" id="ocOpHint"></p>
      <label>Data da leitura do cartão<input id="ocCartao" type="date"></label>
      <label>Vídeo do trecho<input id="ocVideo" type="file" accept="video/*"></label>
      <label class="full">O que aparece no vídeo<textarea id="ocDesc" maxlength="2000" placeholder="Descreva o que foi visto e em que minuto do vídeo"></textarea></label>
      <p class="hint full" id="ocVidHint"></p>
    </form>
    <div class="actions"><button class="btn" type="button" id="ocSalvar">Salvar</button><button class="btn ghost" type="button" id="ocCancelar">Cancelar</button><span class="msg" id="ocFormMsg"></span></div>
  </div></div>

  <div class="ov" id="ocOv" hidden><div class="ovbox" role="dialog" aria-modal="true" aria-labelledby="ocOvTit" style="width:min(880px,100%)">
    <h2 id="ocOvTit"></h2><div id="ocOvCorpo" class="ocbody"></div>
    <div class="actions"><button class="btn" type="button" id="ocOvFechar">Fechar</button></div>
  </div></div>

  <section id="v-usuarios" class="sec" hidden>''')

# ---------- estilos ----------
R('''.hint{margin:0;font-size:13px;color:var(--muted)} .hint.err{color:var(--late)}''','''.hint{margin:0;font-size:13px;color:var(--muted)} .hint.err{color:var(--late)}
.ocform{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.ocform .full{grid-column:1/-1}
@media (max-width:600px){.ocform{grid-template-columns:1fr}}
.ocatr{font-size:12px;font-weight:600;color:var(--late);white-space:nowrap}
.ocbody{display:flex;flex-direction:column;gap:14px}
.ocdl{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px 18px;margin:0}
.ocdl div{min-width:0}.ocdl dt{font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}.ocdl dd{margin:0;overflow-wrap:anywhere}
.ocdl .full{grid-column:1/-1}
.ocbloco{border-top:1px solid var(--line);padding-top:12px;display:flex;flex-direction:column;gap:10px}
.ocbloco h3{margin:0;font:600 13px var(--body);text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.ochist{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px;font-size:14px}
.ochist li{display:flex;gap:4px 10px;flex-wrap:wrap;align-items:baseline}.ochist time{font-family:var(--mono);font-size:12.5px;color:var(--muted);min-width:122px}
.ocl td{vertical-align:top}.ocl td.wr{white-space:normal;min-width:130px;max-width:220px}a.btn{text-decoration:none;display:inline-block}.ocl tr.cl{cursor:pointer}.ocl tr.cl:hover td{background:var(--surface-2)}''')

# ---------- mensagens ----------
R('''const ERROS={''','''const ERROS={
  OC_SEM_FROTA:"Informe a frota.",
  OC_SEM_TIPO:"Escolha o tipo de infração.",
  OC_SEM_TIPO_OUTRO:"Digite qual é a infração.",
  OC_SEM_DATA:"Informe a data e a hora do fato.",
  OC_SEM_MOTIVO_DESCARTE:"Informe o motivo do descarte.",
  SO_TESTE:"Só dá para excluir ocorrências na base de teste. No sistema oficial, use a etapa Descartada.",
  AMBIENTE_INVALIDO:"Ambiente inválido.",
  ETAPA_INVALIDA:"Etapa inválida.",
  PONTE_SEM_URL:"A ponte do Google Drive ainda não foi configurada. Por enquanto, informe onde o vídeo está guardado.",
  PONTE_REDE:"Não foi possível falar com a ponte do Google Drive. Confira a internet e tente de novo.",
  PONTE_ERRO:"A ponte do Google Drive não conseguiu salvar o vídeo.",
  VIDEO_GRANDE:"Vídeo grande demais (máximo 30 MB). Envie só o trecho da ocorrência.",
  VIDEO_LEITURA:"Não foi possível ler o arquivo de vídeo.",''')

# ---------- permissão e troca de aba ----------
R('''if(canAdmin())v.push("usuarios");return v;}''','''if(canAdmin())v.push("usuarios");if(canAdmin())v.push("ocorrencias");return v;}''')
R('''["painel","registrar","historico","caminhoes","trelas","cadastros","usuarios","monit"].forEach''','''["painel","registrar","historico","caminhoes","trelas","cadastros","usuarios","monit","ocorrencias"].forEach''')
R('''  if(v==="usuarios")carregarUsuarios();}''','''  if(v==="usuarios")carregarUsuarios();if(v==="ocorrencias")ocCarregar();}''')
R('''$("#tabUsr").hidden=!canAdmin();''','''$("#tabUsr").hidden=!canAdmin();$("#tabOc").hidden=!canAdmin();''')

JS=r'''
/* ===== Ocorrências de vídeo (fora do sistema de fadiga) ===== */
const OC_AMBIENTE="oficial";
const OC_PONTE_URL="https://script.google.com/macros/s/AKfycbz-vdm6Kl_FcZEIJWD1iKyY7J1Q5a1DLnehfCC6VmHf_6nYaJNeZ6M0Z1gmibG9ujv1/exec"; // app da web "Central COA – Vídeos" (Apps Script) na conta crv.centralcoa@gmail.com
const OC_VIDEO_MAX=30*1024*1024;
const OC_ETAPAS=[["identificada","Identificada",2],["analise","Em análise",2],["tratativa","Tratativa definida",3],["rh","Enviada ao RH",5],["aplicada","Medida aplicada",3],["encerrada","Encerrada",null],["descartada","Descartada",null]];
const OC_ET=Object.fromEntries(OC_ETAPAS.map(([k,l,p])=>[k,{l,p}]));
const OC_PROX={identificada:"analise",analise:"tratativa",tratativa:"rh",rh:"aplicada",aplicada:"encerrada",encerrada:"encerrada",descartada:"identificada"};
const OC_TIPOS=["Uso de celular","Fumar","Tampar a câmera","Desativar o sistema","Sem cinto de segurança","Pé na coluna de direção ou na cabine","Sem camiseta ou uniforme","Alimentar-se operando","Outro"];
const OC_MEDIDAS=["Orientação / feedback","Advertência verbal","Advertência escrita","Suspensão","Demissão por justa causa"];
const OC={lista:[],frentes:[],atual:null,editando:null};
const ocAberta=o=>o.etapa!=="encerrada"&&o.etapa!=="descartada";
const ocD=s=>{if(!s)return "—";const [y,m,d]=String(s).slice(0,10).split("-");return d+"/"+m+"/"+y;};
const ocDH=s=>{if(!s)return "—";const d=new Date(s);return pad(d.getDate())+"/"+pad(d.getMonth()+1)+"/"+d.getFullYear()+" "+fmtHM(d);};
const ocHoje=()=>{const d=new Date();return d.getFullYear()+"-"+pad(d.getMonth()+1)+"-"+pad(d.getDate());};
const ocDias=d=>d<1?"menos de 1 dia":Math.floor(d)+(Math.floor(d)===1?" dia":" dias");
const ocUrlOk=u=>/^https:\/\//i.test(String(u||""));
const ocUrlBaixar=id=>"https://drive.google.com/uc?export=download&id="+encodeURIComponent(id);
const ocOpts=(L,sel,vazio)=>(vazio!=null?`<option value="">${esc(vazio)}</option>`:"")+L.map(v=>{const [val,lab]=Array.isArray(v)?v:[v,v];return `<option value="${esc(val)}"${val===sel?" selected":""}>${esc(lab)}</option>`;}).join("");
function ocAtraso(o){if(!ocAberta(o))return null;const dias=(Date.now()-new Date(o.etapa_desde).getTime())/864e5;
  if(o.etapa==="tratativa"&&o.prazo){const lim=new Date(o.prazo+"T23:59:59").getTime();return {dias,prazo:true,atraso:Date.now()>lim?Math.ceil((Date.now()-lim)/864e5):0};}
  const p=OC_ET[o.etapa].p;return {dias,atraso:p!=null&&dias>p?Math.ceil(dias-p):0};}
function ocPill(o){const a=ocAtraso(o);const cls=o.etapa==="encerrada"?"ok":o.etapa==="descartada"?"none":a&&a.atraso?"late":o.etapa==="rh"?"warn":"trajeto";
  return `<span class="pill ${cls}">${esc(OC_ET[o.etapa].l)}</span>`+(a&&a.atraso?` <span class="ocatr">atrasada ${a.atraso} dia${a.atraso>1?"s":""}</span>`:"");}
/* ocorrências anteriores do mesmo operador nos 12 meses antes desta (sem as descartadas) */
function ocReinc(op,quando,semId){op=String(op||"").trim().toLowerCase();if(!op)return [];const t=new Date(quando).getTime();
  return OC.lista.filter(x=>x.id!==semId&&x.etapa!=="descartada"&&String(x.operador||"").trim().toLowerCase()===op&&new Date(x.ocorrido_em).getTime()<=t&&t-new Date(x.ocorrido_em).getTime()<=365*864e5)
    .sort((a,b)=>new Date(b.ocorrido_em)-new Date(a.ocorrido_em));}
/* operador e frente pelo monit carregado na aba Monit (leitura mais próxima, até 15 min) */
function ocMonit(frota,ts){let rows=null;try{rows=MN&&MN.rows;}catch(e){}if(!rows||!rows.length)return {sem:true};
  let best=null,bd=Infinity;const f=String(frota).trim();for(const r of rows){if(String(r.eq)!==f)continue;const d=Math.abs(r.t-ts);if(d<bd){bd=d;best=r;}}
  return best&&bd<=15*60000?best:null;}
function ocFrenteDe(g){const n=(String(g||"").match(/\d+/)||[])[0];if(!n)return "";return OC.frentes.find(f=>(String(f).match(/\d+/)||[])[0]===n)||"";}

async function ocCarregar(){if(!canAdmin())return;setMsg("#ocMsg","Carregando…");
  try{const r=await rpc("molh_oc_lista",{p_token:token,p_ambiente:OC_AMBIENTE});OC.lista=(r&&r.ocorrencias)||[];OC.frentes=(r&&r.frentes)||[];setMsg("#ocMsg","");
    ocFiltrosOpcoes();ocRender();if(OC.atual&&!$("#ocOv").hidden)ocAbrir(OC.atual);}
  catch(e){setMsg("#ocMsg",msgErr(e),true);}}
function ocFiltrosOpcoes(){const se=(id,html)=>{const el=$(id),v=el.value;el.innerHTML=html;if([...el.options].some(o=>o.value===v))el.value=v;};
  if(!$("#ocfEtapa").options.length)$("#ocfEtapa").innerHTML=ocOpts([["abertas","Em aberto"],["atrasadas","Atrasadas"],["","Todas"],...OC_ETAPAS.map(([k,l])=>[k,l])],"abertas");
  const outros=[...new Set(OC.lista.map(o=>o.tipo).filter(t=>t&&!OC_TIPOS.includes(t)))].sort((a,b)=>a.localeCompare(b,"pt"));
  se("#ocfTipo",ocOpts([...OC_TIPOS.filter(t=>t!=="Outro"),...outros],"","Todos"));se("#ocfFrente",ocOpts(OC.frentes,"","Todas"));}
function ocRender(){const L=OC.lista,ab=L.filter(ocAberta),agora=new Date();
  const atr=ab.filter(o=>(ocAtraso(o)||{}).atraso).length,rh=L.filter(o=>o.etapa==="rh").length,
    enc=L.filter(o=>{const d=new Date(o.etapa_desde);return o.etapa==="encerrada"&&d.getMonth()===agora.getMonth()&&d.getFullYear()===agora.getFullYear();}).length,
    semv=ab.filter(o=>!o.video_url).length;
  $("#ocKpis").innerHTML=[["Em aberto",ab.length,""],["Atrasadas",atr,atr?"late":""],["Aguardando o RH",rh,rh?"warn":""],["Encerradas no mês",enc,""],["Abertas sem vídeo",semv,semv?"warn":""]]
    .map(([l,v,c])=>`<div class="kpi ${c}"><div class="lbl">${l}</div><div class="val">${v}</div></div>`).join("");
  if(!L.length){$("#ocLista").innerHTML=`<div class="empty">Nenhuma ocorrência registrada ainda. Clique em <b>Nova ocorrência</b> para registrar a primeira.</div>`;return;}
  const fe=$("#ocfEtapa").value,ft=$("#ocfTipo").value,ff=$("#ocfFrente").value,b=$("#ocfBusca").value.trim().toLowerCase();
  const F=L.filter(o=>(fe==="abertas"?ocAberta(o):fe==="atrasadas"?(ocAtraso(o)||{}).atraso:!fe||o.etapa===fe)&&(!ft||o.tipo===ft)&&(!ff||o.frente===ff)
    &&(!b||[o.numero,o.frota,o.operador].some(v=>String(v||"").toLowerCase().includes(b))));
  if(!F.length){$("#ocLista").innerHTML=`<div class="empty">Nenhuma ocorrência com esses filtros.</div>`;return;}
  $("#ocLista").innerHTML=`<div class="tablebox"><table class="ocl"><thead><tr><th>Nº</th><th>Data e hora</th><th>Frota</th><th>Frente</th><th>Operador</th><th>Infração</th><th>Etapa</th><th>Vídeo</th></tr></thead><tbody>${F.map(o=>{
      const n=ocReinc(o.operador,o.ocorrido_em,o.id).length;
      return `<tr class="cl" data-oc="${o.id}"><td class="mono">${esc(o.numero)}</td><td>${ocDH(o.ocorrido_em)}</td><td><b>${esc(o.frota)}</b></td><td>${esc(o.frente||"—")}</td>
        <td class="wr">${esc(o.operador||"—")}${n?` <span class="tag" title="Ocorrências anteriores do operador nos 12 meses antes">+${n}</span>`:""}</td><td class="wr">${esc(o.tipo)}</td><td>${ocPill(o)}</td>
        <td>${o.video_url&&ocUrlOk(o.video_url)?`<a href="${esc(o.video_url)}" target="_blank" rel="noopener">Ver</a>${o.video_id?` · <a href="${esc(ocUrlBaixar(o.video_id))}" target="_blank" rel="noopener">Baixar</a>`:""}`:'<span class="ocatr">sem vídeo</span>'}</td></tr>`;}).join("")}</tbody></table></div>`;}

/* ---------- formulário ---------- */
function ocForm(o){OC.editando=o?o.id:null;$("#ocFormTit").textContent=o?"Editar "+o.numero:"Nova ocorrência";
  const fr=OC.frentes.slice();if(o&&o.frente&&!fr.includes(o.frente))fr.push(o.frente);
  $("#ocFrente").innerHTML=ocOpts(fr,o?o.frente:"","—");const tipoSel=o&&o.tipo&&!OC_TIPOS.includes(o.tipo)?"Outro":(o?o.tipo:"");$("#ocTipo").innerHTML=ocOpts(OC_TIPOS,tipoSel,"Escolha…");
  $("#ocTipoOutro").value=tipoSel==="Outro"&&o&&o.tipo!=="Outro"?o.tipo:"";ocTipoOutroVis();
  $("#ocOps").innerHTML=[...new Set(OC.lista.map(x=>x.operador).filter(Boolean))].sort().map(v=>`<option value="${esc(v)}">`).join("");
  $("#ocFrota").value=o?o.frota:"";$("#ocQuando").value=o?toLocalInput(new Date(o.ocorrido_em)):"";
  $("#ocOperador").value=o?o.operador:"";$("#ocCartao").value=o?(o.cartao_lido_em||""):ocHoje();$("#ocDesc").value=o?o.descricao:"";
  $("#ocVideo").value="";$("#ocVideo").disabled=!OC_PONTE_URL;
  $("#ocVidHint").textContent=OC_PONTE_URL?(o&&o.video_url?"Já tem vídeo no Google Drive. Escolha outro arquivo só se quiser trocar. ":"")+"O vídeo vai para o Google Drive do COA: quem tem o link pode assistir e baixar. Máximo 30 MB: envie só o trecho da ocorrência."
    :"A ponte do Google Drive ainda não está configurada: o vídeo não pode ser enviado por enquanto.";
  ocOpHint();setMsg("#ocFormMsg","");$("#ocFormOv").hidden=false;setTimeout(()=>$("#ocFrota").focus(),30);}
function ocOpHint(){const f=$("#ocFrota").value.trim(),q=$("#ocQuando").value,op=$("#ocOperador").value.trim();const partes=[];
  if(f&&q){const r=ocMonit(f,new Date(q).getTime());
    if(r&&r.sem)partes.push("Para sugerir o operador, importe o monit desse dia na aba Monit (RPM).");
    else if(!r)partes.push(`O monit carregado não tem a frota ${esc(f)} até 15 minutos desse horário.`);
    else{const fr=ocFrenteDe(r.g);partes.push(`Monit: às ${fmtHM(new Date(r.t))} a ${esc(f)} estava com <b>${esc(r.oper||"Sem Operador")}</b>${fr?" ("+esc(fr)+")":""}. <button class="btn small ghost" type="button" id="ocUsarMonit" data-op="${esc(r.oper||"")}" data-fr="${esc(fr)}">Usar</button>`);}}
  if(op&&q){const n=ocReinc(op,new Date(q).toISOString(),OC.editando).length;if(n)partes.push(`<span class="ocatr">Reincidência: ${n} ocorrência${n>1?"s":""} deste operador nos 12 meses anteriores.</span>`);}
  $("#ocOpHint").innerHTML=partes.join(" ");}
["#ocFrota","#ocOperador"].forEach(id=>$(id).addEventListener("input",ocOpHint));
$("#ocQuando").addEventListener("change",ocOpHint);
function ocTipoOutroVis(){$("#ocTipoOutroL").style.display=$("#ocTipo").value==="Outro"?"":"none";}
$("#ocTipo").addEventListener("change",()=>{ocTipoOutroVis();if($("#ocTipo").value==="Outro")$("#ocTipoOutro").focus();});
$("#ocOpHint").addEventListener("click",e=>{const b=e.target.closest("#ocUsarMonit");if(!b)return;if(b.dataset.op)$("#ocOperador").value=b.dataset.op;if(b.dataset.fr)$("#ocFrente").value=b.dataset.fr;ocOpHint();});
$("#ocNova").addEventListener("click",()=>ocForm(null));
$("#ocAtualizar").addEventListener("click",ocCarregar);
$("#ocCancelar").addEventListener("click",()=>{$("#ocFormOv").hidden=true;});
["#ocfEtapa","#ocfTipo","#ocfFrente"].forEach(id=>$(id).addEventListener("change",ocRender));$("#ocfBusca").addEventListener("input",ocRender);
$("#ocLista").addEventListener("click",e=>{if(e.target.closest("a"))return;const tr=e.target.closest("tr[data-oc]");if(tr)ocAbrir(+tr.dataset.oc);});

/* ---------- ponte do Google Drive (Apps Script) ---------- */
const ocSlug=s=>String(s||"").normalize("NFD").replace(/[̀-ͯ]/g,"").toLowerCase().replace(/[^a-z0-9]+/g,"-").replace(/^-+|-+$/g,"").slice(0,30);
function ocNomeVideo(o,arq){const d=new Date(o.ocorrido_em),ext=((arq.name.match(/\.[a-z0-9]{2,5}$/i)||[".mp4"])[0]).toLowerCase();
  return `${String(o.frota).replace(/[^\w-]/g,"")}_${d.getFullYear()}${pad(d.getMonth()+1)}${pad(d.getDate())}_${pad(d.getHours())}${pad(d.getMinutes())}_${ocSlug(o.tipo)}_${o.numero}${ext}`;}
async function ocPonte(corpo){if(!OC_PONTE_URL)throw new Error("PONTE_SEM_URL");let r;
  try{r=await fetch(OC_PONTE_URL,{method:"POST",headers:{"Content-Type":"text/plain;charset=utf-8"},body:JSON.stringify(Object.assign({token,ambiente:OC_AMBIENTE},corpo))});}catch(e){throw new Error("PONTE_REDE");}
  let j=null;try{j=await r.json();}catch(e){}
  if(!j||!j.ok)throw new Error((j&&j.erro)||"PONTE_ERRO");return j;}
async function ocEnviarVideo(o,arq){if(arq.size>OC_VIDEO_MAX)throw new Error("VIDEO_GRANDE");
  const b64=await new Promise((ok,no)=>{const fr=new FileReader();fr.onload=()=>ok(String(fr.result).split(",")[1]||"");fr.onerror=()=>no(new Error("VIDEO_LEITURA"));fr.readAsDataURL(arq);});
  const v=await ocPonte({acao:"enviar",numero:o.numero,quando:o.ocorrido_em,nome:ocNomeVideo(o,arq),mime:arq.type||"video/mp4",dados:b64});
  await rpc("molh_oc_video",{p_token:token,p_ambiente:OC_AMBIENTE,p_id:o.id,p_video_id:v.id,p_video_url:v.url,p_video_nome:v.nome});
  if(o.video_id&&o.video_id!==v.id){try{await ocPonte({acao:"apagar",id:o.video_id});}catch(e){}}
  return v;}
const ocMB=n=>(n/1048576).toLocaleString("pt-BR",{maximumFractionDigits:1})+" MB";

$("#ocSalvar").addEventListener("click",async()=>{const q=$("#ocQuando").value,arq=$("#ocVideo").files[0];
  const outro=$("#ocTipo").value==="Outro";
  const dados={frota:$("#ocFrota").value.trim(),ocorrido_em:q?new Date(q).toISOString():"",frente:$("#ocFrente").value,operador:$("#ocOperador").value.trim(),
    tipo:outro?$("#ocTipoOutro").value.trim():$("#ocTipo").value,descricao:$("#ocDesc").value.trim(),origem:"Cartão de memória",cartao_lido_em:$("#ocCartao").value};
  if(outro&&!dados.tipo)return setMsg("#ocFormMsg",ERROS.OC_SEM_TIPO_OUTRO,true);
  if(!dados.frota)return setMsg("#ocFormMsg",ERROS.OC_SEM_FROTA,true);if(!dados.ocorrido_em)return setMsg("#ocFormMsg",ERROS.OC_SEM_DATA,true);if(!dados.tipo)return setMsg("#ocFormMsg",ERROS.OC_SEM_TIPO,true);
  if(arq&&arq.size>OC_VIDEO_MAX)return setMsg("#ocFormMsg",ERROS.VIDEO_GRANDE,true);
  const btn=$("#ocSalvar");btn.disabled=true;setMsg("#ocFormMsg","Salvando…");const ant=OC.editando?OC.lista.find(x=>x.id===OC.editando):null;
  try{const r=await rpc("molh_oc_salvar",{p_token:token,p_ambiente:OC_AMBIENTE,p_id:OC.editando,p_dados:dados});let aviso="";
    if(arq){setMsg("#ocFormMsg","Enviando o vídeo ao Google Drive ("+ocMB(arq.size)+")…");
      try{await ocEnviarVideo(Object.assign({},dados,{id:r.id,numero:r.numero,video_id:ant&&ant.video_id}),arq);}
      catch(e){aviso="A ocorrência foi salva, mas o vídeo não foi enviado. "+msgErr(e)+" Tente de novo em Enviar vídeo.";}}
    $("#ocFormOv").hidden=true;OC.atual=r.id;await ocCarregar();ocAbrir(r.id);
    setMsg("#ocOvMsg",aviso||((ant?"Ocorrência "+r.numero+" atualizada.":"Ocorrência "+r.numero+" registrada.")),!!aviso);}
  catch(e){setMsg("#ocFormMsg",msgErr(e),true);}
  finally{btn.disabled=false;}});

/* ---------- detalhe ---------- */
function ocCamposEtapa(o,et){const L=[];
  if(et==="analise")L.push(`<label>Responsável pela análise<input data-oce="responsavel" maxlength="120" value="${esc(o.responsavel)}"></label>`);
  if(et==="tratativa")L.push(`<label>Medida<select data-oce="medida">${ocOpts(OC_MEDIDAS,o.medida||"","Escolha…")}</select></label>`,
    `<label>Responsável pela tratativa<input data-oce="responsavel" maxlength="120" value="${esc(o.responsavel)}"></label>`,`<label>Prazo<input type="date" data-oce="prazo" value="${esc(o.prazo||"")}"></label>`);
  if(et==="rh")L.push(`<label>Enviada ao RH em<input type="date" data-oce="rh_enviado_em" value="${esc(o.rh_enviado_em||ocHoje())}"></label>`,`<label>Nº ou protocolo no RH<input data-oce="rh_protocolo" maxlength="60" value="${esc(o.rh_protocolo)}"></label>`);
  if(et==="aplicada")L.push(`<label class="full">Retorno do RH<input data-oce="rh_retorno" maxlength="300" value="${esc(o.rh_retorno)}" placeholder="Medida aplicada e observações do RH"></label>`,`<label>Ciência do colaborador em<input type="date" data-oce="ciencia_em" value="${esc(o.ciencia_em||"")}"></label>`);
  if(et==="descartada")L.push(`<label class="full">Motivo do descarte<input data-oce="motivo_descarte" maxlength="300" value="${esc(o.motivo_descarte)}" placeholder="Ex.: o vídeo não confirma a infração"></label>`);
  return L.join("");}
function ocResumo(o){const L=["*OCORRÊNCIA "+o.numero+"*","Frota: "+o.frota+(o.frente?" · "+o.frente:""),"Data e hora: "+ocDH(o.ocorrido_em),
    "Operador: "+(o.operador||"não identificado"),"Infração: "+o.tipo];
  if(o.descricao)L.push("O que aparece no vídeo: "+o.descricao);
  L.push("Identificada em: vídeo do cartão de memória"+(o.cartao_lido_em?" (lido em "+ocD(o.cartao_lido_em)+")":""));
  const R=ocReinc(o.operador,o.ocorrido_em,o.id);L.push("Reincidência nos 12 meses anteriores: "+(R.length?R.length+" ("+R.map(x=>x.numero+" "+x.tipo+(x.medida?", "+x.medida:"")).join("; ")+")":"nenhuma"));
  if(o.medida)L.push("Medida proposta: "+o.medida);
  if(o.video_url)L.push("Vídeo: "+o.video_url);
  L.push("Registrada por: "+(o.criado_por||"—"));return L.join("\n");}
function ocAbrir(id){const o=OC.lista.find(x=>x.id===id);if(!o)return;OC.atual=id;const a=ocAtraso(o);
  $("#ocOvTit").innerHTML=`${esc(o.numero)} <small>Frota ${esc(o.frota)} · ${esc(o.tipo)}</small>`;
  const etapaTxt=a?"Nesta etapa há "+ocDias(a.dias)+(a.prazo?" · prazo "+ocD(o.prazo):OC_ET[o.etapa].p!=null?" · prazo da etapa: "+OC_ET[o.etapa].p+" dias":""):"Desde "+ocDH(o.etapa_desde);
  const dados=[["Data e hora do fato",ocDH(o.ocorrido_em)],["Frente",o.frente||"—"],["Operador",o.operador||"—"],
    ["Origem",o.origem+(o.cartao_lido_em?" (lido em "+ocD(o.cartao_lido_em)+")":"")],
    ["Registrada por",(o.criado_por||"—")+" em "+ocDH(o.criado_em)]];
  if(o.responsavel)dados.push(["Responsável",o.responsavel]);if(o.medida)dados.push(["Medida",o.medida]);if(o.prazo)dados.push(["Prazo da tratativa",ocD(o.prazo)]);
  if(o.rh_enviado_em)dados.push(["Enviada ao RH",ocD(o.rh_enviado_em)+(o.rh_protocolo?" · nº "+o.rh_protocolo:"")]);if(o.rh_retorno)dados.push(["Retorno do RH",o.rh_retorno]);
  if(o.ciencia_em)dados.push(["Ciência do colaborador",ocD(o.ciencia_em)]);if(o.motivo_descarte)dados.push(["Motivo do descarte",o.motivo_descarte]);
  const R=ocReinc(o.operador,o.ocorrido_em,o.id),temUrl=o.video_url&&ocUrlOk(o.video_url);
  $("#ocOvCorpo").innerHTML=`
    <div class="actions">${ocPill(o)}<span class="hint">${etapaTxt}</span></div>
    <dl class="ocdl">${dados.map(([k,v])=>`<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join("")}${o.descricao?`<div class="full"><dt>O que aparece no vídeo</dt><dd>${esc(o.descricao)}</dd></div>`:""}</dl>
    <div class="actions"><button class="btn ghost" type="button" id="ocEditar">Editar dados</button><button class="btn ghost" type="button" id="ocFicha">Ficha da ocorrência (PDF)</button><button class="btn ghost" type="button" id="ocResumoBtn">Resumo para o RH</button>${OC_AMBIENTE==="teste"?`<button class="btn danger" type="button" id="ocExcluir">Excluir (teste)</button>`:""}<span class="msg" id="ocOvMsg"></span></div>
    <div id="ocResumoBox" hidden class="ocbloco"><h3>Resumo para o RH</h3><textarea id="ocResumoTxt" readonly rows="9">${esc(ocResumo(o))}</textarea><div class="actions"><button class="btn" type="button" id="ocResumoCopiar">Copiar texto</button><span class="msg" id="ocResumoMsg"></span></div></div>
    <div class="ocbloco"><h3>Vídeo</h3>
      ${temUrl?`<div class="actions"><a class="btn" href="${esc(o.video_url)}" target="_blank" rel="noopener">Ver vídeo</a>${o.video_id?`<a class="btn ghost" href="${esc(ocUrlBaixar(o.video_id))}" target="_blank" rel="noopener">Baixar vídeo</a>`:""}<span class="hint">${esc(o.video_nome||"")} · Google Drive</span></div>`:""}
      ${!temUrl?`<p class="hint err">Sem vídeo enviado.</p>`:""}
      ${OC_PONTE_URL?`<div class="actions"><input type="file" id="ocVidNovo" accept="video/*" style="max-width:340px"><button class="btn ghost" type="button" id="ocVidEnviar">${temUrl?"Trocar vídeo":"Enviar vídeo"}</button></div>`
        :`<p class="hint">A ponte do Google Drive ainda não está configurada.</p>`}
    </div>
    <div class="ocbloco"><h3>Reincidência do operador (12 meses anteriores)</h3>${!o.operador?`<p class="hint">Sem operador informado.</p>`:!R.length?`<p class="hint">Nenhuma outra ocorrência deste operador nos 12 meses anteriores.</p>`
      :`<div class="tablebox"><table class="ocl"><thead><tr><th>Nº</th><th>Data</th><th>Frota</th><th>Infração</th><th>Etapa</th><th>Medida</th></tr></thead><tbody>${R.map(x=>`<tr class="cl" data-ocab="${x.id}"><td class="mono">${esc(x.numero)}</td><td>${ocDH(x.ocorrido_em)}</td><td>${esc(x.frota)}</td><td>${esc(x.tipo)}</td><td>${esc(OC_ET[x.etapa].l)}</td><td>${esc(x.medida||"—")}</td></tr>`).join("")}</tbody></table></div>`}</div>
    <div class="ocbloco"><h3>Mudar etapa</h3><div class="ocform"><label>Nova etapa<select id="ocEtNova">${OC_ETAPAS.map(([k,l])=>`<option value="${k}"${k===OC_PROX[o.etapa]?" selected":""}>${esc(l)}${k===o.etapa?" (atual)":""}</option>`).join("")}</select></label>
      <div id="ocEtCampos" style="display:contents">${ocCamposEtapa(o,OC_PROX[o.etapa])}</div><label class="full">Observação<textarea id="ocEtObs" maxlength="1000" placeholder="Opcional"></textarea></label></div>
      <div class="actions"><button class="btn" type="button" id="ocEtSalvar">Salvar etapa</button><span class="msg" id="ocEtMsg"></span></div></div>
    <div class="ocbloco"><h3>Histórico</h3><ul class="ochist">${[...(o.hist||[])].reverse().map(h=>`<li><time>${ocDH(h.quando)}</time><b>${esc((OC_ET[h.etapa]||{}).l||h.etapa)}</b><span>${esc(h.obs||"")}</span><span class="hint">${esc(h.por||"")}</span></li>`).join("")}</ul></div>`;
  $("#ocOv").hidden=false;}
$("#ocOvCorpo").addEventListener("change",e=>{if(e.target.id!=="ocEtNova")return;const o=OC.lista.find(x=>x.id===OC.atual);if(o)$("#ocEtCampos").innerHTML=ocCamposEtapa(o,e.target.value);});
$("#ocOvCorpo").addEventListener("click",async e=>{const o=OC.lista.find(x=>x.id===OC.atual);if(!o)return;const t=e.target;
  const ab=t.closest("tr[data-ocab]");if(ab){ocAbrir(+ab.dataset.ocab);return;}
  if(t.id==="ocEditar"){$("#ocOv").hidden=true;ocForm(o);return;}
  if(t.id==="ocResumoBtn"){$("#ocResumoBox").hidden=!$("#ocResumoBox").hidden;return;}
  if(t.id==="ocFicha"){t.disabled=true;setMsg("#ocOvMsg","Gerando a ficha…");try{await ocFichaPdf(o);setMsg("#ocOvMsg","Ficha baixada.");}catch(err){setMsg("#ocOvMsg","Não foi possível gerar a ficha. "+msgErr(err),true);}finally{t.disabled=false;}return;}
  if(t.id==="ocResumoCopiar"){try{await navigator.clipboard.writeText($("#ocResumoTxt").value);setMsg("#ocResumoMsg","Texto copiado.");}catch(err){$("#ocResumoTxt").select();setMsg("#ocResumoMsg","Selecione o texto e copie (Ctrl+C).");}return;}
  if(t.id==="ocExcluir"){if(!t.classList.contains("armed")){t.classList.add("armed");t.textContent="Clique de novo para excluir";setTimeout(()=>{if(t.isConnected){t.classList.remove("armed");t.textContent="Excluir (teste)";}},4000);return;}
    t.disabled=true;try{const vid=await rpc("molh_oc_excluir",{p_token:token,p_ambiente:OC_AMBIENTE,p_id:o.id});if(vid&&OC_PONTE_URL){try{await ocPonte({acao:"apagar",id:vid});}catch(err){}}
      $("#ocOv").hidden=true;OC.atual=null;await ocCarregar();setMsg("#ocMsg","Ocorrência "+o.numero+" excluída.");}catch(err){t.disabled=false;setMsg("#ocOvMsg",msgErr(err),true);}return;}
  if(t.id==="ocVidEnviar"){const arq=$("#ocVidNovo").files[0];if(!arq)return setMsg("#ocOvMsg","Escolha o arquivo do vídeo.",true);
    t.disabled=true;setMsg("#ocOvMsg","Enviando o vídeo ao Google Drive ("+ocMB(arq.size)+")…");
    try{await ocEnviarVideo(o,arq);await ocCarregar();setMsg("#ocOvMsg","Vídeo enviado.");}catch(err){t.disabled=false;setMsg("#ocOvMsg",msgErr(err),true);}return;}
  if(t.id==="ocEtSalvar"){const et=$("#ocEtNova").value,d={};document.querySelectorAll("#ocEtCampos [data-oce]").forEach(i=>d[i.dataset.oce]=i.value.trim());
    if(et==="descartada"&&!d.motivo_descarte)return setMsg("#ocEtMsg",ERROS.OC_SEM_MOTIVO_DESCARTE,true);
    t.disabled=true;try{await rpc("molh_oc_etapa",{p_token:token,p_ambiente:OC_AMBIENTE,p_id:o.id,p_etapa:et,p_dados:d,p_obs:$("#ocEtObs").value.trim()});
      await ocCarregar();setMsg("#ocOvMsg","Etapa atualizada: "+OC_ET[et].l+".");}catch(err){t.disabled=false;setMsg("#ocEtMsg",msgErr(err),true);}return;}});

/* ---------- ficha da ocorrência em PDF (mesma organização da ficha do rastreador, com as cores da Central COA) ---------- */
async function ocFichaPdf(o){
  await loadScript("https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js");
  const doc=novoDoc(210,297),W=210,M=14,LW=W-2*M,agora=new Date();
  const NAVY=[11,42,74],AZUL=[31,111,209],FUNDO=[227,237,247],LINHA=[201,216,232],TXT=[13,34,56],MUT=[77,102,128],VERM=[194,58,58];
  const dataHora=d=>pad(d.getDate())+"/"+pad(d.getMonth()+1)+"/"+d.getFullYear()+" "+fmtHM(d)+":"+pad(d.getSeconds());
  const ult=et=>{const h=(o.hist||[]).filter(x=>x.etapa===et);return h.length?h[h.length-1]:null;};
  let y=0,pagina=1;
  const rodape=()=>{doc.setFont("helvetica","normal");doc.setFontSize(7.5);doc.setTextColor(...MUT);doc.text("Central COA · Ocorrência "+o.numero,M,290);doc.text("Página "+pagina,W-M,290,{align:"right"});};
  const novaPagina=()=>{rodape();doc.addPage([210,297],"portrait");pagina++;y=14;};
  // tabela: cabeçalho com fundo azul-claro; cada célula quebra a linha sozinha
  // quebra o texto na largura da célula; palavra longa demais (link, nome de arquivo) é cortada em pedaços
  const quebra=(t,lw)=>{const out=[];doc.splitTextToSize(String(t??"—"),lw).forEach(l=>{if(doc.getTextWidth(l)<=lw){out.push(l);return;}let cur="";for(const ch of l){if(doc.getTextWidth(cur+ch)>lw&&cur){out.push(cur);cur=ch;}else cur+=ch;}if(cur)out.push(cur);});return out.length?out:[""];};
  const tabela=(cols,linhas,x,yy,w,desenhar)=>{const tot=cols.reduce((a,c)=>a+c[1],0),k=w/tot,lh=4.3;let h=0;
    const linhaAlt=(cel,neg)=>{doc.setFont("helvetica",neg?"bold":"normal");doc.setFontSize(9);return Math.max(...cel.map((v,i)=>quebra(v,cols[i][1]*k-5).length));};
    const desenhaLinha=(cel,neg,fundo)=>{const n=linhaAlt(cel,neg),alt=n*lh+5;
      if(desenhar){if(fundo){doc.setFillColor(...fundo);doc.rect(x,yy+h,w,alt,"F");}let cx=x;
        cel.forEach((v,i)=>{doc.setFont("helvetica",neg?"bold":"normal");doc.setFontSize(9);doc.setTextColor(...(neg?NAVY:TXT));
          const ls=quebra(v,cols[i][1]*k-5);doc.text(ls,cx+2.5,yy+h+5.2);
          if(!neg&&cols[i][2]&&ocUrlOk(v)){doc.link(cx+2.5,yy+h+1.5,cols[i][1]*k-5,ls.length*lh+2,{url:String(v)});}cx+=cols[i][1]*k;});
        if(!fundo){doc.setDrawColor(...LINHA);doc.setLineWidth(.2);doc.line(x,yy+h+alt,x+w,yy+h+alt);}}
      h+=alt;};
    desenhaLinha(cols.map(c=>c[0]),true,FUNDO);linhas.forEach(l=>desenhaLinha(l,false,null));return h;};
  // seção: cartão com borda e título; se não couber na página, vai para a próxima
  const secao=(titulo,partes)=>{const mede=()=>{let h=12;partes.forEach((pt,i)=>h+=pt(false,0)+(i<partes.length-1?3:0));return h+4;};const alt=mede();
    if(y+alt>282)novaPagina();const y0=y;doc.setDrawColor(...LINHA);doc.setLineWidth(.3);doc.roundedRect(M,y0,LW,alt,2,2,"S");
    doc.setFont("helvetica","bold");doc.setFontSize(12);doc.setTextColor(...NAVY);doc.text(titulo,M+4,y0+8);
    let yy=y0+12;partes.forEach(pt=>{yy+=pt(true,yy)+3;});y=y0+alt+4;};
  const T=(cols,linhas)=>(desenhar,yy)=>tabela(cols,linhas,M+4,yy,LW-8,desenhar);

  // cabeçalho
  doc.setFillColor(...NAVY);doc.rect(0,0,W,30,"F");doc.setFillColor(...AZUL);doc.rect(0,30,W,1.2,"F");
  doc.setTextColor(255,255,255);doc.setFont("helvetica","bold");doc.setFontSize(20);doc.text("CENTRAL COA",M,15);
  doc.setFont("helvetica","normal");doc.setFontSize(9);doc.setTextColor(214,229,249);doc.text("Ocorrência de vídeo · cartão de memória",M,22);
  doc.setFont("helvetica","bold");doc.setFontSize(11);doc.setTextColor(255,255,255);doc.text("Data de exportação: "+dataHora(agora),W-M,13,{align:"right"});
  doc.setFontSize(14);doc.text("Nº da ocorrência: "+o.numero,W-M,21.5,{align:"right"});
  y=40;

  const trat=ult("tratativa"),rh=ult("rh");
  secao("Detalhes da ocorrência",[
    T([["Situação",22],["Frente",18],["Identificador",18],["Origem",22],["Tipo",30]],[[OC_ET[o.etapa].l,o.frente||"—","Frota "+o.frota,o.origem||"Cartão de memória",o.tipo]]),
    T([["Responsável tratativa",28],["Data da tratativa",22],["Data e hora do fato",22],["Leitura do cartão",20],["Registrada por",28]],
      [[o.responsavel||"—",trat?dataHora(new Date(trat.quando)):"—",dataHora(new Date(o.ocorrido_em)),o.cartao_lido_em?ocD(o.cartao_lido_em):"—",(o.criado_por||"—")+"\n"+ocDH(o.criado_em)]])]);
  secao("Tratativa",[
    T([["Medida",26],["Prazo",16],["Enviada ao RH",22],["Nº / protocolo RH",20],["Ciência do colaborador",22]],
      [[o.medida||"—",o.prazo?ocD(o.prazo):"—",o.rh_enviado_em?ocD(o.rh_enviado_em):(rh?ocDH(rh.quando):"—"),o.rh_protocolo||"—",o.ciencia_em?ocD(o.ciencia_em):"—"]]),
    ...(o.rh_retorno||o.motivo_descarte?[T([[o.motivo_descarte?"Motivo do descarte":"Retorno do RH",100]],[[o.motivo_descarte||o.rh_retorno]])]:[])]);
  const R=ocReinc(o.operador,o.ocorrido_em,o.id);
  secao("Operador",[
    T([["Operador",34],["Situação",22],["Observações",56]],[[o.operador||"Não identificado",OC_ET[o.etapa].l+(o.medida?" · "+o.medida:""),o.descricao||"Sem observações"]]),
    T([["Reincidência nos 12 meses anteriores",100]],[[R.length?R.map(x=>x.numero+" · "+ocD(String(x.ocorrido_em).slice(0,10))+" · "+x.tipo+(x.medida?" · "+x.medida:"")).join("\n"):"Nenhuma ocorrência anterior."]])]);
  secao("Vídeo",o.video_url?[T([["Arquivo",100]],[[o.video_nome||"—"]]),T([["Link (clique para abrir)",100,true]],[[o.video_url]])]:[T([["Arquivo",100]],[["Sem vídeo enviado."]])]);
  const H=[...(o.hist||[])];
  secao("Histórico",[T([["Data e hora",22],["Etapa",22],["Observação",46],["Por",20]],H.map(h=>[ocDH(h.quando),(OC_ET[h.etapa]||{}).l||h.etapa,h.obs||"—",h.por||"—"]))]);
  // assinaturas
  if(y+30>282)novaPagina();
  doc.setDrawColor(...LINHA);doc.setLineWidth(.3);doc.roundedRect(M,y,LW,28,2,2,"S");
  doc.setFont("helvetica","bold");doc.setFontSize(10.5);doc.setTextColor(...NAVY);doc.text("Responsável da tratativa:",M+6,y+9);doc.text("Operador apontado:",M+LW/2+3,y+9);
  doc.setFont("helvetica","normal");doc.setFontSize(9.5);doc.setTextColor(...TXT);
  doc.text(o.responsavel||"",M+6,y+15);doc.text(o.operador||"",M+LW/2+3,y+15);
  doc.text("Assinatura ______________________________",M+6,y+23);doc.text("Assinatura ______________________________",M+LW/2+3,y+23);
  y+=32;
  if(ocAtraso(o)&&ocAtraso(o).atraso){doc.setFont("helvetica","bold");doc.setFontSize(8.5);doc.setTextColor(...VERM);doc.text("Etapa atrasada há "+ocAtraso(o).atraso+" dia(s) na data da exportação.",M,y);}
  rodape();
  baixarArquivo(doc.output("blob"),"Ocorrencia_"+o.numero+".pdf");}
$("#ocOvFechar").addEventListener("click",()=>{$("#ocOv").hidden=true;OC.atual=null;});
document.addEventListener("keydown",e=>{if(e.key!=="Escape")return;if(!$("#ocFormOv").hidden)$("#ocFormOv").hidden=true;else if(!$("#ocOv").hidden){$("#ocOv").hidden=true;OC.atual=null;}});
'''
R('''function allowed(){''',JS+'''function allowed(){''')
open(p,'w').write(s)
