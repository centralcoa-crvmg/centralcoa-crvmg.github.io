"""Mudança (04/12/2026): Frota › Parâmetros — preenche e exporta os "Parâmetros Operacionais" (substitui a planilha
Parâmetros_Operacionais.xlsm, que tinha a aba Parametros + a aba Base).
- Formulário: data, frente, turno, fazenda; colhedora (extrator primário, RPM do motor, velocidade, observação);
  trator (RPM basculhando, RPM do motor, velocidade, observação); monitor(a) e responsável.
  Ao trocar a frente, vem preenchido com o último registro dela (só se muda o que mudou).
- Prévia da imagem ao lado, igual ao quadro da planilha (logo, colhedora, trator). "Salvar e gerar imagem" grava no
  histórico e deixa baixar, copiar ou compartilhar (WhatsApp no celular).
- Histórico (a aba Base da planilha foi importada: 1.525 registros de 08/04 a 03/12/2026), com filtro, editar,
  refazer a imagem, excluir e exportar para Excel (CSV).
- Banco: molh_parametros (supabase/parametros.sql); ambiente separa oficial e teste (OC_AMBIENTE). Acesso por liberação
  de usuário (molh_usuarios.rel_parametros; tela Usuários, coluna Relatórios, caixa "Parâmetros")."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
def ic(d):return f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
AJUSTE='<path d="M4 6h8M16 6h4M4 12h4M12 12h8M4 18h10M18 18h2"/><circle cx="14" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="16" cy="18" r="2"/>'
# ---------- menu ----------
R('<button data-v="monit" id="tabMonit">',f'<button data-v="parametros" id="tabPar" hidden>{ic(AJUSTE)}<span>Parâmetros</span></button>\n      <button data-v="monit" id="tabMonit">')
R('if(relPode("abastecimento"))v.push("abastecimento");','if(relPode("abastecimento"))v.push("abastecimento");if(relPode("parametros"))v.push("parametros");')
R('$("#tabAbast").hidden=!relPode("abastecimento");["#tabConsCol"','$("#tabAbast").hidden=!relPode("abastecimento");$("#tabPar").hidden=!relPode("parametros");["#tabConsCol"')
R('$("#tabAbast").hidden=!relPode("abastecimento");lyGrupos();}','$("#tabAbast").hidden=!relPode("abastecimento");$("#tabPar").hidden=!relPode("parametros");lyGrupos();}')
R('const LY_PAG={','const LY_PAG={parametros:["Frota","Parâmetros operacionais"],')
R('  if(v==="usuarios")carregarUsuarios();if(v==="ocorrencias")ocCarregar();','  if(v==="usuarios")carregarUsuarios();if(v==="ocorrencias")ocCarregar();if(v==="parametros")parCarregar();')
R('''.forEach(x=>$("#v-"+x).hidden=x!==v);''','''.forEach(x=>$("#v-"+x).hidden=x!==v);$("#v-parametros").hidden=v!=="parametros";''')
# ---------- liberação na tela Usuários ----------
R('["consumo","excessos","abastecimento"].map(t=>','["consumo","excessos","abastecimento","parametros"].map(t=>')
R('> ${t==="consumo"?"Consumo":t==="excessos"?"Excessos":"Abastecimento"}</label>','> ${{consumo:"Consumo",excessos:"Excessos",abastecimento:"Abastecimento",parametros:"Parâmetros"}[t]}</label>')
R('nome=t==="consumo"?"Consumo":t==="excessos"?"Excessos":"Abastecimento";','nome={consumo:"Consumo",excessos:"Excessos",abastecimento:"Abastecimento",parametros:"Parâmetros"}[t];')
# ---------- mensagens ----------
R('  OC_SEM_MEDIDA:"Escolha a medida.",','''  OC_SEM_MEDIDA:"Escolha a medida.",
  PAR_SEM_DATA:"Informe a data.",PAR_SEM_FRENTE:"Escolha a frente.",PAR_SEM_TURNO:"Escolha o turno.",''')
# ---------- tela ----------
R('''  <section id="v-usuarios" class="sec" hidden>''','''  <section id="v-parametros" class="sec" hidden>
    <div class="sec-head"><span class="note">Preencha, confira a prévia e gere a imagem para mandar no grupo. Ao escolher a frente, os campos vêm com o último registro dela.</span></div>
    <div class="par-grid">
      <form class="par-form" id="parForm" novalidate autocomplete="off">
        <fieldset><legend>Geral</legend>
          <label>Data<input type="date" id="parData" required></label>
          <label>Frente<select id="parFrente"><option value="">Escolha…</option><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option><option>6</option></select></label>
          <div class="par-turno"><span>Turno</span><div role="radiogroup" aria-label="Turno" id="parTurno"><button type="button" data-t="A">A <small>07–15h</small></button><button type="button" data-t="B">B <small>15–23h</small></button><button type="button" data-t="C">C <small>23–07h</small></button></div></div>
          <label>Fazenda<input id="parFazenda" inputmode="numeric" maxlength="20" placeholder="9443"></label>
        </fieldset>
        <fieldset class="par-col"><legend>Colhedora</legend>
          <label>Extr. primário<input id="parExtr" type="number" inputmode="numeric" min="0" step="1" placeholder="900"></label>
          <label>RPM do motor<input id="parRpmCol" type="number" inputmode="numeric" min="0" step="1" placeholder="2000"></label>
          <label>Velocidade (km/h)<input id="parVelCol" type="number" inputmode="decimal" min="0" step="0.1" placeholder="6,5"></label>
          <label class="full">Observação<input id="parObsCol" maxlength="120"></label>
        </fieldset>
        <fieldset class="par-tra"><legend>Trator / transbordo</legend>
          <label>RPM basculhando<input id="parRpmBasc" type="number" inputmode="numeric" min="0" step="1" placeholder="1250"></label>
          <label>RPM do motor<input id="parRpmTra" type="number" inputmode="numeric" min="0" step="1" placeholder="1650"></label>
          <label>Velocidade (km/h)<input id="parVelTra" type="number" inputmode="decimal" min="0" step="0.1" placeholder="20,0"></label>
          <label class="full">Observação<input id="parObsTra" maxlength="120"></label>
        </fieldset>
        <fieldset><legend>Equipe</legend>
          <label>Monitor(a)<input id="parMonitor" list="parMonitores" maxlength="60"></label>
          <label>Responsável<input id="parResp" list="parResponsaveis" maxlength="60"></label>
          <datalist id="parMonitores"></datalist><datalist id="parResponsaveis"></datalist>
        </fieldset>
        <div class="actions"><button class="btn" type="submit" id="parSalvar">Salvar e gerar imagem</button><button class="btn ghost" type="button" id="parNovo">Novo</button><span class="msg" id="parMsg"></span></div>
      </form>
      <div class="par-prev">
        <div class="par-prev-h"><b>Prévia</b><span id="parEditando"></span></div>
        <canvas id="parCanvas" aria-label="Prévia da imagem dos parâmetros"></canvas>
        <div class="actions" id="parAcoes" hidden><button class="btn" type="button" id="parCompartilhar" hidden>Compartilhar</button><button class="btn ghost" type="button" id="parCopiar">Copiar imagem</button><button class="btn ghost" type="button" id="parBaixar">Baixar imagem</button></div>
      </div>
    </div>
    <div class="sec-head" style="margin-top:8px"><h2>Histórico</h2><span class="note" id="parHistNota"></span></div>
    <div class="filters">
      <label>Frente<select id="parfFrente"><option value="">Todas</option><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option><option>6</option></select></label>
      <label>De<input type="date" id="parfDe"></label><label>Até<input type="date" id="parfAte"></label>
      <label>Busca<input id="parfBusca" placeholder="fazenda, monitor, observação"></label>
      <div style="align-self:flex-end"><button class="btn ghost" type="button" id="parExportar">Exportar Excel (CSV)</button></div>
    </div>
    <div class="tablebox" id="parHist"></div>
  </section>

  <section id="v-usuarios" class="sec" hidden>''')
R('</style>\n</head>','''.par-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,560px);gap:16px;align-items:start}
@media (max-width:1180px){.par-grid{grid-template-columns:1fr}}
.par-form{display:flex;flex-direction:column;gap:12px}
.par-form fieldset{margin:0;border:1px solid var(--line);border-radius:var(--r);background:var(--surface);padding:12px 14px 14px;display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px 12px;box-shadow:var(--sombra,none)}
.par-form legend{font-weight:600;font-size:13px;padding:0 6px;color:var(--fg)}
.par-form .full{grid-column:1/-1}.par-col{border-left:4px solid #6aa84f!important}.par-tra{border-left:4px solid #4a7bd0!important}
.par-turno{display:flex;flex-direction:column;gap:4px;font-size:13px;font-weight:500;color:var(--muted)}
.par-turno>div{display:flex;gap:6px}.par-turno button{flex:1;padding:8px 6px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg);font:600 15px var(--body);cursor:pointer}
.par-turno button small{font-weight:400;font-size:11px;color:var(--muted)}
.par-turno button[aria-checked="true"]{background:var(--water);border-color:var(--water);color:#fff}.par-turno button[aria-checked="true"] small{color:#e6f0ff}
.par-prev{position:sticky;top:calc(var(--toph,58px) + 12px);background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:12px;box-shadow:var(--sombra,none);display:flex;flex-direction:column;gap:10px}
.par-prev-h{display:flex;justify-content:space-between;gap:8px;font-size:13px;color:var(--muted)}.par-prev-h b{color:var(--fg)}
#parCanvas{width:100%;height:auto;display:block;border-radius:6px;background:#fff}
#parHist td.num,#parHist th.num{text-align:right}#parHist td{white-space:nowrap}
</style>
</head>''')
JS=r'''/* ===== Parâmetros operacionais (substitui a planilha Parâmetros_Operacionais.xlsm) ===== */
const PAR={lista:[],editando:null,turno:"",img:null,blob:null,carregado:false};
const PAR_IMGS={};["colhedora","trator","logo-crv"].forEach(n=>{const im=new Image();im.onload=()=>parPrevia();im.src=(location.pathname.includes("/teste/")?"../":"")+"assets/parametros/"+n+".png";PAR_IMGS[n]=im;});
const parN=v=>v===null||v===undefined||v===""?"":String(v);
const parVel=v=>v===null||v===undefined||v===""?"":Number(v).toFixed(1).replace(".",",");
const parDataBR=d=>d?d.split("-").reverse().join("/"):"";
function parTurnoAgora(){const h=new Date().getHours();return h>=7&&h<15?"A":h>=15&&h<23?"B":"C";}
function parSetTurno(t){PAR.turno=t;document.querySelectorAll("#parTurno button").forEach(b=>b.setAttribute("aria-checked",b.dataset.t===t?"true":"false"));parPrevia();}
const PAR_CAMPOS=[["parData","data"],["parFrente","frente"],["parFazenda","fazenda"],["parExtr","extr_primario"],["parRpmCol","rpm_colhedora"],["parVelCol","vel_colhedora"],["parObsCol","obs_colhedora"],["parRpmBasc","rpm_basculhando"],["parRpmTra","rpm_trator"],["parVelTra","vel_trator"],["parObsTra","obs_trator"],["parMonitor","monitor"],["parResp","responsavel"]];
function parDados(){const d={turno:PAR.turno};PAR_CAMPOS.forEach(([id,k])=>d[k]=$("#"+id).value.trim());return d;}
function parPreencher(r,soParametros){PAR_CAMPOS.forEach(([id,k])=>{if(soParametros&&(k==="data"||k==="frente"))return;$("#"+id).value=r[k]===null||r[k]===undefined?"":String(r[k]);});if(!soParametros)parSetTurno(r.turno||"");}
async function parCarregar(){try{const r=await rpc("molh_par_lista",{p_token:token,p_ambiente:OC_AMBIENTE});PAR.lista=r.registros||[];PAR.hoje=r.hoje;
  const mon=[...new Set(PAR.lista.map(x=>(x.monitor||"").trim()).filter(Boolean))].sort(),resp=[...new Set(PAR.lista.map(x=>(x.responsavel||"").trim()).filter(Boolean).concat(["MANOEL LEÃO","JOÃO EDUARDO"]))].sort();
  $("#parMonitores").innerHTML=mon.map(m=>`<option value="${esc(m)}">`).join("");$("#parResponsaveis").innerHTML=resp.map(m=>`<option value="${esc(m)}">`).join("");
  if(!PAR.carregado){PAR.carregado=true;parNovo();if(!$("#parfDe").value){const d=new Date(Date.now()-30*864e5);$("#parfDe").value=d.toISOString().slice(0,10);}}
  parHist();}catch(err){$("#parHist").innerHTML=`<p class="hint" style="padding:12px">${esc(msgErr(err))}</p>`;}}
function parNovo(){PAR.editando=null;$("#parForm").reset();$("#parData").value=PAR.hoje||new Date().toISOString().slice(0,10);parSetTurno(parTurnoAgora());
  $("#parResp").value=(PAR.lista[0]||{}).responsavel||"";$("#parMonitor").value=(perfil&&perfil.nome?perfil.nome.split(" ")[0].toUpperCase():"");
  $("#parSalvar").textContent="Salvar e gerar imagem";$("#parEditando").textContent="";$("#parAcoes").hidden=true;setMsg("#parMsg","");parPrevia();}
$("#parFrente").addEventListener("change",()=>{if(PAR.editando)return parPrevia();const f=+$("#parFrente").value,u=PAR.lista.find(x=>x.frente===f);
  if(u){parPreencher(u,true);$("#parMonitor").value=$("#parMonitor").value||u.monitor;setMsg("#parMsg","Valores do último registro da frente "+f+" ("+parDataBR(u.data)+", turno "+u.turno+"). Mude só o que mudou.");}parPrevia();});
$("#parTurno").addEventListener("click",e=>{const b=e.target.closest("button[data-t]");if(b)parSetTurno(b.dataset.t);});
$("#parForm").addEventListener("input",()=>{$("#parAcoes").hidden=true;parPrevia();});
$("#parNovo").addEventListener("click",parNovo);
/* desenha o quadro igual ao da planilha */
function parDesenhar(cv,d,esc2){const W=600,H=456,k=esc2||2;cv.width=W*k;cv.height=H*k;const c=cv.getContext("2d");c.setTransform(k,0,0,k,0,0);
  c.fillStyle="#fff";c.fillRect(0,0,W,H);
  const L=PAR_IMGS["logo-crv"];if(L.complete&&L.naturalWidth)c.drawImage(L,8,12,138,138*L.naturalHeight/L.naturalWidth);
  const circ=(img,cx,cy,r)=>{c.save();c.beginPath();c.arc(cx,cy,r,0,Math.PI*2);c.fillStyle="#2f5b9a";c.fill();c.lineWidth=3;c.strokeStyle="#d7e3f4";c.stroke();c.clip();
    if(img.complete&&img.naturalWidth){const w=r*2*.98,h=w*img.naturalHeight/img.naturalWidth;c.drawImage(img,cx-w/2,cy-h/2+4,w,h);}c.restore();};
  circ(PAR_IMGS.colhedora,77,196,66);circ(PAR_IMGS.trator,77,350,66);
  const x0=154,x1=592,xm=380,top=8,rh=29.4;let y=top;
  c.fillStyle="#1f3864";c.fillRect(x0,y,x1-x0,28);c.fillStyle="#fff";c.font="600 17px 'IBM Plex Sans',Arial,sans-serif";c.textAlign="center";c.textBaseline="middle";c.fillText("Parâmetros Operacionais",(x0+x1)/2,y+14.5);y+=28;
  const linhas=[["Data",parDataBR(d.data),"#f2f2f2"],["Frente",parN(d.frente),"#f2f2f2"],["Turno",parN(d.turno),"#f2f2f2"],["Fazenda",parN(d.fazenda),"#f2f2f2"],
    ["Extr. Primário",parN(d.extr_primario),"#e2efda"],["RPM do Motor",parN(d.rpm_colhedora),"#e2efda"],["Velocidade",parVel(d.vel_colhedora),"#e2efda"],["Observação",parN(d.obs_colhedora),"#e2efda"],
    ["RPM Basculhando",parN(d.rpm_basculhando),"#dae3f3"],["RPM do Motor",parN(d.rpm_trator),"#dae3f3"],["Velocidade",parVel(d.vel_trator),"#dae3f3"],["Observação",parN(d.obs_trator),"#dae3f3"],
    ["Monitor(a)",parN(d.monitor).toUpperCase(),"#f2f2f2"],["Responsável",parN(d.responsavel).toUpperCase(),"#f2f2f2"]];
  const y0=y;linhas.forEach(([lb,v,bg])=>{c.fillStyle=bg;c.fillRect(x0,y,x1-x0,rh);c.fillStyle="#111";c.textAlign="left";c.font="500 16px 'IBM Plex Sans',Arial,sans-serif";c.fillText(lb,x0+6,y+rh/2+1);
    c.textAlign="center";let f=16;c.font=`500 ${f}px 'IBM Plex Sans',Arial,sans-serif`;while(c.measureText(v).width>x1-xm-10&&f>10){f--;c.font=`500 ${f}px 'IBM Plex Sans',Arial,sans-serif`;}c.fillText(v,(xm+x1)/2,y+rh/2+1);y+=rh;});
  c.strokeStyle="#1b1b1b";c.lineWidth=1.4;c.strokeRect(x0,top,x1-x0,y-top);c.beginPath();for(let i=0,yy=y0;i<=linhas.length;i++,yy+=rh){c.moveTo(x0,yy);c.lineTo(x1,yy);}c.moveTo(xm,y0);c.lineTo(xm,y);c.stroke();
  c.lineWidth=2.4;c.beginPath();[4,8,12].forEach(i=>{c.moveTo(x0,y0+i*rh);c.lineTo(x1,y0+i*rh);});c.stroke();}
let parT=null;function parPrevia(){clearTimeout(parT);parT=setTimeout(()=>{if(!$("#parCanvas"))return;parDesenhar($("#parCanvas"),parDados(),2);},60);}
function parNomeArq(d){return `Parametros_F${d.frente||"-"}_${d.turno||"-"}_${d.data||""}.png`;}
async function parGerarBlob(d){if(document.fonts&&document.fonts.ready)await document.fonts.ready;const cv=document.createElement("canvas");parDesenhar(cv,d,2.5);return await new Promise(r=>cv.toBlob(r,"image/png"));}
async function parMostrarAcoes(d){PAR.blob=await parGerarBlob(d);PAR.nome=parNomeArq(d);$("#parAcoes").hidden=false;
  const f=new File([PAR.blob],PAR.nome,{type:"image/png"});$("#parCompartilhar").hidden=!(navigator.canShare&&navigator.canShare({files:[f]}));}
$("#parForm").addEventListener("submit",async e=>{e.preventDefault();const d=parDados();
  if(!d.data)return setMsg("#parMsg",ERROS.PAR_SEM_DATA,true);if(!d.frente)return setMsg("#parMsg",ERROS.PAR_SEM_FRENTE,true);if(!d.turno)return setMsg("#parMsg",ERROS.PAR_SEM_TURNO,true);
  if(!d.fazenda)return setMsg("#parMsg","Informe a fazenda.",true);
  const dup=!PAR.editando&&PAR.lista.find(x=>x.data===d.data&&String(x.frente)===String(d.frente)&&x.turno===d.turno);
  if(dup&&!confirmarDup(dup))return;
  const b=$("#parSalvar");b.disabled=true;try{const r=await rpc("molh_par_salvar",{p_token:token,p_ambiente:OC_AMBIENTE,p_id:PAR.editando,p_dados:d});PAR.editando=r.id;
    await parCarregar();$("#parSalvar").textContent="Salvar alterações";$("#parEditando").textContent="Registro salvo · frente "+d.frente+" · turno "+d.turno;
    await parMostrarAcoes(d);setMsg("#parMsg","Salvo. Baixe, copie ou compartilhe a imagem.");}catch(err){setMsg("#parMsg",msgErr(err),true);}finally{b.disabled=false;}});
function confirmarDup(x){if(PAR.dupOk===x.id)return true;PAR.dupOk=x.id;setMsg("#parMsg",`Já existe registro da frente ${x.frente}, turno ${x.turno}, em ${parDataBR(x.data)}. Clique de novo em "Salvar" para gravar outro, ou abra o existente no histórico para editar.`,true);return false;}
$("#parBaixar").addEventListener("click",()=>{if(PAR.blob)baixarArquivo(PAR.blob,PAR.nome);});
$("#parCopiar").addEventListener("click",async()=>{try{await navigator.clipboard.write([new ClipboardItem({"image/png":PAR.blob})]);setMsg("#parMsg","Imagem copiada. Cole no WhatsApp (Ctrl+V).");}catch(e){setMsg("#parMsg","Este navegador não deixou copiar a imagem. Use Baixar imagem.",true);}});
$("#parCompartilhar").addEventListener("click",async()=>{try{await navigator.share({files:[new File([PAR.blob],PAR.nome,{type:"image/png"})],title:"Parâmetros operacionais"});}catch(e){}});
/* histórico */
function parFiltrados(){const fr=$("#parfFrente").value,de=$("#parfDe").value,ate=$("#parfAte").value,q=$("#parfBusca").value.trim().toLowerCase();
  return PAR.lista.filter(x=>(!fr||String(x.frente)===fr)&&(!de||x.data>=de)&&(!ate||x.data<=ate)&&(!q||[x.fazenda,x.monitor,x.responsavel,x.obs_colhedora,x.obs_trator].join(" ").toLowerCase().includes(q)));}
function parHist(){const L=parFiltrados();$("#parHistNota").textContent=`${L.length} registro${L.length===1?"":"s"} no filtro · ${PAR.lista.length} no total`;
  $("#parHist").innerHTML=L.length?`<table><thead><tr><th></th><th>Data</th><th>Frente</th><th>Turno</th><th>Fazenda</th><th class="num">Extr.</th><th class="num">RPM colh.</th><th class="num">Vel. colh.</th><th class="num">RPM basc.</th><th class="num">RPM trator</th><th class="num">Vel. trator</th><th>Monitor(a)</th><th>Responsável</th></tr></thead><tbody>${L.slice(0,400).map(x=>`<tr><td><button class="btn ghost small" data-pared="${x.id}">Abrir</button> <button class="btn danger small" data-pardel="${x.id}">Excluir</button></td><td>${parDataBR(x.data)}</td><td>${x.frente}</td><td>${esc(x.turno)}</td><td>${esc(x.fazenda)}</td><td class="num">${parN(x.extr_primario)}</td><td class="num">${parN(x.rpm_colhedora)}</td><td class="num">${parVel(x.vel_colhedora)}</td><td class="num">${parN(x.rpm_basculhando)}</td><td class="num">${parN(x.rpm_trator)}</td><td class="num">${parVel(x.vel_trator)}</td><td>${esc(x.monitor)}</td><td>${esc(x.responsavel)}</td></tr>`).join("")}</tbody></table>${L.length>400?`<p class="hint" style="padding:8px 12px">Mostrando 400 de ${L.length}. Use o filtro ou exporte para ver todos.</p>`:""}`:'<p class="hint" style="padding:12px">Nenhum registro nesse filtro.</p>';}
["#parfFrente","#parfDe","#parfAte","#parfBusca"].forEach(id=>$(id).addEventListener("input",parHist));
$("#parHist").addEventListener("click",async e=>{const ed=e.target.closest("[data-pared]"),dl=e.target.closest("[data-pardel]");
  if(ed){const x=PAR.lista.find(r=>String(r.id)===ed.dataset.pared);if(!x)return;PAR.editando=x.id;parPreencher(x,false);$("#parSalvar").textContent="Salvar alterações";$("#parEditando").textContent="Editando o registro de "+parDataBR(x.data)+" · frente "+x.frente+" · turno "+x.turno;await parMostrarAcoes(parDados());setMsg("#parMsg","");window.scrollTo({top:0,behavior:"smooth"});}
  if(dl){if(dl.dataset.arm!=="1"){dl.dataset.arm="1";dl.textContent="Confirmar";setTimeout(()=>{dl.dataset.arm="";dl.textContent="Excluir";},4000);return;}
    try{await rpc("molh_par_excluir",{p_token:token,p_ambiente:OC_AMBIENTE,p_id:+dl.dataset.pardel});if(String(PAR.editando)===dl.dataset.pardel)parNovo();await parCarregar();}catch(err){setMsg("#parMsg",msgErr(err),true);}}});
$("#parExportar").addEventListener("click",()=>{const L=parFiltrados(),cab=["Data","Frente","Turno","Fazenda","Extr. Primário","RPM Motor Colhedora","Velocidade Colhedora","Observação Colhedora","RPM Basculhando","RPM Motor Trator","Velocidade Trator","Observação Trator","Monitor","Responsável"];
  const q=v=>{v=v===null||v===undefined?"":String(v);return /[";\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v;};
  const linhas=L.map(x=>[parDataBR(x.data),x.frente,x.turno,x.fazenda,parN(x.extr_primario),parN(x.rpm_colhedora),parVel(x.vel_colhedora),x.obs_colhedora,parN(x.rpm_basculhando),parN(x.rpm_trator),parVel(x.vel_trator),x.obs_trator,x.monitor,x.responsavel].map(q).join(";"));
  baixarArquivo(new Blob(["﻿"+[cab.join(";")].concat(linhas).join("\r\n")],{type:"text/csv;charset=utf-8"}),"Parametros_Operacionais.csv");});
function allowed(){'''
R('function allowed(){',JS)
open(p,'w').write(s)
