"""Mudança (04/12/2026): Frota › Parâmetros — preenche e exporta os "Parâmetros Operacionais" (substitui a planilha
Parâmetros_Operacionais.xlsm, aba Parametros + aba Base). Pedido do usuário: preencher todas as frentes de uma vez.
- No topo: data, turno (A/B/C), monitor(a) e responsável, uma vez só.
- Uma linha por frente (1 a 5): fazenda; colhedora (extrator primário, RPM do motor, velocidade, observação);
  trator (RPM basculhando, RPM do motor, velocidade, observação). Cada linha já vem com o último registro da frente;
  o que mudar fica amarelo. Se a data e o turno já foram salvos, a tabela abre com o que foi salvo (para corrigir).
  "Incluir" desmarcado = a frente não entra (ex.: parada).
- "Salvar e gerar imagens": grava uma linha por frente e gera uma imagem por frente (igual ao quadro da planilha) e
  uma imagem única com todas as frentes. Baixar, copiar ou compartilhar (WhatsApp no celular).
- Histórico (a aba Base da planilha foi importada: 1.525 registros de 08/04 a 03/12/2026), com filtro, abrir o turno,
  excluir e exportar para Excel (CSV).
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
    <div class="sec-head"><span class="note">Escolha a data e o turno e confira cada frente: a linha já vem com os últimos parâmetros dela. Mude só o que mudou (fica amarelo) e salve.</span></div>
    <div class="par-topo">
      <label>Data<input type="date" id="parData"></label>
      <div class="par-turno"><span>Turno</span><div role="radiogroup" aria-label="Turno" id="parTurno"><button type="button" data-t="A">A <small>07–15h</small></button><button type="button" data-t="B">B <small>15–23h</small></button><button type="button" data-t="C">C <small>23–07h</small></button></div></div>
      <label>Monitor(a)<input id="parMonitor" list="parMonitores" maxlength="60"></label>
      <label>Responsável<input id="parResp" list="parResponsaveis" maxlength="60"></label>
      <datalist id="parMonitores"></datalist><datalist id="parResponsaveis"></datalist>
    </div>
    <p class="par-status" id="parStatus"></p>
    <div class="tablebox par-tab"><table id="parTab">
      <thead><tr class="par-g"><th colspan="3"></th><th colspan="4" class="g-col">Colhedora</th><th colspan="4" class="g-tra">Trator / transbordo</th></tr>
      <tr><th>Incluir</th><th>Frente</th><th>Fazenda</th><th class="g-col">Extr. primário</th><th class="g-col">RPM motor</th><th class="g-col">Velocidade</th><th class="g-col">Observação</th><th class="g-tra">RPM basculhando</th><th class="g-tra">RPM motor</th><th class="g-tra">Velocidade</th><th class="g-tra">Observação</th></tr></thead>
      <tbody id="parCorpo"></tbody></table></div>
    <div class="actions"><button class="btn" type="button" id="parSalvar">Salvar e gerar imagens</button><span class="msg" id="parMsg"></span></div>
    <div class="par-imgs" id="parImgs" hidden>
      <div class="par-imgs-h"><b>Imagens do turno</b><span class="spacer"></span><button class="btn" type="button" id="parCompTodas" hidden>Compartilhar todas</button><button class="btn ghost" type="button" id="parBaixarTodas">Baixar todas</button></div>
      <div class="par-galeria" id="parGaleria"></div>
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
R('</style>\n</head>','''.par-topo{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end;background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:12px 14px;box-shadow:var(--sombra,none)}
.par-topo>label{flex:1 1 170px}.par-topo .par-turno{flex:0 1 300px}
.par-turno{display:flex;flex-direction:column;gap:4px;font-size:13px;font-weight:500;color:var(--muted)}
.par-turno>div{display:flex;gap:6px}.par-turno button{flex:1;padding:8px 6px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg);font:600 15px var(--body);cursor:pointer;white-space:nowrap}
.par-turno button small{font-weight:400;font-size:11px;color:var(--muted)}
.par-turno button[aria-checked="true"]{background:var(--water);border-color:var(--water);color:#fff}.par-turno button[aria-checked="true"] small{color:#e6f0ff}
.par-status{margin:2px 0 0;font-size:13px;color:var(--muted)}
.par-tab table{min-width:1040px}.par-tab th,.par-tab td{padding:6px 5px;vertical-align:middle}
.par-tab tr.par-g th{text-align:center;font-size:12px;padding:6px}.par-tab th.g-col{background:color-mix(in srgb,#6aa84f 22%,var(--surface-2))}.par-tab th.g-tra{background:color-mix(in srgb,#4a7bd0 22%,var(--surface-2))}
.par-tab td input{width:100%;min-width:0;padding:7px 8px;font-size:15px}.par-tab td input[type=number]{max-width:96px}.par-tab td.obs input{min-width:120px}
.par-tab td input.mudou{background:color-mix(in srgb,#f1c232 30%,var(--bg));border-color:#d6a400}
.par-tab td.fr{font:700 18px var(--body);text-align:center;white-space:nowrap}.par-tab td.fr small{display:block;font:500 11px var(--body);color:var(--muted)}
.par-tab tr.fora td:not(:first-child){opacity:.4}.par-tab td input[type=checkbox]{width:20px;height:20px;max-width:none}
.par-tab tr.salvo td.fr small{color:var(--ok,#2e9e5b)}
@media (max-width:900px){.par-tab table{min-width:0}.par-tab thead{display:none}.par-tab table,.par-tab tbody{display:block}
  .par-tab tr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 10px;padding:12px;border-bottom:1px solid var(--line)}
  .par-tab td{display:block;padding:0!important;border:0!important}.par-tab td[data-l]::before{content:attr(data-l);display:block;font-size:11px;font-weight:600;text-transform:uppercase;color:var(--muted);letter-spacing:.05em;margin-bottom:3px}
  .par-tab td.fr{text-align:left}.par-tab td input[type=number]{max-width:none}.par-tab td.obs{grid-column:1/-1}}
.par-imgs{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:12px;box-shadow:var(--sombra,none);display:flex;flex-direction:column;gap:10px}
.par-imgs-h{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.par-imgs-h .spacer{flex:1}
.par-galeria{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.par-card{border:1px solid var(--line);border-radius:10px;padding:8px;background:var(--bg);display:flex;flex-direction:column;gap:8px}
.par-card canvas{width:100%;height:auto;border-radius:6px;background:#fff;display:block}.par-card .actions{gap:6px}.par-card b{font-size:13px}
.par-card.unica{grid-column:1/-1}.par-card.unica canvas{max-width:900px}
#parHist td.num,#parHist th.num{text-align:right}#parHist td{white-space:nowrap}
</style>
</head>''')
JS=r'''/* ===== Parâmetros operacionais: todas as frentes de uma vez (substitui a planilha Parâmetros_Operacionais.xlsm) ===== */
const PAR={lista:[],turno:"",linhas:{},gerados:[],carregado:false};
const PAR_FRENTES=[1,2,3,4,5];
const PAR_K=[["fazenda","Fazenda","text"],["extr_primario","Extr. primário","int"],["rpm_colhedora","RPM motor","int"],["vel_colhedora","Velocidade","dec"],["obs_colhedora","Observação","obs"],
  ["rpm_basculhando","RPM basculhando","int"],["rpm_trator","RPM motor","int"],["vel_trator","Velocidade","dec"],["obs_trator","Observação","obs"]];
const PAR_IMGS={};["colhedora","trator","logo-crv"].forEach(n=>{const im=new Image();im.src=(location.pathname.includes("/teste/")?"../":"")+"assets/parametros/"+n+".png";PAR_IMGS[n]=im;});
const parN=v=>v===null||v===undefined||v===""?"":String(v);
const parVel=v=>v===null||v===undefined||v===""||isNaN(+String(v).replace(",","."))?parN(v):Number(String(v).replace(",",".")).toFixed(1).replace(".",",");
const parDataBR=d=>d?d.split("-").reverse().join("/"):"";
const parNorm=(k,v)=>{v=v===null||v===undefined?"":String(v).trim();if(!v)return "";const t=(PAR_K.find(x=>x[0]===k)||[])[2];return t==="dec"?String(+v.replace(",",".")):t==="int"?String(Math.round(+v)):v;};
function parTurnoAgora(){const h=new Date().getHours();return h>=7&&h<15?"A":h>=15&&h<23?"B":"C";}
function parSetTurno(t){PAR.turno=t;document.querySelectorAll("#parTurno button").forEach(b=>b.setAttribute("aria-checked",b.dataset.t===t?"true":"false"));}
async function parCarregar(){try{const r=await rpc("molh_par_lista",{p_token:token,p_ambiente:OC_AMBIENTE});PAR.lista=r.registros||[];PAR.hoje=r.hoje;
  const mon=[...new Set(PAR.lista.map(x=>(x.monitor||"").trim()).filter(Boolean))].sort(),resp=[...new Set(PAR.lista.map(x=>(x.responsavel||"").trim()).filter(Boolean).concat(["MANOEL LEÃO","JOÃO EDUARDO"]))].sort();
  $("#parMonitores").innerHTML=mon.map(m=>`<option value="${esc(m)}">`).join("");$("#parResponsaveis").innerHTML=resp.map(m=>`<option value="${esc(m)}">`).join("");
  if(!PAR.carregado){PAR.carregado=true;$("#parData").value=PAR.hoje||new Date().toISOString().slice(0,10);parSetTurno(parTurnoAgora());
    if(!$("#parfDe").value)$("#parfDe").value=new Date(Date.now()-30*864e5).toISOString().slice(0,10);parMontar();}
  parHist();}catch(err){$("#parHist").innerHTML=`<p class="hint" style="padding:12px">${esc(msgErr(err))}</p>`;}}
/* monta a tabela da data e turno escolhidos: o que já foi salvo, ou o último registro de cada frente */
function parMontar(){const D=$("#parData").value,T=PAR.turno;PAR.linhas={};let salvos=0;
  const doTurno=PAR.lista.filter(x=>x.data===D&&x.turno===T);
  PAR_FRENTES.forEach(f=>{const ja=doTurno.find(x=>x.frente===f);if(ja){salvos++;PAR.linhas[f]={id:ja.id,ref:ja,val:ja,incl:true,salvo:true};return;}
    const ult=PAR.lista.find(x=>x.frente===f&&!(x.data===D&&x.turno===T));PAR.linhas[f]={id:null,ref:ult||null,val:ult||{},incl:!!ult,salvo:false};});
  const base=doTurno[0]||PAR.lista[0]||{};
  if(doTurno[0]){$("#parMonitor").value=doTurno[0].monitor||"";$("#parResp").value=doTurno[0].responsavel||"";}
  else{if(!$("#parResp").value)$("#parResp").value=base.responsavel||"";if(!$("#parMonitor").value)$("#parMonitor").value=perfil&&perfil.nome?perfil.nome.split(" ")[0].toUpperCase():"";}
  $("#parStatus").textContent=!D||!T?"Escolha a data e o turno.":salvos?`Turno ${T} de ${parDataBR(D)}: ${salvos} frente${salvos>1?"s já salvas":" já salva"}, aberta${salvos>1?"s":""} para corrigir.${salvos<PAR_FRENTES.length?" As outras vêm com o último registro.":""}`:`Turno ${T} de ${parDataBR(D)}: nada salvo ainda. Cada frente vem com o último registro dela.`;
  $("#parCorpo").innerHTML=PAR_FRENTES.map(f=>{const L=PAR.linhas[f],v=L.val||{},ult=L.ref&&!L.salvo?`últ. ${parDataBR(L.ref.data)} ${L.ref.turno}`:L.salvo?"salvo":"sem registro";
    return `<tr data-fr="${f}" class="${L.incl?"":"fora"} ${L.salvo?"salvo":""}"><td data-l="Incluir"><input type="checkbox" data-inc="${f}"${L.incl?" checked":""} aria-label="Incluir frente ${f}"></td><td class="fr" data-l="Frente">Frente ${f}<small>${ult}</small></td>`+
      PAR_K.map(([k,lb,t])=>`<td data-l="${(/colhedora|extr/.test(k)?"Colhedora · ":/trator|basc/.test(k)?"Trator · ":"")+lb}"${t==="obs"?' class="obs"':""}><input data-f="${f}" data-k="${k}" value="${esc(t==="dec"?parN(v[k]):parN(v[k]))}" ${t==="int"?'type="number" inputmode="numeric" step="1" min="0"':t==="dec"?'type="number" inputmode="decimal" step="0.1" min="0"':t==="text"?'inputmode="numeric" maxlength="20"':'maxlength="120"'} aria-label="${lb} da frente ${f}"></td>`).join("")+`</tr>`;}).join("");
  parMarcar();$("#parImgs").hidden=true;setMsg("#parMsg","");}
function parMarcar(){document.querySelectorAll("#parCorpo input[data-k]").forEach(i=>{const L=PAR.linhas[i.dataset.f],r=L&&L.ref;i.classList.toggle("mudou",!!r&&!L.salvo&&parNorm(i.dataset.k,i.value)!==parNorm(i.dataset.k,r[i.dataset.k]));});}
$("#parCorpo").addEventListener("input",e=>{if(e.target.dataset.inc){const f=e.target.dataset.inc;PAR.linhas[f].incl=e.target.checked;e.target.closest("tr").classList.toggle("fora",!e.target.checked);return;}parMarcar();$("#parImgs").hidden=true;});
/* Enter vai para a próxima frente, na mesma coluna */
$("#parCorpo").addEventListener("keydown",e=>{const i=e.target.closest("input[data-k]");if(!i||e.key!=="Enter")return;e.preventDefault();const n=document.querySelector(`#parCorpo input[data-f="${+i.dataset.f+1}"][data-k="${i.dataset.k}"]`);if(n){n.focus();n.select&&n.select();}});
$("#parData").addEventListener("change",parMontar);
$("#parTurno").addEventListener("click",e=>{const b=e.target.closest("button[data-t]");if(b){parSetTurno(b.dataset.t);parMontar();}});
function parLinha(f){const d={data:$("#parData").value,turno:PAR.turno,frente:String(f),monitor:$("#parMonitor").value.trim(),responsavel:$("#parResp").value.trim()};
  document.querySelectorAll(`#parCorpo input[data-f="${f}"][data-k]`).forEach(i=>d[i.dataset.k]=i.value.trim());return d;}
$("#parSalvar").addEventListener("click",async()=>{const D=$("#parData").value;if(!D)return setMsg("#parMsg",ERROS.PAR_SEM_DATA,true);if(!PAR.turno)return setMsg("#parMsg",ERROS.PAR_SEM_TURNO,true);
  const fs=PAR_FRENTES.filter(f=>PAR.linhas[f].incl);if(!fs.length)return setMsg("#parMsg","Marque pelo menos uma frente em Incluir.",true);
  const semFaz=fs.filter(f=>!parLinha(f).fazenda);if(semFaz.length)return setMsg("#parMsg","Informe a fazenda da frente "+semFaz.join(", ")+" (ou desmarque Incluir).",true);
  const b=$("#parSalvar");b.disabled=true;const recs=[];try{for(const f of fs){const d=parLinha(f);setMsg("#parMsg","Salvando a frente "+f+"…");
      const r=await rpc("molh_par_salvar",{p_token:token,p_ambiente:OC_AMBIENTE,p_id:PAR.linhas[f].id,p_dados:d});PAR.linhas[f].id=r.id;recs.push(d);}
    await parCarregar();parMontar();await parGerar(recs);setMsg("#parMsg",`${recs.length} frente${recs.length>1?"s salvas":" salva"}. As imagens estão logo abaixo.`);
    $("#parImgs").scrollIntoView({behavior:"smooth",block:"start"});}catch(err){setMsg("#parMsg",msgErr(err)+(recs.length?` (${recs.length} já salva${recs.length>1?"s":""})`:""),true);}finally{b.disabled=false;}});
/* imagem de uma frente, igual ao quadro da planilha */
function parDesenhar(cv,d,k){const W=600,H=456;k=k||2;cv.width=W*k;cv.height=H*k;const c=cv.getContext("2d");c.setTransform(k,0,0,k,0,0);c.fillStyle="#fff";c.fillRect(0,0,W,H);
  const L=PAR_IMGS["logo-crv"];if(L.complete&&L.naturalWidth)c.drawImage(L,8,12,138,138*L.naturalHeight/L.naturalWidth);
  parCirc(c,PAR_IMGS.colhedora,77,196,66);parCirc(c,PAR_IMGS.trator,77,350,66);
  const x0=154,x1=592,xm=380,top=8,rh=29.4;let y=top;const F=(w,sz)=>`${w} ${sz}px 'IBM Plex Sans',Arial,sans-serif`;
  c.fillStyle="#1f3864";c.fillRect(x0,y,x1-x0,28);c.fillStyle="#fff";c.font=F(600,17);c.textAlign="center";c.textBaseline="middle";c.fillText("Parâmetros Operacionais",(x0+x1)/2,y+14.5);y+=28;
  const G="#f2f2f2",V="#e2efda",A="#dae3f3",linhas=[["Data",parDataBR(d.data),G],["Frente",parN(d.frente),G],["Turno",parN(d.turno),G],["Fazenda",parN(d.fazenda),G],
    ["Extr. Primário",parN(d.extr_primario),V],["RPM do Motor",parN(d.rpm_colhedora),V],["Velocidade",parVel(d.vel_colhedora),V],["Observação",parN(d.obs_colhedora),V],
    ["RPM Basculhando",parN(d.rpm_basculhando),A],["RPM do Motor",parN(d.rpm_trator),A],["Velocidade",parVel(d.vel_trator),A],["Observação",parN(d.obs_trator),A],
    ["Monitor(a)",parN(d.monitor).toUpperCase(),G],["Responsável",parN(d.responsavel).toUpperCase(),G]];
  const y0=y;linhas.forEach(([lb,v,bg])=>{c.fillStyle=bg;c.fillRect(x0,y,x1-x0,rh);c.fillStyle="#111";c.textAlign="left";c.font=F(500,16);c.fillText(lb,x0+6,y+rh/2+1);
    c.textAlign="center";let f=16;c.font=F(500,f);while(c.measureText(v).width>x1-xm-10&&f>10){f--;c.font=F(500,f);}c.fillText(v,(xm+x1)/2,y+rh/2+1);y+=rh;});
  c.strokeStyle="#1b1b1b";c.lineWidth=1.4;c.strokeRect(x0,top,x1-x0,y-top);c.beginPath();for(let i=0,yy=y0;i<=linhas.length;i++,yy+=rh){c.moveTo(x0,yy);c.lineTo(x1,yy);}c.moveTo(xm,y0);c.lineTo(xm,y);c.stroke();
  c.lineWidth=2.4;c.beginPath();[4,8,12].forEach(i=>{c.moveTo(x0,y0+i*rh);c.lineTo(x1,y0+i*rh);});c.stroke();}
function parCirc(c,img,cx,cy,r){c.save();c.beginPath();c.arc(cx,cy,r,0,Math.PI*2);c.fillStyle="#2f5b9a";c.fill();c.lineWidth=3;c.strokeStyle="#d7e3f4";c.stroke();c.clip();
  if(img.complete&&img.naturalWidth){const w=r*2*.98,h=w*img.naturalHeight/img.naturalWidth;c.drawImage(img,cx-w/2,cy-h/2+4,w,h);}c.restore();}
/* imagem única: todas as frentes do turno lado a lado */
function parDesenharTodas(cv,recs,k){const n=recs.length,lw=190,cw=Math.max(92,Math.min(130,560/n)),x0=150,W=x0+lw+cw*n+12,rh=29.4,H=8+28+rh*12+10;k=k||2;cv.width=W*k;cv.height=H*k;
  const c=cv.getContext("2d");c.setTransform(k,0,0,k,0,0);c.fillStyle="#fff";c.fillRect(0,0,W,H);const F=(w,sz)=>`${w} ${sz}px 'IBM Plex Sans',Arial,sans-serif`;
  const L=PAR_IMGS["logo-crv"];if(L.complete&&L.naturalWidth)c.drawImage(L,6,12,134,134*L.naturalHeight/L.naturalWidth);
  const top=8,xm=x0+lw,x1=xm+cw*n;let y=top;c.textBaseline="middle";
  c.fillStyle="#1f3864";c.fillRect(x0,y,x1-x0,28);c.fillStyle="#fff";c.font=F(600,16);c.textAlign="center";c.fillText(`Parâmetros Operacionais · ${parDataBR(recs[0].data)} · Turno ${recs[0].turno}`,(x0+x1)/2,y+14.5);y+=28;
  const y0=y,G="#f2f2f2",V="#e2efda",A="#dae3f3";
  const linhas=[["Frente",r=>"Frente "+r.frente,"#d9d9d9",700],["Fazenda",r=>parN(r.fazenda),G],["Extr. Primário",r=>parN(r.extr_primario),V],["RPM do Motor",r=>parN(r.rpm_colhedora),V],["Velocidade",r=>parVel(r.vel_colhedora),V],["Observação",r=>parN(r.obs_colhedora),V],
    ["RPM Basculhando",r=>parN(r.rpm_basculhando),A],["RPM do Motor",r=>parN(r.rpm_trator),A],["Velocidade",r=>parVel(r.vel_trator),A],["Observação",r=>parN(r.obs_trator),A]];
  linhas.forEach(([lb,fn,bg,wt])=>{c.fillStyle=bg;c.fillRect(x0,y,x1-x0,rh);c.fillStyle="#111";c.textAlign="left";c.font=F(wt||500,15);c.fillText(lb,x0+6,y+rh/2+1);
    recs.forEach((r,i)=>{const v=fn(r);c.textAlign="center";let f=15;c.font=F(wt||500,f);while(c.measureText(v).width>cw-8&&f>9){f--;c.font=F(wt||500,f);}c.fillText(v,xm+cw*i+cw/2,y+rh/2+1);});y+=rh;});
  [["Monitor(a)",parN(recs[0].monitor).toUpperCase()],["Responsável",parN(recs[0].responsavel).toUpperCase()]].forEach(([lb,v])=>{c.fillStyle=G;c.fillRect(x0,y,x1-x0,rh);c.fillStyle="#111";c.textAlign="left";c.font=F(500,15);c.fillText(lb,x0+6,y+rh/2+1);c.textAlign="center";c.fillText(v,(xm+x1)/2,y+rh/2+1);y+=rh;});
  c.strokeStyle="#1b1b1b";c.lineWidth=1.4;c.strokeRect(x0,top,x1-x0,y-top);c.beginPath();for(let i=0,yy=y0;i<=12;i++,yy+=rh){c.moveTo(x0,yy);c.lineTo(x1,yy);}c.moveTo(xm,y0);c.lineTo(xm,y);
  for(let i=1;i<n;i++){c.moveTo(xm+cw*i,y0);c.lineTo(xm+cw*i,y0+rh*10);}c.stroke();c.lineWidth=2.4;c.beginPath();[1,2,6,10].forEach(i=>{c.moveTo(x0,y0+i*rh);c.lineTo(x1,y0+i*rh);});c.stroke();
  parCirc(c,PAR_IMGS.colhedora,72,y0+rh*4,rh*1.85);parCirc(c,PAR_IMGS.trator,72,y0+rh*8,rh*1.85);}
const parBlob=cv=>new Promise(r=>cv.toBlob(r,"image/png"));
async function parGerar(recs){if(document.fonts&&document.fonts.ready)await document.fonts.ready;PAR.gerados=[];const gal=$("#parGaleria");gal.innerHTML="";
  const add=async(tit,nome,desenha,cls)=>{const cv=document.createElement("canvas");desenha(cv);const blob=await parBlob(cv);const i=PAR.gerados.push({nome,blob})-1;
    const d=document.createElement("div");d.className="par-card"+(cls?" "+cls:"");d.innerHTML=`<b>${esc(tit)}</b><div class="actions"><button class="btn ghost small" type="button" data-parcp="${i}">Copiar</button><button class="btn ghost small" type="button" data-parbx="${i}">Baixar</button></div>`;d.insertBefore(cv,d.children[1]);gal.appendChild(d);};
  if(recs.length>1)await add("Imagem única · todas as frentes",`Parametros_${recs[0].data}_${recs[0].turno}_todas.png`,cv=>parDesenharTodas(cv,recs,2.5),"unica");
  for(const r of recs)await add("Frente "+r.frente,`Parametros_F${r.frente}_${r.turno}_${r.data}.png`,cv=>parDesenhar(cv,r,2.5));
  const files=PAR.gerados.map(g=>new File([g.blob],g.nome,{type:"image/png"}));$("#parCompTodas").hidden=!(navigator.canShare&&navigator.canShare({files}));
  $("#parBaixarTodas").textContent=`Baixar todas (${PAR.gerados.length})`;$("#parImgs").hidden=false;}
$("#parGaleria").addEventListener("click",async e=>{const cp=e.target.closest("[data-parcp]"),bx=e.target.closest("[data-parbx]");
  if(bx){const g=PAR.gerados[+bx.dataset.parbx];baixarArquivo(g.blob,g.nome);}
  if(cp){const g=PAR.gerados[+cp.dataset.parcp];try{await navigator.clipboard.write([new ClipboardItem({"image/png":g.blob})]);setMsg("#parMsg","Imagem copiada. Cole no WhatsApp (Ctrl+V).");}catch(err){setMsg("#parMsg","Este navegador não deixou copiar. Use Baixar.",true);}}});
$("#parBaixarTodas").addEventListener("click",()=>PAR.gerados.forEach((g,i)=>setTimeout(()=>baixarArquivo(g.blob,g.nome),i*350)));
$("#parCompTodas").addEventListener("click",async()=>{try{await navigator.share({files:PAR.gerados.map(g=>new File([g.blob],g.nome,{type:"image/png"})),title:"Parâmetros operacionais"});}catch(e){}});
/* histórico */
function parFiltrados(){const fr=$("#parfFrente").value,de=$("#parfDe").value,ate=$("#parfAte").value,q=$("#parfBusca").value.trim().toLowerCase();
  return PAR.lista.filter(x=>(!fr||String(x.frente)===fr)&&(!de||x.data>=de)&&(!ate||x.data<=ate)&&(!q||[x.fazenda,x.monitor,x.responsavel,x.obs_colhedora,x.obs_trator].join(" ").toLowerCase().includes(q)));}
function parHist(){const L=parFiltrados();$("#parHistNota").textContent=`${L.length} registro${L.length===1?"":"s"} no filtro · ${PAR.lista.length} no total`;
  $("#parHist").innerHTML=L.length?`<table><thead><tr><th></th><th>Data</th><th>Turno</th><th>Frente</th><th>Fazenda</th><th class="num">Extr.</th><th class="num">RPM colh.</th><th class="num">Vel. colh.</th><th class="num">RPM basc.</th><th class="num">RPM trator</th><th class="num">Vel. trator</th><th>Monitor(a)</th><th>Responsável</th></tr></thead><tbody>${L.slice(0,400).map(x=>`<tr><td><button class="btn ghost small" data-parab="${x.id}">Abrir turno</button> <button class="btn danger small" data-pardel="${x.id}">Excluir</button></td><td>${parDataBR(x.data)}</td><td>${esc(x.turno)}</td><td>${x.frente}</td><td>${esc(x.fazenda)}</td><td class="num">${parN(x.extr_primario)}</td><td class="num">${parN(x.rpm_colhedora)}</td><td class="num">${parVel(x.vel_colhedora)}</td><td class="num">${parN(x.rpm_basculhando)}</td><td class="num">${parN(x.rpm_trator)}</td><td class="num">${parVel(x.vel_trator)}</td><td>${esc(x.monitor)}</td><td>${esc(x.responsavel)}</td></tr>`).join("")}</tbody></table>${L.length>400?`<p class="hint" style="padding:8px 12px">Mostrando 400 de ${L.length}. Use o filtro ou exporte para ver todos.</p>`:""}`:'<p class="hint" style="padding:12px">Nenhum registro nesse filtro.</p>';}
["#parfFrente","#parfDe","#parfAte","#parfBusca"].forEach(id=>$(id).addEventListener("input",parHist));
$("#parHist").addEventListener("click",async e=>{const ab=e.target.closest("[data-parab]"),dl=e.target.closest("[data-pardel]");
  if(ab){const x=PAR.lista.find(r=>String(r.id)===ab.dataset.parab);if(!x)return;$("#parData").value=x.data;parSetTurno(x.turno);parMontar();window.scrollTo({top:0,behavior:"smooth"});}
  if(dl){if(dl.dataset.arm!=="1"){dl.dataset.arm="1";dl.textContent="Confirmar";setTimeout(()=>{dl.dataset.arm="";dl.textContent="Excluir";},4000);return;}
    try{await rpc("molh_par_excluir",{p_token:token,p_ambiente:OC_AMBIENTE,p_id:+dl.dataset.pardel});await parCarregar();parMontar();}catch(err){setMsg("#parMsg",msgErr(err),true);}}});
$("#parExportar").addEventListener("click",()=>{const L=parFiltrados(),cab=["Data","Frente","Turno","Fazenda","Extr. Primário","RPM Motor Colhedora","Velocidade Colhedora","Observação Colhedora","RPM Basculhando","RPM Motor Trator","Velocidade Trator","Observação Trator","Monitor","Responsável"];
  const q=v=>{v=v===null||v===undefined?"":String(v);return /[";\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v;};
  const linhas=L.map(x=>[parDataBR(x.data),x.frente,x.turno,x.fazenda,parN(x.extr_primario),parN(x.rpm_colhedora),parVel(x.vel_colhedora),x.obs_colhedora,parN(x.rpm_basculhando),parN(x.rpm_trator),parVel(x.vel_trator),x.obs_trator,x.monitor,x.responsavel].map(q).join(";"));
  baixarArquivo(new Blob(["﻿"+[cab.join(";")].concat(linhas).join("\r\n")],{type:"text/csv;charset=utf-8"}),"Parametros_Operacionais.csv");});
function allowed(){'''
R('function allowed(){',JS)
open(p,'w').write(s)
