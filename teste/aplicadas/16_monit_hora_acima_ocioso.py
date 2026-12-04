"""Mudança (04/12/2026): Monit RPM — quadro "Evolução por hora: acima do RPM e motor ocioso", por frente.
- Aparece logo que o monit é importado (não fica recolhido) e não entra no relatório.
- Em cada hora do dia escolhido, por frente, por tipo de frota ou por frente e tipo (seletor "Agrupar"), e o total: minutos acima do limite de RPM (azul) e minutos de motor ocioso
  (verde-petróleo; sem vermelho e amarelo, que parecem erro), somando as frotas da frente. Opção de ver em % do motor ligado. Mesma escala em todas as frentes.
- Motor ocioso igual ao resto do Monit: PARADA com motor ligado, cada leitura vale até a próxima (máx. 10 min), 90 s
  descontados de cada parada. A conta por intervalo (mnEvoCalc) passa a ter o ocioso também (campo oc).
- Usa os filtros de frente e tipo de cima, sem o filtro de horário (o dia inteiro)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

# ---------- CSS ----------
R('.mnevo-in{padding:0 14px 14px;display:flex;flex-direction:column;gap:10px}',
  '.mnevo-in{padding:0 14px 14px;display:flex;flex-direction:column;gap:10px}\n'
  '.mnhr{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);margin:0 0 14px;padding:12px 14px;display:flex;flex-direction:column;gap:10px}'
  '.mnhr-h{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px}.mnhr-h b{font-size:15px}.mnhr-h span{font-size:13px;color:var(--muted)}'
  '.mnhr .filters{margin:0}.mnhr-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(430px,1fr));gap:10px}'
  '@media (max-width:560px){.mnhr-g{grid-template-columns:1fr}}'
  '.mnhr-card{border:1px solid var(--line);border-radius:10px;padding:8px 10px 4px;background:var(--bg)}.mnhr-card svg{display:block;width:100%;height:auto}'
  '.mnhr-ct{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 10px;font-size:12.5px;margin-bottom:2px}.mnhr-ct>b{font-size:14px}.mnhr-ct span{color:var(--muted)}'
  '.mnhr-ct .ac{color:#2f74c8;font-weight:600}.mnhr-ct .oc{color:#1f8a80;font-weight:600}[data-theme="dark"] .mnhr-ct .ac{color:#5aa2f0}[data-theme="dark"] .mnhr-ct .oc{color:#3cc0b3}'
  '.mnhr-tot{border-color:color-mix(in srgb,var(--accent,#3d8ee8) 45%,var(--line))}')

# ---------- HTML ----------
R('      <details class="mnevo" id="mnEvo">',
  '''      <section class="mnhr" id="mnHr">
        <div class="mnhr-h"><b>Evolução por hora: acima do RPM e motor ocioso</b><span>por frente ou por tipo de frota · só na tela, não entra no relatório</span></div>
        <div class="filters mnf">
          <label>Dia<select id="mnHrDia"></select></label>
          <label>Agrupar<select id="mnHrAg"><option value="frente">Por frente</option><option value="tipo">Por tipo de frota</option><option value="frtipo">Por frente e tipo de frota</option></select></label>
          <label>Medida<select id="mnHrMed"><option value="min">Minutos na hora (soma das frotas)</option><option value="pct">% do motor ligado</option></select></label>
        </div>
        <div class="mnevo-leg" id="mnHrLeg"></div>
        <div class="mnhr-g" id="mnHrGraf"></div>
        <p class="note" id="mnHrNota" style="margin:0;font-size:13px;color:var(--muted)"></p>
      </section>
      <details class="mnevo" id="mnEvo">''')

# ---------- JS: ocioso por intervalo na conta da evolução ----------
R('const nb=()=>Array.from({length:NB},()=>({lig:0,exc:0,rs:0,max:0,eqs:new Set()}));',
  'const nb=()=>Array.from({length:NB},()=>({lig:0,exc:0,oc:0,rs:0,max:0,eqs:new Set()}));')
R('  return {d0,d1,S,NB,G,FR,EQ,porEq,lims:',
  '''  /* motor ocioso por intervalo: PARADA com motor ligado, 90 s descontados de cada parada (igual ao resto do Monit) */
  for(const [eq,L0] of porEq){const L=[...L0].sort((a,b)=>a.t-b.t),du=i=>Math.max(0,Math.min(((i+1<L.length?L[i+1].t:L[i].t+60000)-L[i].t)/1000,600));let i=0;
    while(i<L.length){if(L[i].est==="PARADA"&&L[i].lig){let j=i,dur=0;while(j<L.length&&L[j].est==="PARADA"&&L[j].lig){dur+=du(j);j++;}
      if(dur>90){const k=(dur-90)/dur;for(let q=i;q<j;q++){const x=L[q],dd=du(q);if(!dd)continue;const e=Math.min(x.t+dd*1000,d1);let s=Math.max(x.t,d0);if(s>=e)continue;
        const F=FR.get(x.g),Q=EQ.get(eq);if(Q)Q.oc=(Q.oc||0)+(e-s)/1000*k;
        while(s<e){const b=Math.floor((s-d0)/Sms),nx=Math.min(e,d0+(b+1)*Sms),v=(nx-s)/1000*k;G[b].oc+=v;if(F)F[b].oc+=v;if(Q)Q.B[b].oc+=v;s=nx;}}}
      i=j;}else i++;}}
  return {d0,d1,S,NB,G,FR,EQ,porEq,lims:''')

# ---------- JS: quadro por hora ----------
R('''$("#mnEvo").addEventListener("toggle",()=>{if($("#mnEvo").open)mnEvoRender();});''',
  r'''$("#mnEvo").addEventListener("toggle",()=>{if($("#mnEvo").open)mnEvoRender();});
/* evolução por hora, por frente: minutos acima do limite de RPM e minutos de motor ocioso (só na tela) */
const MN_HR_AC="#3d8ee8",MN_HR_OC="#26a69a";/* cores neutras: acima do RPM azul, ocioso verde-petróleo (sem vermelho e amarelo, a pedido do usuário) */
function mnHrRender(){const box=$("#mnHr");if(!box||!MN.rows.length)return;const sel=$("#mnHrDia"),v=sel.value,de=+$("#mnDe").value,ate=+$("#mnAte").value;
  const ds=[...new Map(MN.rows.filter(r=>mnEhFrente(r.g)).map(r=>[mnDiaKey(r.t),mnDia(r.t)])).entries()].filter(([k])=>k>=de&&k<=ate).sort((a,b)=>a[0]-b[0]);
  sel.innerHTML=ds.map(([k,l])=>`<option value="${k}">${l}</option>`).join("");if(ds.some(([k])=>String(k)===v))sel.value=v;else if(ds.length)sel.value=String(ds[ds.length-1][0]);
  const g=$("#mnHrGraf"),vazio=t=>{g.innerHTML=`<p class="hint" style="padding:8px 2px">${t}</p>`;$("#mnHrLeg").innerHTML="";$("#mnHrNota").textContent="";};
  if(!ds.length)return vazio("Sem leituras nesse período.");
  const C=mnEvoCalc(+sel.value,60),pct=$("#mnHrMed").value==="pct",hrs=[];C.G.forEach((B,h)=>{if(B.lig>0)hrs.push(h);});
  if(!hrs.length)return vazio("Sem motor ligado nesse dia com esses filtros.");
  const HS=[];for(let h=hrs[0];h<=hrs[hrs.length-1];h++)HS.push(h);const hh=h=>String(h).padStart(2,"0");
  const frs=[...C.FR.keys()].filter(f=>C.FR.get(f).some(B=>B.lig>0)).sort((a,b)=>a.localeCompare(b,"pt",{numeric:true}));
  /* grupos dos gráficos: por frente (soma das leituras da frente), por tipo de frota ou por frente e tipo (soma das frotas) */
  const ag=$("#mnHrAg").value;let grupos;
  if(ag==="tipo"||ag==="frtipo"){const M=new Map();for(const [eq,Q] of C.EQ){if(!Q.lig)continue;const k=ag==="tipo"?Q.tipo:Q.g+"|"+Q.tipo;let x=M.get(k);
      if(!x){x={nome:ag==="tipo"?mnTipoTxt(Q.tipo):String(Q.g)+" · "+mnTipoTxt(Q.tipo),g:Q.g,tipo:Q.tipo,B:Array.from({length:C.NB},()=>({lig:0,exc:0,oc:0,eqs:new Set()}))};M.set(k,x);}
      Q.B.forEach((b,i)=>{if(!b.lig&&!b.oc)return;const t=x.B[i];t.lig+=b.lig;t.exc+=b.exc;t.oc+=b.oc;if(b.lig)t.eqs.add(eq);});}
    grupos=[...M.values()].sort((a,b)=>(ag==="tipo"?0:String(a.g).localeCompare(String(b.g),"pt",{numeric:true}))||mnTipoTxt(a.tipo).localeCompare(mnTipoTxt(b.tipo),"pt")).map(x=>[x.nome,x.B]);}
  else grupos=frs.map(f=>[f,C.FR.get(f)]);
  const val=(B,k)=>!B||!B.lig?0:pct?B[k]/B.lig*100:B[k]/60;
  const teto=m=>{if(pct)return m>50?100:m>25?50:25;const P=[10,20,30,60,90,120,180,240,300,360,480,600,900,1200,1800];return P.find(x=>x>=m*1.05)||Math.ceil(m/600)*600;};
  const fmtV=x=>pct?Math.round(x)+"%":String(Math.round(x));
  const graf=(Bs,ymax,rot)=>{const W=560,H=200,pl=36,pr=10,pt=18,pb=20,PW=W-pl-pr,PH=H-pt-pb,gw=PW/HS.length,Y=x=>pt+PH-Math.min(x,ymax)/ymax*PH;let o="";
    for(const t of [0,ymax/4,ymax/2,ymax*3/4,ymax])o+=`<line x1="${pl}" x2="${W-pr}" y1="${Y(t).toFixed(1)}" y2="${Y(t).toFixed(1)}" style="stroke:var(--line)" ${t%(ymax/2)?'stroke-dasharray="2 4"':""}/>`+(t%(ymax/2)?"":`<text x="${pl-4}" y="${(Y(t)+3).toFixed(1)}" text-anchor="end" font-size="9.5" fill="currentColor" opacity=".65">${fmtV(t)}</text>`);
    const P=[];HS.forEach((h,i)=>{const c=pl+i*gw+gw/2,B=Bs[h];o+=`<text x="${c.toFixed(1)}" y="${H-6}" text-anchor="middle" font-size="9.5" fill="currentColor" opacity=".65">${hh(h)}</text>`;
      P.push(B&&B.lig?{h,c,B,a:val(B,"exc"),z:val(B,"oc")}:null);});
    /* linha quebra nas horas sem motor ligado */
    const linha=(k,cor)=>{let r="",cur=[];const fecha=()=>{if(cur.length>1)r+=`<polyline points="${cur.join(" ")}" fill="none" style="stroke:${cor}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>`;cur=[];};
      for(const q of P){if(!q){fecha();continue;}cur.push(`${q.c.toFixed(1)},${Y(q[k]).toFixed(1)}`);}fecha();return r;};
    o+=linha("z",MN_HR_OC)+linha("a",MN_HR_AC);
    const num=gw>=26;for(const q of P){if(!q)continue;const ya=Y(q.a),yz=Y(q.z),perto=Math.round(q.a)>0&&Math.round(q.z)>0&&Math.abs(ya-yz)<11,aCima=ya<=yz;
      const tt=`${rot} · ${hh(q.h)}h · ${q.B.eqs.size} frota${q.B.eqs.size>1?"s":""} · operando ${Math.round(q.B.lig/60)} min · acima do limite ${Math.round(q.B.exc/60)} min (${mnPct(q.B.exc/q.B.lig)}) · motor ocioso ${Math.round(q.B.oc/60)} min (${mnPct(q.B.oc/q.B.lig)})`;
      const rot2=(v,y,cor,emBaixo)=>num&&Math.round(v)>0?`<text x="${q.c.toFixed(1)}" y="${(emBaixo?Math.min(pt+PH-2,y+12):y-5).toFixed(1)}" text-anchor="middle" font-size="9" font-weight="600" style="fill:${cor}">${fmtV(v)}</text>`:"";
      o+=`<g><title>${tt}</title><rect x="${(q.c-gw/2).toFixed(1)}" y="${pt}" width="${gw.toFixed(1)}" height="${PH}" fill="transparent"/>`+
        `<circle cx="${q.c.toFixed(1)}" cy="${yz.toFixed(1)}" r="3" style="fill:${MN_HR_OC}"/><circle cx="${q.c.toFixed(1)}" cy="${ya.toFixed(1)}" r="3" style="fill:${MN_HR_AC}"/>`+
        rot2(q.a,ya,MN_HR_AC,perto&&!aCima)+rot2(q.z,yz,MN_HR_OC,perto&&aCima)+`</g>`;}
    return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${rot}: ${pct?"% do motor ligado":"minutos"} acima do limite e de motor ocioso por hora">${o}</svg>`;};
  const soma=Bs=>HS.reduce((t,h)=>{const B=Bs[h];if(B){t.lig+=B.lig;t.exc+=B.exc;t.oc+=B.oc;}return t;},{lig:0,exc:0,oc:0});
  const pior=(Bs,k)=>{let m=null;for(const h of HS){const B=Bs[h];if(B&&B.lig&&B[k]>0&&(!m||val(B,k)>val(m.B,k)))m={h,B};}return m?`${hh(m.h)}h (${pct?mnPct(m.B[k]/m.B.lig):Math.round(m.B[k]/60)+" min"})`:"—";};
  const cab=(nome,Bs,cls)=>{const T=soma(Bs),n=new Set(HS.flatMap(h=>Bs[h]?[...Bs[h].eqs]:[])).size;
    return `<div class="mnhr-ct"><b>${esc(nome)}</b><span>${n} equip. · operando ${mnHM(T.lig)} h</span><span class="ac">acima ${mnHM(T.exc)} h (${mnPct(T.lig?T.exc/T.lig:0)})</span><span class="oc">ocioso ${mnHM(T.oc)} h (${mnPct(T.lig?T.oc/T.lig:0)})</span><span>pior hora: acima ${pior(Bs,"exc")} · ocioso ${pior(Bs,"oc")}</span></div>`;};
  let mx=0;for(const [,F] of grupos){for(const h of HS)mx=Math.max(mx,val(F[h],"exc"),val(F[h],"oc"));}const yF=teto(mx||1);
  let mxT=0;for(const h of HS)mxT=Math.max(mxT,val(C.G[h],"exc"),val(C.G[h],"oc"));
  const totNome=ag==="frente"?"Todas as frentes":ag==="tipo"?"Todos os tipos":"Total";
  g.innerHTML=(grupos.length>1?`<div class="mnhr-card mnhr-tot">${cab(totNome,C.G)}${graf(C.G,teto(mxT||1),totNome)}</div>`:"")+
    grupos.map(([nome,F])=>`<div class="mnhr-card">${cab(nome,F)}${graf(F,yF,esc(nome))}</div>`).join("");
  $("#mnHrLeg").innerHTML=`<span><i style="background:${MN_HR_AC};height:4px;vertical-align:3px"></i>${pct?"% do motor ligado":"minutos"} acima do limite de RPM</span><span><i style="background:${MN_HR_OC};height:4px;vertical-align:3px"></i>${pct?"% do motor ligado":"minutos"} de motor ocioso</span>`;
  const T=soma(C.G);$("#mnHrNota").textContent=`No dia ${$("#mnHrDia").selectedOptions[0]?.textContent||""}: acima do limite ${mnHM(T.exc)} h (${mnPct(T.lig?T.exc/T.lig:0)}) · motor ocioso ${mnHM(T.oc)} h (${mnPct(T.lig?T.oc/T.lig:0)}) · ${pct?"% de cada hora sobre o motor ligado naquela hora":"soma dos minutos de todas as frotas da frente em cada hora"} · os gráficos usam a mesma escala para comparar (o total tem a sua) · usa os filtros de frente e tipo de cima, o dia inteiro (sem o filtro de horário) · ocioso = parada com motor ligado, 90 s descontados de cada parada · passe o mouse na hora para ver os detalhes.`;}
try{const a=localStorage.getItem("molh_monit_hrag");if(["frente","tipo","frtipo"].includes(a))$("#mnHrAg").value=a;}catch(e){}
["#mnHrDia","#mnHrMed","#mnHrAg"].forEach(id=>$(id).addEventListener("change",()=>{if(id==="#mnHrAg")try{localStorage.setItem("molh_monit_hrag",$("#mnHrAg").value);}catch(e){}mnHrRender();}));''')
R('mnEvoOpcoes();if($("#mnEvo").open)mnEvoRender();}','mnEvoOpcoes();if($("#mnEvo").open)mnEvoRender();mnHrRender();}')
open(p,'w').write(s)
