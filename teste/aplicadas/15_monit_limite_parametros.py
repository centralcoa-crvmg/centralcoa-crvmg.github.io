"""Mudança (04/12/2026): Monit RPM cobra o limite dos Parâmetros do turno, com opção de editar à mão.
- Cada leitura usa o RPM dos Parâmetros da frente, do dia e do turno dela (A 07–15h, B 15–23h, C 23–07h; o turno C vale
  pelo dia em que começa, como na planilha). Colhedora = RPM do motor da colhedora; trator (transbordo) = RPM do motor do
  trator, e quando o estado é BASCULANDO = RPM basculhando. Turno sem parâmetro usa o último registrado da frente; frente sem
  nenhum (ex.: frente 6) usa o limite padrão do tipo.
- Quadro "Limites de RPM dos Parâmetros" (frente × turno): mostra de onde veio cada valor e deixa editar; o editado fica
  amarelo e vale só nesta análise (botão para voltar tudo aos Parâmetros).
- Filtro "Limite de RPM": Dos Parâmetros do turno (padrão) ou Fixo por tipo (o jeito antigo).
- Banco: molh_par_limites (supabase/parametros_monit.sql), só leitura dos RPMs do ambiente oficial."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

# ---------- CSS ----------
R('.mnevo-in{padding:0 14px 14px;display:flex;flex-direction:column;gap:10px}',
  '.mnevo-in{padding:0 14px 14px;display:flex;flex-direction:column;gap:10px}\n'
  '.mnlp table{border-collapse:collapse;width:auto}.mnlp th,.mnlp td{padding:5px 10px;border-bottom:1px solid var(--line);text-align:left;font-size:13px;white-space:nowrap}'
  '.mnlp th{font-size:12px;color:var(--muted);font-weight:600}.mnlp td input{width:86px;padding:4px 6px;text-align:right}'
  '.mnlp td input.mudou{background:color-mix(in srgb,#f1c232 30%,var(--bg));border-color:#d6a400}.mnlp .org{color:var(--muted);font-size:12px}'
  '.mnlp tr.novo td{border-top:2px solid var(--line)}.mnlp .tu{font-weight:600}.mnlp .vz{color:var(--muted)}')

# ---------- HTML ----------
R('<span id="mnLims" class="mnlims"></span>',
  '<label>Limite de RPM<select id="mnLimModo"><option value="par">Dos Parâmetros do turno</option><option value="fixo">Fixo por tipo</option></select></label>\n      <span id="mnLims" class="mnlims"></span>')
R('    <div class="kpis" id="mnKpis" hidden></div>',
  '''    <details class="mnevo mnlp" id="mnLimPar" hidden>
      <summary>Limites de RPM dos Parâmetros <span class="note" id="mnLimParNota"></span></summary>
      <div class="mnevo-in">
        <p class="note" style="margin:0;color:var(--muted);font-size:13px">Cada leitura é cobrada pelo RPM dos Parâmetros da frente no turno dela (A 07–15h, B 15–23h, C 23–07h, o C pelo dia em que começa). Turno sem parâmetro usa o último registrado da frente. Trator basculando usa o "RPM basculhando". Para mudar um valor só nesta análise, digite e tecle Enter: fica amarelo.</p>
        <div class="tablebox"><table id="mnLimTab"></table></div>
        <div class="actions" style="margin:0"><button type="button" class="btn small ghost" id="mnLimVoltar" hidden>Voltar tudo aos Parâmetros</button></div>
      </div>
    </details>
    <div class="kpis" id="mnKpis" hidden></div>''')

# ---------- JS: funções novas ----------
R('function mnSalvaLims(){',
  r'''/* limite de RPM pelos Parâmetros do turno (frente, dia e turno de cada leitura), com edição à mão */
MN.par={lista:[],porF:new Map(),memo:new Map(),ok:false,erro:null};MN.limEdit={};MN.limSujo=true;
const mnLimModo=()=>($("#mnLimModo")&&$("#mnLimModo").value)||"par";
const mnFrN=g=>{const m=String(g||"").match(/frente\s*0*(\d+)/i);return m?+m[1]:null;};
/* chave do turno: dia (AAAAMMDD) × 10 + turno (A=0, B=1, C=2); o C (23–07h) vale pelo dia em que começa */
function mnTurnoK(t){const d=new Date(t),h=d.getHours(),tu=h>=7&&h<15?0:h>=15&&h<23?1:2,dd=h<7?new Date(d.getFullYear(),d.getMonth(),d.getDate()-1):d;return mnDiaKey(dd.getTime())*10+tu;}
const mnTkTxt=k=>{const s=String(Math.floor(k/10));return s.slice(6,8)+"/"+s.slice(4,6)+" "+"ABC"[k%10];};
const mnLimCampo=r=>/colhedora/i.test(r.tipo)?"rpm_colhedora":/transbordo|trator/i.test(r.tipo)?(r.est==="BASCULANDO"?"rpm_basculhando":"rpm_trator"):null;
function mnParVig(n,tk,c){const mk=n+"|"+tk+"|"+c;if(MN.par.memo.has(mk))return MN.par.memo.get(mk);const L=MN.par.porF.get(n)||[];let r=null;
  for(let i=L.length-1;i>=0;i--){const x=L[i];if(x.k<=tk&&x[c]!=null){r={v:+x[c],k:x.k};break;}}MN.par.memo.set(mk,r);return r;}
function mnLimInfo(n,tk,c,pad){const key=n+"|"+tk+"|"+c,p=n?mnParVig(n,tk,c):null,auto=p?p.v:pad,ed=MN.limEdit[key];
  return {key,v:ed!=null?ed:auto,auto,ed:ed!=null,orig:p?(p.k===tk?"Parâmetros do turno":"último: "+mnTkTxt(p.k)):"padrão (sem parâmetro)"};}
function mnAplicaLims(){if(!MN.limSujo)return;MN.limSujo=false;const LIMS=mnLims(),par=mnLimModo()==="par",memo=new Map();
  for(const r of MN.rows){const pad=LIMS[r.tipo]||2000,c=par?mnLimCampo(r):null,n=c&&mnEhFrente(r.g)?mnFrN(r.g):null;r.limB=c==="rpm_basculhando";
    if(!n){r.lim=pad;continue;}if(r.tk==null)r.tk=mnTurnoK(r.t);const k=n+"|"+r.tk+"|"+c+"|"+pad;let v=memo.get(k);
    if(v===undefined){v=mnLimInfo(n,r.tk,c,pad).v;memo.set(k,v);}r.lim=v;}}
const mnLimRot=set=>{const v=[...(set||[])].sort((a,b)=>a-b);return !v.length?"—":v.length===1?mnNum(v[0]):mnNum(v[0])+"–"+mnNum(v[v.length-1]);};
const mnLimDe=e=>e.lim!=null?"de "+mnNum(e.lim)+" RPM":"do limite ("+(e.limR||"—")+" RPM)";
async function mnParCarregar(){if(!MN.rows.length)return;let t0=Infinity,t1=-Infinity;for(const r of MN.rows){if(r.t<t0)t0=r.t;if(r.t>t1)t1=r.t;}
  const iso=ms=>{const d=new Date(ms);return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");};
  const de=iso(t0-864e5),ate=iso(t1);if(MN.par.de===de&&MN.par.ate===ate&&(MN.par.ok||MN.par.busca))return;
  MN.par={lista:[],porF:new Map(),memo:new Map(),ok:false,erro:null,busca:true,de,ate};mnLimTab();
  try{const L=await rpc("molh_par_limites",{p_token:token,p_de:de,p_ate:ate})||[];if(MN.par.de!==de||MN.par.ate!==ate)return;
    for(const x of L){x.k=+String(x.data).replace(/-/g,"")*10+"ABC".indexOf(x.turno);(MN.par.porF.get(x.frente)||MN.par.porF.set(x.frente,[]).get(x.frente)).push(x);}
    for(const a of MN.par.porF.values())a.sort((p,q)=>p.k-q.k||p.id-q.id);MN.par.lista=L;MN.par.memo=new Map();MN.par.ok=true;}
  catch(err){if(MN.par.de!==de||MN.par.ate!==ate)return;MN.par.erro=msgErr?msgErr(err):String(err.message||err);}
  MN.par.busca=false;MN.limSujo=true;mnLimTab();mnRender();}
/* quadro frente × turno com o limite usado e de onde veio */
function mnLimTab(){const box=$("#mnLimPar");if(!box)return;box.hidden=mnLimModo()!=="par"||!MN.rows.length;if(box.hidden)return;
  const LIMS=mnLims(),G=new Map(),pad={};let temC=false,temT=false;
  for(const r of MN.rows){if(!mnEhFrente(r.g))continue;const n=mnFrN(r.g);if(!n)continue;const col=/colhedora/i.test(r.tipo),tra=/transbordo|trator/i.test(r.tipo);if(!col&&!tra)continue;
    if(r.tk==null)r.tk=mnTurnoK(r.t);const k=r.tk*100+n;let x=G.get(k);if(!x){x={tk:r.tk,n,c:false,t:false};G.set(k,x);}
    if(col){x.c=true;temC=true;pad.rpm_colhedora=LIMS[r.tipo]||2000;}else{x.t=true;temT=true;pad.rpm_trator=pad.rpm_basculhando=LIMS[r.tipo]||1650;}}
  const campos=[...(temC?[["rpm_colhedora","Colhedora","c"]]:[]),...(temT?[["rpm_trator","Trator","t"],["rpm_basculhando","Trator basculando","t"]]:[])];
  const linhas=[...G.values()].sort((a,b)=>a.tk-b.tk||a.n-b.n);let ant=null,ed=0;
  const corpo=linhas.map(x=>{const novo=x.tk!==ant;ant=x.tk;let orig="";
    const cels=campos.map(([c,,q])=>{if(!x[q])return `<td class="vz">—</td>`;const I=mnLimInfo(x.n,x.tk,c,pad[c]);if(I.ed)ed++;if(!orig)orig=I.orig;
      return `<td><input type="number" min="300" max="4000" step="50" inputmode="numeric" data-mnlk="${I.key}" data-auto="${I.auto}" value="${I.v}" class="${I.ed?"mudou":""}" title="${esc(I.ed?"Editado (Parâmetros: "+mnNum(I.auto)+")":I.orig)}"></td>`;}).join("");
    return `<tr class="${novo&&ant!==null?"novo":""}"><td class="tu">${novo?mnTkTxt(x.tk).replace(" "," · Turno "):""}</td><td>Frente ${x.n}</td>${cels}<td class="org">${esc(orig)}</td></tr>`;}).join("");
  $("#mnLimTab").innerHTML=`<thead><tr><th>Dia · turno</th><th>Frente</th>${campos.map(([,t])=>`<th>${t}</th>`).join("")}<th>De onde veio</th></tr></thead><tbody>${corpo||`<tr><td colspan="9" class="vz">Nenhuma colhedora ou trator de frente no arquivo.</td></tr>`}</tbody>`;
  const turnos=new Set(linhas.map(x=>x.tk)).size;
  $("#mnLimParNota").textContent=MN.par.busca?"buscando os Parâmetros…":MN.par.erro?"não deu para buscar os Parâmetros ("+MN.par.erro+"); usando o padrão":`${turnos} turno${turnos>1?"s":""} · ${new Set(linhas.map(x=>x.n)).size} frente${new Set(linhas.map(x=>x.n)).size>1?"s":""}${ed?` · ${ed} editado${ed>1?"s":""}`:""} · toque para ver ou editar`;
  $("#mnLimVoltar").hidden=!ed;}
function mnSalvaLims(){''')

# ---------- JS: modo e padrões ----------
R('''  $("#mnLims").innerHTML=ts.map(t=>`<label>Limite de RPM · ${esc(mnLimTxt(t))}''',
  '''  $("#mnLims").innerHTML=ts.map(t=>`<label>${mnLimModo()==="par"?"Sem parâmetro":"Limite de RPM"} · ${esc(mnLimTxt(t))}''')
R('''document.querySelectorAll("[data-mnlim]").forEach(i=>i.addEventListener("input",()=>{mnSalvaLims();mnRender();}));''',
  '''document.querySelectorAll("[data-mnlim]").forEach(i=>i.addEventListener("input",()=>{mnSalvaLims();MN.limSujo=true;mnLimTab();mnRender();}));''')
R('''if(typeof mnRelFrentesUI==="function")mnRelFrentesUI();}''',
  '''if(typeof mnRelFrentesUI==="function")mnRelFrentesUI();MN.limSujo=true;mnLimTab();mnParCarregar();}''')

# ---------- JS: cálculo por leitura ----------
R('function mnCalc(o){o=o||{};const LIMS=mnLims(),','function mnCalc(o){o=o||{};mnAplicaLims();const LIMS=mnLims(),')
R('    const lim=LIMS[L[0].tipo]||2000;\n','')
R('const e=ac(EQ,eq,{g:x.g,tipo:x.tipo,lim}),','const e=ac(EQ,eq,{g:x.g,tipo:x.tipo}),')
R('for(const a of [e,o,eo]){a.lig+=sd;if(x.rpm>lim)a.exc+=sd;','(e.ls||(e.ls=new Set())).add(x.lim);for(const a of [e,o,eo]){a.lig+=sd;if(x.rpm>x.lim)a.exc+=sd;')
R('for(const a of [dd,hh]){a.lig+=pd.s;if(x.rpm>lim)a.exc+=pd.s;','for(const a of [dd,hh]){a.lig+=pd.s;if(x.rpm>x.lim)a.exc+=pd.s;')
R('  for(const [k,o] of OP){o.eqs=','  for(const e of EQ.values()){const st=e.ls||new Set();e.lim=st.size===1?[...st][0]:null;e.limR=mnLimRot(st);}\n  for(const [k,o] of OP){o.eqs=')
R('limsUsados=[...new Set(tiposUsados.map(t=>LIMS[t]||2000))];','limsUsados=[...new Set([...EQ.values()].flatMap(e=>[...(e.ls||[])]))];')

# textos com o limite da frota
R('<td class="num">${mnNum(e.lim)}</td>','<td class="num">${e.limR}</td>')
R('acima de ${mnNum(e.lim)} RPM','acima ${mnLimDe(e)}',3)
R('· cada frota usa o limite de RPM do seu tipo ·','· ${mnLimModo()==="par"?"cada leitura usa o limite dos Parâmetros da sua frente e turno":"cada frota usa o limite de RPM do seu tipo"} ·')

# ---------- JS: evolução do dia ----------
R('  const LIMS=mnLims(),porEq=new Map();for(const r of mnEvoRows())','  mnAplicaLims();const porEq=new Map();for(const r of mnEvoRows())')
R('const L=[...L0].sort((a,b)=>a.t-b.t),lim=LIMS[L[0].tipo]||2000;','const L=[...L0].sort((a,b)=>a.t-b.t);')
R('Q={lim,tipo:x.tipo,','Q={ls:new Set(),lsM:new Set(),tipo:x.tipo,')
R('const sd=(e-s)/1000;Q.lig+=sd;if(x.rpm>lim)Q.exc+=sd;','const sd=(e-s)/1000;Q.ls.add(x.lim);if(!x.limB)Q.lsM.add(x.lim);Q.lig+=sd;if(x.rpm>x.lim)Q.exc+=sd;')
R('for(const B of [G[b],F[b],Q.B[b]]){B.lig+=sec;if(x.rpm>lim)B.exc+=sec;B.rs+=x.rpm*sec;if(x.rpm>B.max)B.max=x.rpm;B.eqs.add(eq);}s=nx;}}}',
  'for(const B of [G[b],F[b],Q.B[b]]){B.lig+=sec;if(x.rpm>x.lim)B.exc+=sec;B.rs+=x.rpm*sec;if(x.rpm>B.max)B.max=x.rpm;B.eqs.add(eq);}const QB=Q.B[b];(QB.ls||(QB.ls=new Set())).add(x.lim);s=nx;}}}')
R('  return {d0,d1,S,NB,G,FR,EQ,porEq,lims:[...new Set([...EQ.values()].map(q=>q.lim))].sort((a,b)=>a-b)};}',
  '  for(const Q of EQ.values()){Q.limVaria=Q.ls.size>1;Q.lim=Math.max(...Q.ls);Q.limR=mnLimRot(Q.ls);}\n'
  '  return {d0,d1,S,NB,G,FR,EQ,porEq,lims:[...new Set([...EQ.values()].flatMap(q=>[...(q.lsM.size?q.lsM:q.ls)]))].sort((a,b)=>a-b)};}')
# uma frota: linha do limite em degraus quando o limite muda no dia (turno ou basculando)
R('''    const yl=Y(Q.lim);extra=`<clipPath id="mnEvoAcima"><rect x="${pl}" y="${pt}" width="${PW}" height="${Math.max(0,yl-pt)}"/></clipPath>${poly("var(--sky,#5fa8f0)")}<g clip-path="url(#mnEvoAcima)">${poly("var(--late)")}</g>`+limLinha(Q.lim,"limite",mnNum(Q.lim));''',
  '''    let clip,linhaLim;if(!Q.limVaria){const yl=Y(Q.lim);clip=`<rect x="${pl}" y="${pt}" width="${PW}" height="${Math.max(0,yl-pt)}"/>`;linhaLim=limLinha(Q.lim,"limite",mnNum(Q.lim));}
    else{const st=[];for(let i=0;i<L.length;i++){const r=L[i],a=r.t,b=i+1<L.length?L[i+1].t:r.t+6e4,u=st[st.length-1];if(u&&u.v===r.lim&&u.b===a)u.b=b;else st.push({a,b,v:r.lim});}
      const cx=v=>Math.max(pl,Math.min(W-pr,X(v))).toFixed(1),cy=v=>Y(v).toFixed(1);let d=`M${cx(st[0].a)},${pt}`,ln="";
      for(const s2 of st){d+=` L${cx(s2.a)},${cy(s2.v)} L${cx(s2.b)},${cy(s2.v)}`;ln+=`${ln?" L":"M"}${cx(s2.a)},${cy(s2.v)} L${cx(s2.b)},${cy(s2.v)}`;}d+=` L${cx(st[st.length-1].b)},${pt} Z`;
      const u=st[st.length-1];clip=`<path d="${d}"/>`;linhaLim=`<path d="${ln}" fill="none" style="stroke:var(--late)" stroke-width="1.5" stroke-dasharray="5 4"/><text x="${W-pr+6}" y="${Y(u.v)-2}" font-size="11" style="fill:var(--late)">limite</text><text x="${W-pr+6}" y="${Y(u.v)+11}" font-size="11" style="fill:var(--late)">${mnNum(u.v)}</text>`;}
    extra=`<clipPath id="mnEvoAcima">${clip}</clipPath>${poly("var(--sky,#5fa8f0)")}<g clip-path="url(#mnEvoAcima)">${poly("var(--late)")}</g>`+linhaLim;''')
R('· motor ligado <b>${mnHM(Q.lig)} h</b> · acima de ${mnNum(Q.lim)} RPM <b>',
  '· motor ligado <b>${mnHM(Q.lig)} h</b> · acima ${Q.limVaria?"do limite ("+Q.limR+" RPM)":"de "+mnNum(Q.lim)+" RPM"} <b>')
R('limite ${mnNum(q.lim)}</span>','limite ${q.limR}</span>',2)
R('${graf(q.B,q.lim,esc(k),1)}','${graf(q.B,q.limVaria?null:q.lim,esc(k),1)}')
R('''${lim&&B.max>lim?'style="fill:var(--late);font-weight:600"':'opacity=".8"'}''',
  '''${B.exc>0?'style="fill:var(--late);font-weight:600"':'opacity=".8"'}''')
R('return cel(B,q.lim,esc(k));','return cel(B,B&&B.ls&&B.ls.size===1?[...B.ls][0]:null,esc(k));')

# ---------- relatório do WhatsApp: limites usados por tipo ----------
R('''tipos=R.tipos.map(t=>mnTipoTxt(t)+" "+mnNum(mnLims()[t]||2000)).join(" · ");''',
  '''tipos=R.tipos.map(t=>mnTipoTxt(t)+" "+mnLimRot(new Set([...R.EQ.values()].filter(e=>e.tipo===t).flatMap(e=>[...(e.ls||[])])))).join(" · ")+(mnLimModo()==="par"?", pelos Parâmetros do turno":"");''')

# ---------- eventos ----------
R('''document.querySelectorAll("[data-mnt]").forEach(b=>b.addEventListener("click",''',
  '''try{const m=localStorage.getItem("molh_monit_limmodo");if(m==="fixo"||m==="par")$("#mnLimModo").value=m;}catch(e){}
$("#mnLimModo").addEventListener("change",()=>{try{localStorage.setItem("molh_monit_limmodo",$("#mnLimModo").value);}catch(e){}if(MN.rows.length){mnOpcoes();mnRender();}});
$("#mnLimTab").addEventListener("change",e=>{const i=e.target.closest("[data-mnlk]");if(!i)return;const v=Math.round(+i.value),auto=+i.dataset.auto;
  if(!v||v===auto){delete MN.limEdit[i.dataset.mnlk];i.value=auto;}else MN.limEdit[i.dataset.mnlk]=v;MN.limSujo=true;mnLimTab();mnRender();});
$("#mnLimTab").addEventListener("keydown",e=>{if(e.key==="Enter"&&e.target.matches("[data-mnlk]")){e.preventDefault();e.target.blur();}});
$("#mnLimVoltar").addEventListener("click",()=>{MN.limEdit={};MN.limSujo=true;mnLimTab();mnRender();});
document.querySelectorAll("[data-mnt]").forEach(b=>b.addEventListener("click",''')
open(p,'w').write(s)
