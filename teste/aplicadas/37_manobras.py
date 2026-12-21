"""Em avaliação (17/12/2026, pedido do usuário; 21/12/2026: frotas em manobra fora da usina, com comboio, caçamba e Brigada). Aba Manobras (menu Frota): pranchas, pipas, brigada, comboios, caçambas e Imaves, separadas por tipo,
com o que cada frota está fazendo. Tudo manual: cadastro das frotas, lançar, alterar e encerrar manobra, parar e liberar frota, histórico.
Banco: supabase/manobras.sql (funções molh_cont_manob_dados e molh_cont_manob_gravar; 'teste' separado do 'oficial').
Operador e administrador gravam; consulta acompanha."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
R('      <button type="button" id="tabTv">','      <button data-v="manobras" id="tabManob"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 17h2M9 17h6M19 17h2v-5l-3-4h-4v9"/><path d="M14 13H3v4"/><circle cx="7" cy="17" r="2"/><circle cx="17" cy="17" r="2"/></svg><span>Manobras</span></button>\n      <button type="button" id="tabTv">')
R('const LY_PAG={','const LY_PAG={manobras:["Frota","Manobras: frotas fora da usina"],')
R('function allowed(){const v=["painel","historico","monit"];','function allowed(){const v=["painel","historico","monit","manobras"];')
R('"usuarios","monit","ocorrencias","parametros","relatorio"].forEach','"usuarios","monit","manobras","ocorrencias","parametros","relatorio"].forEach')
R('"usuarios","monit","ocorrencias"].forEach(x=>$("#v-"+x).hidden=x!==v)','"usuarios","monit","manobras","ocorrencias"].forEach(x=>$("#v-"+x).hidden=x!==v)')
R('if(v==="parametros")parCarregar();\n','if(v==="parametros")parCarregar();if(v==="manobras")mbAbrir();\n')
R('  <section id="v-monit" class="sec" hidden>','''  <section id="v-manobras" class="sec" hidden>
    <div class="mb-top"><div class="mb-tabs" id="mbTabs" role="group" aria-label="Tipo de frota"></div><div class="mb-ac"><div class="mb-ex" id="mbExpW"><button class="btn ghost" type="button" id="mbExp" aria-haspopup="true" aria-expanded="false">Exportar <span aria-hidden="true">▾</span></button><div class="mb-exm" id="mbExpM" role="menu" hidden><button type="button" role="menuitem" data-mbexp="img">Imagem do quadro (PNG)</button><button type="button" role="menuitem" data-mbexp="csv">Planilha (abre no Excel)</button><button type="button" role="menuitem" data-mbexp="txt">Copiar texto para o WhatsApp</button></div></div><button class="btn" type="button" id="mbNova" hidden>Lançar manobra</button></div></div>
    <div class="msg" id="mbMsg" role="status"></div>
    <div id="mbForm" hidden></div>
    <div id="mbCorpo"></div>
    <datalist id="mbLocais"></datalist><datalist id="mbMot"></datalist>
  </section>
  <section id="v-monit" class="sec" hidden>''')
R("</style>\n</head>","""/* Manobras */
#v-manobras .mb-ex{position:relative}#v-manobras .mb-exm{position:absolute;right:0;top:calc(100% + 6px);z-index:30;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:6px;min-width:250px;box-shadow:0 10px 28px rgba(0,0,0,.35);display:grid;gap:2px}#v-manobras .mb-exm button{font:500 14px var(--body);color:var(--fg);background:transparent;border:0;border-radius:7px;padding:10px 12px;text-align:left;cursor:pointer}#v-manobras .mb-exm button:hover,#v-manobras .mb-exm button:focus-visible{background:var(--surface-2)}
#v-manobras .mb-top{display:flex;gap:10px;align-items:center;flex-wrap:wrap;justify-content:space-between}#v-manobras .mb-ac{display:flex;gap:8px;flex-wrap:wrap}
#v-manobras .mb-tabs{display:flex;gap:4px;background:var(--surface-2);border-radius:10px;padding:4px;max-width:100%;overflow-x:auto}#v-manobras .mb-tabs button{font:600 14px var(--body);color:var(--muted);background:transparent;border:0;border-radius:8px;padding:8px 13px;cursor:pointer;white-space:nowrap}#v-manobras .mb-tabs button[aria-pressed=true]{background:#0b2a4a;color:#fff;box-shadow:inset 0 0 0 1px #8eaac6}#v-manobras .mb-tabs i{font-style:normal;font-size:12px;opacity:.75;margin-left:6px}
#v-manobras #mbForm,#v-manobras #mbMsg,#v-manobras #mbCadF{scroll-margin-top:78px}#v-manobras #mbMsg:empty{display:none}#v-manobras #mbTb td{padding-left:10px;padding-right:10px}#v-manobras #mbMsg.err{color:var(--late)}
#v-manobras .mb-kp{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:18px}#v-manobras .mb-kp div{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:11px 15px;display:flex;align-items:center;gap:11px}#v-manobras .mb-kp b{font:700 32px/1 var(--display)}#v-manobras .mb-kp span{font-size:14px;color:var(--muted)}#v-manobras .mb-pt{width:11px;height:11px;border-radius:50%;flex:none;display:inline-block}
#v-manobras .mb-sh{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin:0 0 10px}#v-manobras .mb-sh h3{font:700 22px/1.1 var(--display);margin:0;color:var(--fg);text-transform:none;letter-spacing:0}#v-manobras .mb-sh span{font-size:14px;color:var(--muted)}
#v-manobras .mb-gr{display:grid;grid-template-columns:repeat(auto-fill,minmax(268px,1fr));gap:12px;margin-bottom:22px}
#v-manobras .mb-cd{background:var(--surface);border:1px solid var(--line);border-left-width:5px;border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;gap:7px;min-width:0;overflow-wrap:anywhere}#v-manobras .mb-cd .a{display:flex;align-items:center;gap:8px;flex-wrap:wrap}#v-manobras .mb-cd .a b{font:700 24px/1 var(--display)}#v-manobras .mb-cd .a small{font-size:13px;color:var(--muted)}
#v-manobras .mb-tg{margin-left:auto;font-size:12.5px;font-weight:700;border-radius:20px;padding:4px 10px;white-space:nowrap;color:var(--fg)}#v-manobras .mb-man{border-left-color:var(--water)}#v-manobras .mb-man .mb-tg{background:var(--water-soft)}#v-manobras .mb-dis{border-left-color:var(--ok)}#v-manobras .mb-dis .mb-tg{background:var(--ok-soft)}#v-manobras .mb-ofi{border-left-color:var(--late)}#v-manobras .mb-ofi .mb-tg{background:var(--late-soft)}
#v-manobras .mb-ob{font-size:16px;font-weight:600;line-height:1.25}#v-manobras .mb-rt{font-size:14.5px}#v-manobras .mb-rt em{font-style:normal;color:var(--water);font-weight:700;padding:0 3px}#v-manobras .mb-in{font-size:13.5px;color:var(--muted);line-height:1.4}#v-manobras .mb-bt{display:flex;gap:7px;flex-wrap:wrap;margin-top:auto;padding-top:4px}
#v-manobras .mb-bx{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin-bottom:18px;display:grid;gap:15px}#v-manobras .mb-bx .mb-sh{margin:0}#v-manobras .mb-cp{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:13px}#v-manobras .mb-lb{font-size:13px;font-weight:500;color:var(--muted);margin-bottom:6px}
#v-manobras .mb-ch{display:flex;gap:7px;flex-wrap:wrap}#v-manobras .mb-ch button{font:500 14px var(--body);border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:20px;padding:8px 14px;cursor:pointer}#v-manobras .mb-ch button[aria-pressed=true]{background:#0b2a4a;border-color:#8eaac6;color:#fff;font-weight:600}
#v-manobras .mb-2{display:grid;grid-template-columns:330px minmax(0,1fr);gap:16px;align-items:start}#v-manobras .mb-2 .mb-cp{grid-template-columns:1fr}#v-manobras .mb-fl{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin-bottom:12px}#v-manobras .mb-fl label{flex:0 1 190px}#v-manobras td.wr{white-space:normal;min-width:150px}#v-manobras td .btn{margin:2px 0 2px 5px}
#v-manobras .mb-kl{display:flex;gap:6px 20px;flex-wrap:wrap;align-items:center;font-size:14px;color:var(--muted);margin:2px 0 14px}#v-manobras .mb-kl b{font:700 18px var(--display);color:var(--fg);margin-left:6px}#v-manobras .mb-kl .mb-pt{width:9px;height:9px;vertical-align:1px}#v-manobras .mb-kh{margin-left:auto}
#v-manobras .mb-cols{columns:400px;column-gap:14px}#v-manobras .mb-g{break-inside:avoid;background:var(--surface);border:1px solid var(--line);border-radius:10px;overflow:hidden;margin-bottom:14px;display:inline-block;width:100%}
#v-manobras .mb-gh{display:flex;align-items:baseline;gap:10px;padding:8px 12px;background:var(--surface-2);border-left:4px solid #8eaac6}#v-manobras .mb-gh b{font:700 17px var(--display);color:var(--fg)}#v-manobras .mb-gh span{font-size:12.5px;color:var(--muted)}
#v-manobras .mb-r{display:flex;align-items:center;gap:10px;padding:5px 10px 5px 12px;min-height:36px;border-top:1px solid var(--line);font-size:14px}#v-manobras .mb-r:nth-child(odd){background:color-mix(in srgb,var(--surface-2) 45%,transparent)}
#v-manobras .mb-gm .mb-gh{border-left-color:var(--water);background:var(--water-soft)}#v-manobras .mb-tp{flex:none;font-size:11.5px;font-weight:700;letter-spacing:.02em;color:var(--muted);border:1px solid var(--line);border-radius:12px;padding:1px 8px}
#v-manobras .mb-r .mb-pt{width:9px;height:9px}#v-manobras .mb-man .mb-pt{background:var(--water)}#v-manobras .mb-dis .mb-pt{background:var(--ok)}#v-manobras .mb-ofi .mb-pt{background:var(--late)}
#v-manobras .mb-r .n{font:700 16px var(--display);min-width:50px}#v-manobras .mb-r .t{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--muted)}#v-manobras .mb-man .t,#v-manobras .mb-ofi .t{color:var(--fg);white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;line-height:1.35}#v-manobras .mb-r .t strong{font-weight:600}
#v-manobras .mb-r .bt{display:flex;gap:5px;flex:none}#v-manobras .mb-r .bt .btn{padding:3px 9px;font-size:12.5px}
@media (max-width:760px){#v-manobras .mb-cols{columns:1}#v-manobras .mb-kh{margin-left:0}#v-manobras .mb-man,#v-manobras .mb-ofi{flex-wrap:wrap}#v-manobras .mb-man .t,#v-manobras .mb-ofi .t{flex-basis:calc(100% - 80px);-webkit-line-clamp:3}#v-manobras .mb-man .bt,#v-manobras .mb-ofi .bt{margin-left:auto}}
@media (max-width:980px){#v-manobras .mb-2{grid-template-columns:1fr}}@media (max-width:760px){#v-manobras .mb-kp{grid-template-columns:1fr 1fr;gap:8px}#v-manobras .mb-kp div{padding:10px 12px}#v-manobras .mb-gr{grid-template-columns:1fr}#v-manobras .mb-ac{width:100%}#v-manobras .mb-ac .btn{flex:1}#v-manobras .mb-bx{padding:15px}}
</style>
</head>""")
JS=r'''/* ---------- manobras: prancha, pipa e Imave ---------- */
Object.assign(ERROS,{MANOB_DADOS:"Preencha os campos obrigatórios.",MANOB_REPETIDA:"Já existe uma frota cadastrada com esse número.",MANOB_NAO_ACHADA:"Esse registro não existe mais. A tela foi atualizada.",MANOB_OCUPADA:"A frota não está disponível: já tem manobra aberta, está em manutenção ou fora de uso.",MANOB_TEM_HISTORICO:"Essa frota já tem manobras no histórico. Use Tirar de uso para ela sair do quadro sem perder o histórico.",MANOB_JA_ENCERRADA:"Essa manobra já foi encerrada.",MANOB_HORA:"O encerramento não pode ser antes da saída.",MANOB_FUTURO:"O horário informado está no futuro."});
const MB_T={prancha:"Prancha",pipa:"Pipa",comboio:"Comboio",cacamba:"Caçamba",imave:"Imave"};
const MB_S={prancha:"Prancha",pipa:"Pipa",brigada:"Brigada",comboio:"Comboio",cacamba:"Caçamba",imave:"Imave"},mbSec=f=>f.tipo==="pipa"&&f.posto?"brigada":f.tipo,mbTipoDe=k=>k==="brigada"?"pipa":k;
const MB_AT={prancha:["Levar máquina","Buscar máquina","Levar implemento","Socorro","Outro"],pipa:["Molhar estrada","Apoio na frente","Combate a incêndio","Levar água","Abastecer","Outro"],comboio:["Abastecer frente","Abastecer máquina","Buscar combustível","Outro"],cacamba:["Levar material","Levar cascalho","Retirar entulho","Outro"]};MB_AT.imave=MB_AT.prancha;
const MB={aba:"todos",frotas:[],manobras:[],ok:false,form:null,cad:null,dias:30,fT:"",fF:"",salvando:false};
const mbAberta=f=>MB.manobras.find(m=>m.frota_id===f.id&&!m.encerrada_em),mbSt=f=>!f.em_uso?"fora":mbAberta(f)?"man":f.situacao==="manutencao"?"ofi":"dis";
const mbObra=m=>m.atividade==="Outro"?(m.carga||"Outro"):m.atividade+(m.carga?": "+m.carga:""),mbQd=t=>whenLabel(new Date(t)).replace("hoje às ",""),mbHa=t=>fmtDur((Date.now()-new Date(t))/6e4);
const mbFr=f=>MB_T[f.tipo]+" "+f.numero,mbPl=(n,a,b)=>n+" "+(n===1?a:b);
function mbAbrir(){$("#mbNova").hidden=!canReg();mbRender();mbCarregar();}
async function mbCarregar(){if(!token)return;try{const r=await rpc("molh_cont_manob_dados",{p_token:token,p_ambiente:OC_AMBIENTE,p_dias:MB.dias});MB.frotas=r.frotas;MB.manobras=r.manobras;MB.ok=true;if($("#mbMsg").classList.contains("err")&&MB.errRede){MB.errRede=false;setMsg("#mbMsg","");}mbLista();}
  catch(e){MB.errRede=true;setMsg("#mbMsg",msgErr(e),true);if(!MB.ok)$("#mbCorpo").innerHTML="";}}
setInterval(()=>{if(perfil&&!document.hidden&&!$("#v-manobras").hidden&&!MB.salvando)mbCarregar();},30000);
async function mbGravar(acao,p,ok){if(MB.salvando)return false;MB.salvando=true;let foi=false;
  try{await rpc("molh_cont_manob_gravar",{p_token:token,p_ambiente:OC_AMBIENTE,p_acao:acao,p});foi=true;setMsg("#mbMsg",ok);}catch(e){MB.errRede=false;setMsg("#mbMsg",msgErr(e),true);$("#mbMsg").scrollIntoView({block:"nearest"});}
  MB.salvando=false;if(foi){MB.form=null;MB.cad=null;mbRender();}await mbCarregar();return foi;}
function mbRender(){mbTabs();mbForm();const c=$("#mbCorpo");
  if(MB.aba==="cadastro"){c.innerHTML=`<div class="${canReg()?"mb-2":""}"><div id="mbCadF"></div><div class="tablebox"><table><thead><tr><th>Frota</th><th>Tipo</th><th>Modelo</th><th>Motorista padrão</th><th>Brigada</th><th>Observação</th><th>Situação</th><th></th></tr></thead><tbody id="mbTb"></tbody></table></div></div>`;mbCadForm();}
  else if(MB.aba==="historico"){c.innerHTML=`<div class="mb-fl"><label>Período<select id="mbDias">${[[7,"Últimos 7 dias"],[30,"Últimos 30 dias"],[90,"Últimos 90 dias"],[365,"Último ano"]].map(([v,t])=>`<option value="${v}"${v===MB.dias?" selected":""}>${t}</option>`).join("")}</select></label><label>Tipo<select id="mbFT"><option value="">Todos</option>${Object.entries(MB_T).map(([k,t])=>`<option value="${k}"${k===MB.fT?" selected":""}>${t}</option>`).join("")}</select></label><label>Frota<input id="mbFF" value="${esc(MB.fF)}" placeholder="Número"></label><button class="btn ghost" type="button" id="mbCsv">Baixar planilha (CSV)</button></div><div class="tablebox"><table><thead><tr><th>Frota</th><th>O que fez</th><th>Origem</th><th>Destino</th><th>Motorista</th><th>Saída</th><th>Encerrada</th><th>Duração</th><th></th></tr></thead><tbody id="mbTb"></tbody></table></div>`;}
  else c.innerHTML='<div id="mbQuadro"></div>';
  mbLista();}
function mbTabs(){const n=t=>MB.frotas.filter(f=>f.em_uso&&(!t||mbSec(f)===t)).length;
  $("#mbTabs").innerHTML=[["todos","Todos",n()],...Object.keys(MB_S).filter(k=>k!=="imave"||n(k)||MB.aba===k).map(k=>[k,MB_S[k],n(k)]),["historico","Histórico"],["cadastro","Cadastro"]].map(([k,t,q])=>`<button type="button" data-mbaba="${k}" aria-pressed="${MB.aba===k}">${t}${q!=null&&MB.ok?`<i>${q}</i>`:""}</button>`).join("");
  $("#mbExpW").hidden=MB.aba==="historico"||MB.aba==="cadastro";mbExpMenu(false);}
const mbConta=L=>{const n=k=>L.filter(f=>mbSt(f)===k).length;return{man:n("man"),dis:n("dis"),ofi:n("ofi")};};
const mbResumo=L=>{const n=mbConta(L),r=[];if(n.man)r.push(n.man+" em manobra");if(n.dis)r.push(mbPl(n.dis,"disponível","disponíveis"));if(n.ofi)r.push(n.ofi+" em manutenção");return r.join(", ");};
const mbTipos=()=>MB_S[MB.aba]?[MB.aba]:Object.keys(MB_S).filter(k=>k!=="imave"||mbDoTipo(k).length),mbOrd={man:0,dis:1,ofi:2};
const mbDoTipo=t=>MB.frotas.filter(f=>f.em_uso&&mbSec(f)===t).sort((a,b)=>mbOrd[mbSt(a)]-mbOrd[mbSt(b)]||a.numero.localeCompare(b.numero,"pt-BR",{numeric:true}));
const mbGrupos=()=>{const T=mbTipos(),man=T.flatMap(t=>mbDoTipo(t).filter(f=>mbSt(f)==="man")).sort((a,b)=>new Date(mbAberta(a).saida)-new Date(mbAberta(b).saida));
  return[{k:"manobra",t:"Em manobra",L:man},...T.map(t=>{const A=mbDoTipo(t);return{k:t,t:MB_S[t],L:A.filter(f=>mbSt(f)!=="man"),tem:A.length};})];};
const mbHojeN=T=>{const h=new Date().toDateString();return MB.manobras.filter(m=>{const f=byId(MB.frotas,m.frota_id);return m.encerrada_em&&f&&T.includes(mbSec(f))&&new Date(m.encerrada_em).toDateString()===h;}).length;};
function mbLinhas(f){const st=mbSt(f),m=mbAberta(f);
  if(st==="man")return{tag:"Em manobra",ob:mbObra(m),de:m.origem,para:m.destino,inf:[m.motorista?"Motorista "+m.motorista:"",(m.motorista?"desde ":"Desde ")+mbQd(m.saida)+", há "+mbHa(m.saida)].filter(Boolean).join(" · "),obs:[f.posto?"Brigada: "+f.posto:"",m.obs,m.pedido_por?"Pedido por "+m.pedido_por:""].filter(Boolean).join(" · ")};
  if(st==="ofi")return{tag:"Manutenção",ob:f.motivo||"Motivo não informado",inf:"Parada desde "+mbQd(f.desde)+", há "+mbHa(f.desde),obs:""};
  const u=MB.manobras.find(x=>x.frota_id===f.id&&x.encerrada_em);if(f.posto)return{tag:"No posto",ob:f.posto,inf:"Brigada · desde "+mbQd(f.desde),obs:u?"Última: "+mbObra(u)+(u.motorista?", "+u.motorista:""):""};
  return{tag:"Disponível",ob:"",inf:f.local?"Local: "+f.local+", desde "+mbQd(f.desde):"Local não informado",obs:u?"Última: "+mbObra(u)+(u.motorista?", "+u.motorista:""):""};}
function mbLista(){mbTabs();const reg=canReg();
  const loc=new Set(["Base","Usina","Oficina","Frente 1","Frente 2","Frente 3","Frente 5","Frente 6"]),mot=new Set();MB.manobras.forEach(m=>{[m.origem,m.destino].forEach(x=>x&&loc.add(x));if(m.motorista)mot.add(m.motorista);});MB.frotas.forEach(f=>f.motorista&&mot.add(f.motorista));
  const op=s=>[...s].sort((a,b)=>a.localeCompare(b,"pt-BR",{numeric:true})).map(x=>`<option value="${esc(x)}">`).join("");$("#mbLocais").innerHTML=op(loc);$("#mbMot").innerHTML=op(mot);
  const q=$("#mbQuadro"),tb=$("#mbTb");
  if(!MB.ok){if(q)q.innerHTML='<p class="note">Carregando…</p>';return;}
  if(q){const T=mbTipos(),todas=MB.frotas.filter(f=>f.em_uso&&T.includes(mbSec(f))),n=mbConta(todas),h=mbHojeN(T);
    const bt=(a,id,t,g)=>`<button class="btn small${g?" ghost":""}" type="button" data-mb="${a}" data-id="${id}">${t}</button>`;
    q.innerHTML=`<div class="mb-kl">${[[n.man,"em manobra","var(--water)"],[n.dis,n.dis===1?"disponível":"disponíveis","var(--ok)"],[n.ofi,"em manutenção","var(--late)"]].map(([v,t,c])=>`<span><i class="mb-pt" style="background:${c}"></i><b>${v}</b> ${t}</span>`).join("")}<span class="mb-kh">${h} ${h===1?"manobra encerrada hoje":"manobras encerradas hoje"}</span></div><div class="mb-cols">`+
    mbGrupos().map(g=>{const L=g.L,t=g.k;return `<div class="mb-g${t==="manobra"?" mb-gm":""}"><div class="mb-gh"><b>${g.t}</b><span>${L.length?mbResumo(L):""}</span></div>`+(L.length?L.map(f=>{const st=mbSt(f),x=mbLinhas(f),m=mbAberta(f);
      const tx=st==="man"?`<strong>${esc(x.ob)}</strong> ${x.de?esc(x.de)+" ":""}→ ${esc(x.para)} · há ${mbHa(m.saida)}`:st==="ofi"?`<strong>Manutenção:</strong> ${esc(x.ob)} · há ${mbHa(f.desde)}`:esc(f.posto||f.local||"Disponível");
      const tip=[mbFr(f)+(f.modelo?" ("+f.modelo+")":""),x.tag,x.ob,x.para?(x.de?x.de+" ":"")+"→ "+x.para:"",x.inf,x.obs].filter(Boolean).join("\n");
      return `<div class="mb-r mb-${st}" title="${esc(tip)}"><i class="mb-pt"></i><b class="n">${esc(f.numero)}</b>${t==="manobra"?`<span class="mb-tp">${MB_S[mbSec(f)]}</span>`:""}<span class="t">${tx}</span>${reg?`<span class="bt">${st==="man"?bt("encerrar",m.id,"Encerrar")+bt("alterar",m.id,"Alterar",1):st==="dis"?bt("lancar",f.id,"Lançar")+bt("parar",f.id,"Parar",1):bt("liberar",f.id,"Liberar")}</span>`:""}</div>`;}).join(""):`<div class="mb-r"><span class="t note">${t==="manobra"?"Nenhuma frota em manobra agora.":g.tem?"Todas em manobra.":"Nada cadastrado."}${reg&&t!=="manobra"&&!g.tem?` <button class="btn small ghost" type="button" data-mbcad="${mbTipoDe(t)}">Cadastrar</button>`:""}</span></div>`)+`</div>`;}).join("")+`</div>`;}
  if(tb&&MB.aba==="cadastro"){const N={man:["Em manobra","var(--water)"],dis:["Disponível","var(--ok)"],ofi:["Manutenção","var(--late)"],fora:["Fora de uso","var(--muted)"]},ot=Object.keys(MB_T);
    tb.innerHTML=[...MB.frotas].sort((a,b)=>ot.indexOf(a.tipo)-ot.indexOf(b.tipo)||a.numero.localeCompare(b.numero,"pt-BR",{numeric:true})).map(f=>{const s=N[mbSt(f)];return `<tr><td><b>${esc(f.numero)}</b></td><td>${MB_T[f.tipo]}</td><td>${esc(f.modelo||"—")}</td><td>${esc(f.motorista||"—")}</td><td>${esc(f.posto||"—")}</td><td class="wr">${esc(f.obs||"—")}</td><td><i class="mb-pt" style="background:${s[1]};margin-right:7px"></i>${s[0]}</td><td style="text-align:right">${reg?`<button class="btn small ghost" type="button" data-mb="editar" data-id="${f.id}">Editar</button>`:""}</td></tr>`;}).join("")||'<tr><td colspan="8">Nenhuma frota cadastrada.</td></tr>';}
  if(tb&&MB.aba==="historico"){tb.innerHTML=mbHist().map(m=>{const f=byId(MB.frotas,m.frota_id);return `<tr><td><b>${esc(f.numero)}</b> ${MB_T[f.tipo]}</td><td class="wr">${esc(mbObra(m))}${m.obs||m.pedido_por?`<br><span class="note">${esc([m.obs,m.pedido_por?"Pedido por "+m.pedido_por:""].filter(Boolean).join(" · "))}</span>`:""}</td><td>${esc(m.origem||"—")}</td><td>${esc(m.destino)}</td><td>${esc(m.motorista||"—")}</td><td>${fmtDH(new Date(m.saida))}</td><td>${m.encerrada_em?fmtDH(new Date(m.encerrada_em)):"Em andamento"}</td><td>${fmtDur((new Date(m.encerrada_em||Date.now())-new Date(m.saida))/6e4)}</td><td style="text-align:right">${reg?`<button class="btn small ghost" type="button" data-mb="alterar" data-id="${m.id}">Alterar</button>`:""}${canAdmin()?`<button class="btn small danger" type="button" data-mb="excluir" data-id="${m.id}">Excluir</button>`:""}</td></tr>`;}).join("")||'<tr><td colspan="9">Nenhuma manobra no período.</td></tr>';}}
const mbHist=()=>MB.manobras.filter(m=>{const f=byId(MB.frotas,m.frota_id);return f&&(!MB.fT||f.tipo===MB.fT)&&(!MB.fF||f.numero.toUpperCase().includes(MB.fF.trim().toUpperCase()))&&new Date(m.saida)>=Date.now()-MB.dias*864e5;});
/* formulários: lançar/alterar, encerrar e parar */
const mbChips=(nome,L,sel)=>`<div class="mb-ch">${L.map(([v,t])=>`<button type="button" data-mbch="${nome}" data-val="${esc(v)}" aria-pressed="${String(v)===String(sel)}">${esc(t)}</button>`).join("")}</div>`;
const mbCampo=(k,t,v,x)=>`<label>${t}<input data-mbf="${k}" value="${esc(v||"")}" maxlength="200" ${x||""}></label>`;
const mbAcoes=t=>`<div class="actions"><button class="btn" type="button" data-mbok>${t}</button><button class="btn ghost" type="button" data-mbcancela>Cancelar</button></div>`;
function mbForm(){const b=$("#mbForm"),F=MB.form;b.hidden=!F;if(!F){b.innerHTML="";return;}const v=F.v,f=byId(MB.frotas,F.frota);
  if(F.k==="encerrar"){b.innerHTML=`<div class="mb-bx"><div class="mb-sh"><h3>Encerrar manobra: ${esc(mbFr(f))}</h3><span>${esc(F.ob)}</span></div><div class="mb-cp">${mbCampo("quando","Encerrada em",v.quando,'type="datetime-local"')}${mbCampo("local","Onde a frota ficou",v.local,'list="mbLocais"')}</div>${mbAcoes("Encerrar manobra")}</div>`;return;}
  if(F.k==="parar"){b.innerHTML=`<div class="mb-bx"><div class="mb-sh"><h3>Parar para manutenção: ${esc(mbFr(f))}</h3></div><div class="mb-cp">${mbCampo("motivo","Motivo",v.motivo,'placeholder="Ex.: preventiva"')}${mbCampo("quando","Parada desde",v.quando,'type="datetime-local"')}</div>${mbAcoes("Salvar")}</div>`;return;}
  const alt=F.k==="alterar",L=MB.frotas.filter(x=>x.tipo===F.tipo&&mbSt(x)==="dis").sort((a,b)=>a.numero.localeCompare(b.numero,"pt-BR",{numeric:true})),outro=v.atividade==="Outro";
  b.innerHTML=`<div class="mb-bx"><div class="mb-sh"><h3>${alt?"Alterar manobra: "+esc(mbFr(f)):"Lançar manobra"}</h3></div>${alt?"":`<div><div class="mb-lb">Tipo</div>${mbChips("tipo",Object.entries(MB_T),F.tipo)}</div><div><div class="mb-lb">Frota (só aparecem as disponíveis)</div>${L.length?mbChips("frota",L.map(x=>[x.id,x.numero]),F.frota):`<span class="note">Nenhuma ${MB_T[F.tipo]} disponível.</span>`}</div>`}
    <div><div class="mb-lb">O que vai fazer</div>${mbChips("atividade",[...new Set([...MB_AT[F.tipo],...(v.atividade?[v.atividade]:[])])].map(x=>[x,x]),v.atividade)}</div>
    <div class="mb-cp">${mbCampo("carga",outro?"O que é":F.tipo==="pipa"?"Detalhe (opcional)":"Máquina ou carga",v.carga,F.tipo==="pipa"||outro?"":'placeholder="Ex.: 62515"')}${mbCampo("origem","Origem (opcional)",v.origem,'list="mbLocais"')}${mbCampo("destino","Destino",v.destino,'list="mbLocais"')}${mbCampo("motorista","Motorista (opcional)",v.motorista,'list="mbMot"')}${mbCampo("quando","Saída",v.quando,'type="datetime-local"')}${mbCampo("pedido_por","Quem pediu (opcional)",v.pedido_por)}${mbCampo("obs","Observação (opcional)",v.obs)}</div>${mbAcoes(alt?"Salvar alteração":"Salvar manobra")}</div>`;}
function mbNova(fid){const f=fid?byId(MB.frotas,fid):null;MB.form={k:"lancar",tipo:f?f.tipo:MB_S[MB.aba]?mbTipoDe(MB.aba):"prancha",frota:f?f.id:null,v:{quando:toLocalInput(new Date())}};if(f)mbPadrao(f);mbForm();mbVai();}
function mbPadrao(f){const v=MB.form.v,a=MB.form.pd||{};if(!v.motorista||v.motorista===a.m)v.motorista=f.motorista||"";if(!v.origem||v.origem===a.o)v.origem=f.local||"";MB.form.pd={m:v.motorista,o:v.origem};}
const mbVai=()=>$("#mbForm").scrollIntoView({block:"start",behavior:"smooth"});
function mbCadForm(){const b=$("#mbCadF");if(!b)return;if(!canReg()){b.innerHTML="";return;}const c=MB.cad=MB.cad||{tipo:"prancha"},f=c.id?byId(MB.frotas,c.id):null;
  b.innerHTML=`<div class="mb-bx"><div class="mb-sh"><h3>${f?"Editar "+esc(mbFr(f)):"Cadastrar frota"}</h3></div><div><div class="mb-lb">Tipo</div>${mbChips("cadtipo",Object.entries(MB_T),c.tipo)}</div><div class="mb-cp">${mbCampo("numero","Número da frota",c.numero)}${mbCampo("modelo","Modelo (opcional)",c.modelo)}${mbCampo("motorista","Motorista padrão (opcional)",c.motorista,'list="mbMot"')}${c.tipo==="pipa"?mbCampo("posto","Posto da brigada (opcional)",c.posto,'placeholder="Ex.: Apoio KM 90"'):""}${mbCampo("obs","Observação (opcional)",c.obs)}</div><div class="actions"><button class="btn" type="button" data-mbcadok>${f?"Salvar":"Cadastrar"}</button>${f?`<button class="btn ghost" type="button" data-mbcadcancela>Cancelar</button><button class="btn ghost" type="button" data-mb="uso" data-id="${f.id}">${f.em_uso?"Tirar de uso":"Voltar ao uso"}</button><button class="btn danger" type="button" data-mb="frotaexcluir" data-id="${f.id}">Excluir</button>`:""}</div></div>`;}
$("#mbNova").addEventListener("click",()=>mbNova());
$("#v-manobras").addEventListener("input",e=>{const k=e.target.dataset.mbf;if(k){if(e.target.closest("#mbCadF"))MB.cad[k]=e.target.value;else if(MB.form)MB.form.v[k]=e.target.value;}if(e.target.id==="mbFF"){MB.fF=e.target.value;mbLista();}});
$("#v-manobras").addEventListener("change",e=>{if(e.target.id==="mbDias"){MB.dias=+e.target.value;mbCarregar();}if(e.target.id==="mbFT"){MB.fT=e.target.value;mbLista();}});
$("#v-manobras").addEventListener("click",async e=>{const b=e.target.closest("button");if(!b)return;const d=b.dataset,id=+d.id;
  if(d.mbaba){MB.aba=d.mbaba;MB.form=null;MB.cad=null;setMsg("#mbMsg","");mbRender();return;}
  if(d.mbcad){MB.aba="cadastro";MB.form=null;MB.cad={tipo:d.mbcad};mbRender();return;}
  if(d.mbch){if(d.mbch==="cadtipo"){MB.cad.tipo=d.val;mbCadForm();return;}const F=MB.form;if(d.mbch==="tipo"){F.tipo=d.val;F.frota=null;F.v.atividade="";}if(d.mbch==="frota"){F.frota=+d.val;mbPadrao(byId(MB.frotas,F.frota));}if(d.mbch==="atividade")F.v.atividade=d.val;mbForm();const n=[...document.querySelectorAll("#mbForm [data-mbch]")].find(x=>x.dataset.mbch===d.mbch&&x.dataset.val===d.val);if(n)n.focus();return;}
  if("mbcancela" in d){MB.form=null;setMsg("#mbMsg","");mbForm();return;}
  if("mbcadcancela" in d){MB.cad=null;mbCadForm();return;}
  if("mbcadok" in d){const c=MB.cad;if(!(c.numero||"").trim()){setMsg("#mbMsg","Informe o número da frota.",true);return;}const novo=!c.id,t=c.tipo;if(await mbGravar("frota_salvar",{...c},novo?`${MB_T[t]} ${c.numero.trim()} cadastrada.`:"Cadastro salvo.")&&novo){MB.cad={tipo:t};mbCadForm();}return;}
  if("mbok" in d){const F=MB.form,v={...F.v};if(!v.quando){setMsg("#mbMsg","Informe o horário.",true);return;}v.quando=new Date(v.quando).toISOString();
    if(F.k==="lancar"&&!F.frota){setMsg("#mbMsg","Escolha a frota.",true);return;}
    if(F.k==="lancar"||F.k==="alterar"){if(!v.atividade){setMsg("#mbMsg","Escolha o que a frota vai fazer.",true);return;}if(v.atividade==="Outro"&&!(v.carga||"").trim()){setMsg("#mbMsg","Escreva o que a frota vai fazer.",true);return;}if(!(v.destino||"").trim()){setMsg("#mbMsg","Informe o destino.",true);return;}}
    if(F.k==="parar"&&!(v.motivo||"").trim()){setMsg("#mbMsg","Informe o motivo.",true);return;}
    b.disabled=true;const nm=mbFr(byId(MB.frotas,F.frota));const ok=await mbGravar(F.k,{...v,id:F.id,frota_id:F.frota},{lancar:`Manobra da ${nm} lançada.`,alterar:"Manobra alterada.",encerrar:`${nm} disponível.`,parar:`${nm} em manutenção.`}[F.k]);if(!ok)b.disabled=false;return;}
  if(b.id==="mbCsv"){const q=v=>{v=v==null?"":String(v);if(/^[=+\-@]/.test(v))v="'"+v;return /[";\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v;},L=[["Frota","Tipo","O que fez","Máquina ou carga","Origem","Destino","Motorista","Saída","Encerrada","Duração (min)","Pedido por","Observação","Lançado por","Encerrado por"],...mbHist().map(m=>{const f=byId(MB.frotas,m.frota_id),dt=t=>t?new Date(t).toLocaleString("pt-BR").replace(",",""):"";return[f.numero,MB_T[f.tipo],m.atividade,m.carga,m.origem,m.destino,m.motorista,dt(m.saida),dt(m.encerrada_em),m.encerrada_em?Math.round((new Date(m.encerrada_em)-new Date(m.saida))/6e4):"",m.pedido_por,m.obs,m.lancado_por,m.encerrado_por];})];baixarArquivo(new Blob(["\ufeff"+L.map(l=>l.map(q).join(";")).join("\r\n")],{type:"text/csv;charset=utf-8"}),"Manobras.csv");return;}
  if(b.id==="mbExp"){mbExpMenu($("#mbExpM").hidden);return;}
  if(d.mbexp){mbExpMenu(false);if(d.mbexp==="img")mbImagem();if(d.mbexp==="csv")mbPlanilha();if(d.mbexp==="txt")mbTexto();return;}
  const m=byId(MB.manobras,id);
  if(d.mb==="lancar")mbNova(id);
  if(d.mb==="parar"){MB.form={k:"parar",id,frota:id,v:{quando:toLocalInput(new Date())}};mbForm();mbVai();}
  if(d.mb==="encerrar"&&m){MB.form={k:"encerrar",id,frota:m.frota_id,ob:mbObra(m),v:{quando:toLocalInput(new Date()),local:m.destino}};mbForm();mbVai();}
  if(d.mb==="alterar"&&m){const f=byId(MB.frotas,m.frota_id);MB.form={k:"alterar",id,frota:f.id,tipo:f.tipo,v:{atividade:m.atividade,carga:m.carga,origem:m.origem,destino:m.destino,motorista:m.motorista,pedido_por:m.pedido_por,obs:m.obs,quando:toLocalInput(new Date(m.saida))}};mbForm();mbVai();}
  if(d.mb==="liberar"){const f=byId(MB.frotas,id);if(confirm(`Liberar a ${mbFr(f)}? Ela volta a ficar disponível.`))mbGravar("liberar",{id},`${mbFr(f)} disponível.`);}
  if(d.mb==="excluir"&&m&&confirm("Excluir esta manobra do histórico? Não dá para desfazer."))mbGravar("excluir",{id},"Manobra excluída.");
  if(d.mb==="editar"){const f=byId(MB.frotas,id);MB.cad={id,tipo:f.tipo,numero:f.numero,modelo:f.modelo||"",motorista:f.motorista||"",posto:f.posto||"",obs:f.obs||""};mbCadForm();$("#mbCadF").scrollIntoView({block:"nearest"});}
  if(d.mb==="uso")mbGravar("frota_uso",{id},"Cadastro salvo.");
  if(d.mb==="frotaexcluir"){const f=byId(MB.frotas,id);if(confirm(`Excluir a ${mbFr(f)} do cadastro? Não dá para desfazer.`))mbGravar("frota_excluir",{id},"Frota excluída.");}});
/* exportar o quadro: imagem, planilha e texto */
function mbExpMenu(on){const m=$("#mbExpM");if(!m)return;m.hidden=!on;$("#mbExp").setAttribute("aria-expanded",String(on));if(on)m.querySelector("button").focus();}
document.addEventListener("click",e=>{if(!e.target.closest("#mbExpW"))mbExpMenu(false);});
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&$("#mbExpM")&&!$("#mbExpM").hidden){mbExpMenu(false);$("#mbExp").focus();}});
const mbNomeArq=x=>"Manobras"+(MB_S[MB.aba]?" "+MB_S[MB.aba]:"")+" "+toLocalInput(new Date()).slice(0,16).replace("T"," ").replace(":","h")+x;
function mbPlanilha(){if(!MB.ok)return;const q=v=>{v=v==null?"":String(v);if(/^[=+\-@]/.test(v))v="'"+v;return /[";\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v;},dt=t=>t?new Date(t).toLocaleString("pt-BR").replace(",",""):"";
  const L=[["Grupo","Frota","Modelo","Situação","O que está fazendo","Origem","Destino","Motorista","Desde","Há quanto tempo","Posto da brigada","Local","Quem pediu","Observação"]];
  mbGrupos().forEach(g=>g.L.forEach(f=>{const st=mbSt(f),m=mbAberta(f),x=mbLinhas(f),ds=st==="man"?m.saida:f.desde;
    L.push([MB_S[mbSec(f)],f.numero,f.modelo,x.tag,st==="man"?mbObra(m):st==="ofi"?f.motivo:"",st==="man"?m.origem:"",st==="man"?m.destino:"",st==="man"?m.motorista:f.motorista,dt(ds),ds?mbHa(ds):"",f.posto,st==="man"?"":f.local,st==="man"?m.pedido_por:"",st==="man"?m.obs:f.obs]);}));
  baixarArquivo(new Blob(["\ufeff"+L.map(l=>l.map(q).join(";")).join("\r\n")],{type:"text/csv;charset=utf-8"}),mbNomeArq(".csv"));setMsg("#mbMsg","Planilha baixada.");}
async function mbTexto(){if(!MB.ok)return;const T=mbTipos(),todas=MB.frotas.filter(f=>f.em_uso&&T.includes(mbSec(f))),B={man:"🔵",dis:"🟢",ofi:"🔴"};
  let t=`*Manobras fora da usina${MB_S[MB.aba]?": "+MB_S[MB.aba]:""}*\n${fmtDH(new Date())}\n${mbResumo(todas)}`;
  mbGrupos().forEach(g=>{const L=g.L;if(!L.length)return;t+=`\n\n*${g.t}* (${mbResumo(L)})`;
    L.forEach(f=>{const st=mbSt(f),m=mbAberta(f),x=mbLinhas(f);let l=`${B[st]} *${f.numero}*`;
      if(st==="man")l+=` (${MB_S[mbSec(f)]}) ${mbObra(m)}${m.origem||m.destino?" · "+(m.origem?m.origem+" → ":"→ ")+m.destino:""}${m.motorista?" · "+m.motorista:""} · há ${mbHa(m.saida)}`;
      else if(st==="ofi")l+=` Manutenção: ${f.motivo||"motivo não informado"} · há ${mbHa(f.desde)}`;
      else l+=f.posto?` No posto: ${f.posto}`:` Disponível${f.local?" · "+f.local:""}`;
      t+="\n"+l;});});
  try{await navigator.clipboard.writeText(t);setMsg("#mbMsg","Texto copiado. Cole no grupo do WhatsApp.");}
  catch(e){baixarArquivo(new Blob([t],{type:"text/plain;charset=utf-8"}),mbNomeArq(".txt"));setMsg("#mbMsg","O navegador não deixou copiar; o texto foi baixado em arquivo.");}}
/* imagem do quadro para enviar */
async function mbImagem(){if(!MB.ok)return;try{await document.fonts.ready;}catch(e){}
  /* compacta: uma linha por frota, grupos em 3 colunas, tudo numa página */
  const GR=mbGrupos().filter(g=>g.L.length),T=mbTipos(),W=1500,M=28,G=18,NC=3,CW=(W-2*M-(NC-1)*G)/NC,cv=document.createElement("canvas"),c=cv.getContext("2d"),ft=(p,t)=>c.font=`${p} ${t}px Arial, sans-serif`;
  const quebra=(t,w)=>{const L=[];let l="";String(t||"").split(/\s+/).forEach(x=>{const n=l?l+" "+x:x;if(l&&c.measureText(n).width>w){L.push(l);l=x;}else l=n;});if(l)L.push(l);return L;};
  const corta=(t,w)=>{t=String(t);if(c.measureText(t).width<=w)return t;while(t&&c.measureText(t+"…").width>w)t=t.slice(0,-1);return t+"…";};
  const COR={man:"#1f6fd1",dis:"#1f8a4c",ofi:"#c23a3a"},NX=88,TW=CW-NX-10,LH=19,HH=32;
  const txt=f=>{const st=mbSt(f),m=mbAberta(f);if(st==="man")return MB_S[mbSec(f)]+" · "+mbObra(m)+" · "+(m.origem?m.origem+" → ":"→ ")+m.destino+(m.motorista?" · "+m.motorista:"")+" · há "+mbHa(m.saida);
    if(st==="ofi")return "Manutenção: "+(f.motivo||"motivo não informado")+" · há "+mbHa(f.desde);return f.posto||f.local||"Disponível";};
  ft(400,14);
  const B=GR.map(g=>{const t=g.t,L=g.L.map(f=>{const st=mbSt(f);ft(st==="man"?600:400,14);let l=quebra(txt(f),TW);if(l.length>2)l=[l[0],corta(l.slice(1).join(" "),TW)];return{f,st,l,h:l.length*LH+9};});return{t,L,h:HH+L.reduce((a,x)=>a+x.h,0)+G};});
  const tot=B.reduce((a,b)=>a+b.h,0),alvo=tot/NC,COL=[[]];let hc=0;
  B.forEach(b=>{if(COL[COL.length-1].length&&hc+b.h/2>alvo&&COL.length<NC){COL.push([]);hc=0;}COL[COL.length-1].push(b);hc+=b.h;});
  const H0=96,H=H0+Math.max(...COL.map(k=>k.reduce((a,b)=>a+b.h,0)))+10;
  cv.width=W*2;cv.height=H*2;c.scale(2,2);c.fillStyle="#fff";c.fillRect(0,0,W,H);c.textBaseline="middle";
  c.fillStyle="#0b2a4a";c.fillRect(0,0,W,58);c.fillStyle="#fff";ft(700,26);c.fillText("Manobras fora da usina"+(MB_S[MB.aba]?": "+MB_S[MB.aba]:""),M,30);ft(400,16);c.textAlign="right";c.fillText(fmtDH(new Date())+(OC_AMBIENTE==="teste"?" · TESTE":""),W-M,30);c.textAlign="left";
  const todas=MB.frotas.filter(f=>f.em_uso&&T.includes(mbSec(f))),n=mbConta(todas);let x=M;
  [[n.man,"em manobra","man"],[n.dis,n.dis===1?"disponível":"disponíveis","dis"],[n.ofi,"em manutenção","ofi"]].forEach(([v,t,k])=>{c.fillStyle=COR[k];c.beginPath();c.arc(x+6,77,6,0,7);c.fill();c.fillStyle="#12283f";ft(700,17);c.fillText(v,x+18,77);const w=c.measureText(v).width;ft(400,15);c.fillStyle="#48607a";c.fillText(t,x+24+w,77);x+=24+w+c.measureText(t).width+28;});
  COL.forEach((k,ci)=>{const x0=M+ci*(CW+G);let y=H0;
    k.forEach(b=>{const gm=b.t==="Em manobra";c.fillStyle=gm?"#dcebfb":"#e7eef6";c.fillRect(x0,y,CW,HH);c.fillStyle=gm?"#1f6fd1":"#0b2a4a";c.fillRect(x0,y,4,HH);c.fillStyle="#0b2a4a";ft(700,17);c.fillText(b.t,x0+14,y+HH/2);const w=c.measureText(b.t).width;ft(400,13.5);c.fillStyle="#48607a";c.fillText(corta(mbResumo(b.L.map(r=>r.f)),CW-w-34),x0+24+w,y+HH/2+1);y+=HH;
      b.L.forEach((r,i)=>{if(i%2){c.fillStyle="#f5f8fb";c.fillRect(x0,y,CW,r.h);}c.fillStyle=COR[r.st];c.beginPath();c.arc(x0+14,y+4.5+LH/2,5.5,0,7);c.fill();
        c.fillStyle="#12283f";ft(700,16);c.fillText(r.f.numero,x0+26,y+4.5+LH/2);
        r.l.forEach((l,j)=>{ft(r.st==="man"&&j===0?600:400,14);c.fillStyle=r.st==="dis"&&!r.f.posto?"#48607a":"#12283f";c.fillText(l,x0+NX,y+4.5+LH/2+j*LH);});y+=r.h;});
      c.strokeStyle="#cfdcea";c.lineWidth=1;c.strokeRect(x0+.5,y-b.h+G+.5-0,CW-1,b.h-G-1);y+=G;});});
  cv.toBlob(b=>{baixarArquivo(b,mbNomeArq(".png"));setMsg("#mbMsg","Imagem baixada.");},"image/png");}

'''
R("/* ---------- início ---------- */",JS+"/* ---------- início ---------- */")
open(p,"w").write(s)
