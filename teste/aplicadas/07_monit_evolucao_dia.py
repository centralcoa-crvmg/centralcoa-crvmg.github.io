"""Mudança (03/12/2026): Monit RPM — "Evolução do RPM no dia" (só para ver na tela; não entra no relatório do WhatsApp).
Quadro que abre e fecha, acima da tabela de equipamentos, com:
- Dia (dentro do De/Até), Ver: Geral (barras por intervalo), Por frente (uma linha por frente) ou Uma frota (as leituras de RPM
  ao longo do dia, com a parte acima do limite em vermelho), Intervalo (15 min, 30 min, 1 h) e Medida (% do motor ligado acima
  do limite ou RPM médio com motor ligado).
- Usa os filtros de frente e de equipamento da tela; mostra as horas do dia que têm leitura (dia inteiro quando há leitura o dia todo), sem o filtro de horário.
- Mesma regra do resto da aba: só motor ligado; cada leitura vale até a próxima (máx. 10 min) e cada pedaço vai para o seu intervalo.
- Resumo embaixo do gráfico: pior intervalo do dia, ou, para uma frota, RPM máximo e horário, tempo acima do limite e operadores."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)

# ---------- tela ----------
R('''      <div class="sec-head"><h2 id="mnTitEq">Equipamentos</h2>''','''      <details class="mnevo" id="mnEvo">
        <summary>Evolução do RPM no dia <span class="note">gráfico por intervalo, por frente ou de uma frota · só para ver, não entra no relatório</span></summary>
        <div class="mnevo-in">
          <div class="filters mnf">
            <label>Dia<select id="mnEvoDia"></select></label>
            <label>Ver<select id="mnEvoVer"><option value="geral">Geral</option><option value="frentes">Por frente</option><option value="frota">Uma frota</option></select></label>
            <label id="mnEvoFrotaL" hidden>Frota<select id="mnEvoFrota"></select></label>
            <label id="mnEvoIntL">Intervalo<select id="mnEvoInt"><option value="15">15 min</option><option value="30" selected>30 min</option><option value="60">1 hora</option></select></label>
            <label id="mnEvoMedL">Medida<select id="mnEvoMed"><option value="exc">% do tempo acima do limite</option><option value="rpm">RPM médio (motor ligado)</option></select></label>
          </div>
          <div class="mnevo-leg" id="mnEvoLeg"></div>
          <div class="tablebox mnevo-g" id="mnEvoGraf"></div>
          <p class="note" id="mnEvoResumo" style="margin:0;font-size:13.5px"></p>
          <p class="note" style="margin:0;color:var(--muted);font-size:12.5px">Usa a frente e o equipamento escolhidos acima e mostra as horas do dia que têm leitura, sem o filtro de horário. Só motor ligado; cada leitura vale até a próxima (máx. 10 min). Passe o mouse nas barras para ver os detalhes.</p>
        </div>
      </details>
      <div class="sec-head"><h2 id="mnTitEq">Equipamentos</h2>''')

# ---------- estilos ----------
R('</style>\n</head>','''.mnevo{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);margin:0 0 14px}
.mnevo>summary{cursor:pointer;list-style:none;display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 10px;padding:12px 14px;font-weight:600;font-size:15px}
.mnevo>summary::-webkit-details-marker{display:none}
.mnevo>summary::after{content:"▾";margin-left:auto;color:var(--muted)}.mnevo[open]>summary::after{content:"▴"}
.mnevo>summary .note{font-weight:400;color:var(--muted);font-size:13px}
.mnevo-in{padding:0 14px 14px;display:flex;flex-direction:column;gap:10px}
.mnevo-g{padding:8px 6px;color:var(--fg)}.mnevo-g svg{display:block;width:100%;height:auto}
.mnevo-leg{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px}.mnevo-leg:empty{display:none}
.mnevo-leg i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
</style>
</head>''')

# ---------- cálculo e gráfico ----------
JS=r'''/* ===== Monit: evolução do RPM no dia (só na tela; não entra no relatório) ===== */
const MN_EVO_CORES=["#3d8ee8","#e0a030","#2fae6b","#9b6ff0","#e0567f","#1fb5a8","#e07a3a","#8a96a8"];
function mnEvoRows(){const fr=$("#mnFrente").value,tp=$("#mnTipo").value;return MN.rows.filter(r=>mnEhFrente(r.g)&&(!fr||r.g===fr)&&(!tp||r.tipo===tp));}
function mnEvoOpcoes(){const sel=$("#mnEvoDia"),v=sel.value,de=+$("#mnDe").value,ate=+$("#mnAte").value;
  const ds=[...new Map(MN.rows.filter(r=>mnEhFrente(r.g)).map(r=>[mnDiaKey(r.t),mnDia(r.t)])).entries()].filter(([k])=>k>=de&&k<=ate).sort((a,b)=>a[0]-b[0]);
  sel.innerHTML=ds.map(([k,l])=>`<option value="${k}">${l}</option>`).join("");
  if(ds.some(([k])=>String(k)===v))sel.value=v;else if(ds.length)sel.value=String(ds[ds.length-1][0]);}
/* soma por intervalo de S minutos no dia escolhido: geral, por frente e por frota */
function mnEvoCalc(diaKey,S){const y=Math.floor(diaKey/10000),mo=Math.floor(diaKey/100)%100,d=diaKey%100,d0=new Date(y,mo-1,d).getTime(),d1=new Date(y,mo-1,d+1).getTime(),Sms=S*6e4,NB=Math.ceil((d1-d0)/Sms);
  const LIMS=mnLims(),porEq=new Map();for(const r of mnEvoRows()){(porEq.get(r.eq)||porEq.set(r.eq,[]).get(r.eq)).push(r);}
  const nb=()=>Array.from({length:NB},()=>({lig:0,exc:0,rs:0,max:0,eqs:new Set()}));const G=nb(),FR=new Map(),EQ=new Map();
  for(const [eq,L0] of porEq){const L=[...L0].sort((a,b)=>a.t-b.t),lim=LIMS[L[0].tipo]||2000;
    for(let i=0;i<L.length;i++){const x=L[i],dur=Math.max(0,Math.min(((i+1<L.length?L[i+1].t:x.t+60000)-x.t)/1000,600));
      if(!x.lig||!dur)continue;const e=Math.min(x.t+dur*1000,d1);let s=Math.max(x.t,d0);if(s>=e)continue;
      let F=FR.get(x.g);if(!F){F=nb();FR.set(x.g,F);}let Q=EQ.get(eq);if(!Q){Q={lim,tipo:x.tipo,g:x.g,lig:0,exc:0,max:0,tmax:0,ops:new Map()};EQ.set(eq,Q);}
      const sd=(e-s)/1000;Q.lig+=sd;if(x.rpm>lim)Q.exc+=sd;if(x.rpm>Q.max){Q.max=x.rpm;Q.tmax=x.t;}Q.ops.set(x.oper,(Q.ops.get(x.oper)||0)+sd);
      while(s<e){const b=Math.floor((s-d0)/Sms),nx=Math.min(e,d0+(b+1)*Sms),sec=(nx-s)/1000;
        for(const B of [G[b],F[b]]){B.lig+=sec;if(x.rpm>lim)B.exc+=sec;B.rs+=x.rpm*sec;if(x.rpm>B.max)B.max=x.rpm;B.eqs.add(eq);}s=nx;}}}
  return {d0,d1,S,NB,G,FR,EQ,porEq,lims:[...new Set([...EQ.values()].map(q=>q.lim))].sort((a,b)=>a-b)};}
const mnEvoHM=(C,ms)=>{const m=Math.round((ms-C.d0)/6e4);return String(Math.floor(m/60)).padStart(2,"0")+":"+String(m%60).padStart(2,"0");};
function mnEvoRender(){const g=$("#mnEvoGraf");if(!MN.rows.length||!$("#mnEvoDia").value){g.innerHTML='<p class="hint" style="padding:12px">Sem leituras nesse período.</p>';$("#mnEvoLeg").innerHTML="";$("#mnEvoResumo").textContent="";return;}
  const ver=$("#mnEvoVer").value,med=ver==="frota"?"rpm":$("#mnEvoMed").value,S=+$("#mnEvoInt").value||30,C=mnEvoCalc(+$("#mnEvoDia").value,S);
  $("#mnEvoFrotaL").hidden=ver!=="frota";$("#mnEvoMedL").hidden=ver==="frota";$("#mnEvoIntL").hidden=ver==="frota";
  const W=960,H=290,pl=52,pr=62,pt=14,pb=30,PW=W-pl-pr,PH=H-pt-pb;
  /* eixo das horas: só as horas do dia que têm leitura (de 2 em 2 h, no mínimo 4 h) */
  let h0=0,h1=24;const faixaH=(a,b)=>{if(!(b>a))return;h0=Math.max(0,Math.floor((a-C.d0)/36e5/2)*2);h1=Math.min(24,Math.ceil((b-C.d0)/36e5/2)*2);if(h1-h0<4){h1=Math.min(24,h0+4);h0=Math.max(0,h1-4);}};
  const X=ms=>pl+(ms-C.d0-h0*36e5)/((h1-h0)*36e5)*PW;
  const tol=mnTol($("#mnTipo").value||undefined);let ymax,Y,eixo="",extra="",leg="",resumo="";
  const grade=(vals,fmt)=>vals.map(v=>`<line x1="${pl}" x2="${W-pr}" y1="${Y(v)}" y2="${Y(v)}" style="stroke:var(--line)" stroke-width="1"/><text x="${pl-6}" y="${Y(v)+4}" text-anchor="end" font-size="11" fill="currentColor" opacity=".7">${fmt(v)}</text>`).join("");
  const limLinha=(v,t1,t2)=>`<line x1="${pl}" x2="${W-pr}" y1="${Y(v)}" y2="${Y(v)}" style="stroke:var(--late)" stroke-width="1.5" stroke-dasharray="5 4"/><text x="${W-pr+6}" y="${Y(v)-2}" font-size="11" style="fill:var(--late)">${t1}</text><text x="${W-pr+6}" y="${Y(v)+11}" font-size="11" style="fill:var(--late)">${t2}</text>`;
  const rpmEixo=mx=>{ymax=Math.max(500,Math.ceil(mx/500)*500);Y=v=>pt+PH-v/ymax*PH;const vs=[];for(let v=0;v<=ymax;v+=ymax>3000?1000:500)vs.push(v);return grade(vs,v=>mnNum(v));};
  const pctEixo=()=>{ymax=1;Y=v=>pt+PH-v*PH;return grade([0,.25,.5,.75,1],v=>Math.round(v*100)+"%");};
  const val=B=>med==="exc"?B.exc/B.lig:B.rs/B.lig,minLig=Math.min(120,C.S*60*.05);
  if(ver==="frota"){const sel=$("#mnEvoFrota"),v=sel.value,eqs=[...C.EQ.entries()].filter(([,q])=>q.lig>0).sort((a,b)=>b[1].exc/b[1].lig-a[1].exc/a[1].lig);
    sel.innerHTML=eqs.map(([k,q])=>`<option value="${esc(k)}">${esc(k)} · ${esc(String(q.g).replace(/^frente\s*/i,"F"))} · ${mnPct(q.exc/q.lig)} acima</option>`).join("");
    if(eqs.some(([k])=>k===v))sel.value=v;const k=sel.value,Q=C.EQ.get(k);
    if(!Q){g.innerHTML='<p class="hint" style="padding:12px">Nenhuma frota com motor ligado nesse dia.</p>';$("#mnEvoLeg").innerHTML="";$("#mnEvoResumo").textContent="";return;}
    const L=[...C.porEq.get(k)].sort((a,b)=>a.t-b.t).filter(r=>r.t>=C.d0&&r.t<C.d1);eixo=rpmEixo(Math.max(Q.lim*1.25,Q.max*1.05));
    const lg=L.filter(r=>r.lig);if(lg.length)faixaH(lg[0].t,lg[lg.length-1].t+6e4);
    const segs=[];let cur=[];for(let i=0;i<L.length;i++){const r=L[i],prev=L[i-1];if(!r.lig||(prev&&(r.t-prev.t)>600000)){if(cur.length)segs.push(cur);cur=[];if(!r.lig)continue;}cur.push(`${X(r.t).toFixed(1)},${Y(r.rpm).toFixed(1)}`);}
    if(cur.length)segs.push(cur);const poly=cor=>segs.map(sg=>sg.length===1?`<circle cx="${sg[0].split(",")[0]}" cy="${sg[0].split(",")[1]}" r="1.8" style="fill:${cor}"/>`:`<polyline points="${sg.join(" ")}" fill="none" style="stroke:${cor}" stroke-width="1.6" stroke-linejoin="round"/>`).join("");
    const yl=Y(Q.lim);extra=`<clipPath id="mnEvoAcima"><rect x="${pl}" y="${pt}" width="${PW}" height="${Math.max(0,yl-pt)}"/></clipPath>${poly("var(--sky,#5fa8f0)")}<g clip-path="url(#mnEvoAcima)">${poly("var(--late)")}</g>`+limLinha(Q.lim,"limite",mnNum(Q.lim));
    if(Q.max>0)extra+=`<circle cx="${X(Q.tmax)}" cy="${Y(Q.max)}" r="4" style="fill:var(--late)"><title>Máximo ${mnNum(Q.max)} RPM às ${mnEvoHM(C,Q.tmax)}</title></circle>`;
    leg=`<span><i style="background:var(--sky,#5fa8f0)"></i>RPM com motor ligado</span><span><i style="background:var(--late)"></i>acima do limite</span>`;
    const ops=[...Q.ops.entries()].sort((a,b)=>b[1]-a[1]).map(([o,sec])=>`${esc(o)} (${mnHM(sec)} h)`).join(", ");
    resumo=`<b>${esc(k)}</b> · ${esc(Q.g)} · ${esc(mnTipoTxt(Q.tipo))} · motor ligado <b>${mnHM(Q.lig)} h</b> · acima de ${mnNum(Q.lim)} RPM <b>${mnHM(Q.exc)} h (${mnPct(Q.exc/Q.lig)})</b> · RPM máximo <b>${mnNum(Q.max)}</b> às ${mnEvoHM(C,Q.tmax)}${ops?` · operadores: ${ops}`:""}`;}
  else{const B0=C.G;let mx=0;{let a=Infinity,b=-Infinity;B0.forEach((B,i)=>{if(B.lig>0){a=Math.min(a,C.d0+i*C.S*6e4);b=Math.max(b,C.d0+(i+1)*C.S*6e4);}});faixaH(a,b);}if(med==="rpm"){for(const B of B0)if(B.lig>=minLig)mx=Math.max(mx,val(B));for(const F of C.FR.values())for(const B of F)if(B.lig>=minLig)mx=Math.max(mx,val(B));eixo=rpmEixo(Math.max(mx*1.1,(C.lims[C.lims.length-1]||2000)*1.15));}else eixo=pctEixo();
    const bw=PW*(C.S/60)/(h1-h0);const ttl=(i,B)=>`${mnEvoHM(C,C.d0+i*C.S*6e4)}–${mnEvoHM(C,C.d0+(i+1)*C.S*6e4)} · ${B.eqs.size} frota${B.eqs.size>1?"s":""} · ${mnHM(B.lig)} h ligado · ${mnPct(B.exc/B.lig)} acima do limite · RPM médio ${mnNum(B.rs/B.lig)} · máx. ${mnNum(B.max)}`;
    if(ver==="geral"){extra=B0.map((B,i)=>{if(B.lig<minLig)return "";const v=val(B),alto=med==="exc"?v>tol:C.lims.length&&v>C.lims[0],x=X(C.d0+i*C.S*6e4)+Math.min(1.5,bw*.12),w=Math.max(1,bw-2*Math.min(1.5,bw*.12)),y=Y(v);
        return `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${Math.max(1,pt+PH-y).toFixed(1)}" rx="2" style="fill:${alto?"var(--late)":"var(--sky,#5fa8f0)"}"><title>${ttl(i,B)}</title></rect>`;}).join("");
      leg=med==="exc"?`<span><i style="background:var(--sky,#5fa8f0)"></i>até ${mnPct(tol)}</span><span><i style="background:var(--late)"></i>acima de ${mnPct(tol)} (média${$("#mnTol").value!==""?" escolhida":""})</span>`:`<span><i style="background:var(--sky,#5fa8f0)"></i>RPM médio</span><span><i style="background:var(--late)"></i>acima do limite</span>`;}
    else{const frs=[...C.FR.keys()].sort((a,b)=>a.localeCompare(b,"pt",{numeric:true}));
      extra=frs.map((f,fi)=>{const cor=MN_EVO_CORES[fi%MN_EVO_CORES.length],F=C.FR.get(f);let segs=[],cur=[];
        F.forEach((B,i)=>{if(B.lig<minLig){if(cur.length)segs.push(cur);cur=[];return;}cur.push([X(C.d0+(i+.5)*C.S*6e4),Y(val(B)),i,B]);});if(cur.length)segs.push(cur);
        return segs.map(sg=>(sg.length>1?`<polyline points="${sg.map(p=>p[0].toFixed(1)+","+p[1].toFixed(1)).join(" ")}" fill="none" stroke="${cor}" stroke-width="2" stroke-linejoin="round"/>`:"")+sg.map(p=>`<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${sg.length>1?2.2:3}" fill="${cor}"><title>${esc(f)} · ${ttl(p[2],p[3])}</title></circle>`).join("")).join("");}).join("");
      leg=frs.map((f,fi)=>{const F=C.FR.get(f),l=F.reduce((a,B)=>a+B.lig,0),x=F.reduce((a,B)=>a+B.exc,0),rs=F.reduce((a,B)=>a+B.rs,0);return `<span><i style="background:${MN_EVO_CORES[fi%MN_EVO_CORES.length]}"></i>${esc(f)} · ${med==="exc"?mnPct(l?x/l:0):"RPM médio "+mnNum(l?rs/l:0)}</span>`;}).join("");}
    if(med==="exc")extra+=limLinha(tol,$("#mnTol").value!==""?"destaque":"média",mnPct(tol));else for(const lm of C.lims)extra+=limLinha(lm,"limite",mnNum(lm));
    const T=B0.reduce((a,B)=>({lig:a.lig+B.lig,exc:a.exc+B.exc,rs:a.rs+B.rs}),{lig:0,exc:0,rs:0});const us=B0.map((B,i)=>[i,B]).filter(([,B])=>B.lig>=Math.max(minLig,C.S*60*.5));
    const pior=[...us].sort((a,b)=>val(b[1])-val(a[1]))[0],melhor=[...us].sort((a,b)=>val(a[1])-val(b[1]))[0],faixa=i=>mnEvoHM(C,C.d0+i*C.S*6e4)+"–"+mnEvoHM(C,C.d0+(i+1)*C.S*6e4),fm=B=>med==="exc"?mnPct(val(B)):mnNum(val(B))+" RPM";
    resumo=T.lig?`No dia: motor ligado <b>${mnHM(T.lig)} h</b> · acima do limite <b>${mnHM(T.exc)} h (${mnPct(T.exc/T.lig)})</b> · RPM médio <b>${mnNum(T.rs/T.lig)}</b>${pior&&val(pior[1])>0?` · pior intervalo: <b>${faixa(pior[0])}</b> (${fm(pior[1])})`:""}${melhor&&melhor!==pior?` · melhor: ${faixa(melhor[0])} (${fm(melhor[1])})`:""}`:"Sem motor ligado nesse dia com esses filtros.";}
  let xt="";const passo=h1-h0<=8?1:2;for(let h=h0;h<=h1;h+=passo){const x=pl+(h-h0)/(h1-h0)*PW;xt+=`<line x1="${x}" x2="${x}" y1="${pt+PH}" y2="${pt+PH+4}" style="stroke:var(--line)"/><text x="${x}" y="${pt+PH+18}" text-anchor="middle" font-size="11" fill="currentColor" opacity=".7">${String(h).padStart(2,"0")}h</text>`;}
  g.innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Evolução do RPM ao longo do dia">${eixo}${xt}${extra}<line x1="${pl}" x2="${W-pr}" y1="${pt+PH}" y2="${pt+PH}" style="stroke:var(--muted)" opacity=".5"/></svg>`;
  $("#mnEvoLeg").innerHTML=leg;$("#mnEvoResumo").innerHTML=resumo;}
["#mnEvoDia","#mnEvoVer","#mnEvoInt","#mnEvoMed","#mnEvoFrota"].forEach(id=>$(id).addEventListener("change",mnEvoRender));
$("#mnEvo").addEventListener("toggle",()=>{if($("#mnEvo").open)mnEvoRender();});
function mnHoras(k){'''
R('function mnHoras(k){',JS)
R('''  $("#mnKpis").hidden=false;$("#mnRes").hidden=false;}''','''  $("#mnKpis").hidden=false;$("#mnRes").hidden=false;mnEvoOpcoes();if($("#mnEvo").open)mnEvoRender();}''')
open(p,'w').write(s)
