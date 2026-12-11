"""Aplicada no oficial em 11/12/2026 (criada em 09/12/2026, pedido do usuário): Monit RPM › quadro **"Evolução por máquina da frente"**.
- Escolhe a frente e vê todas as máquinas dela de uma vez (sem o corte das 4 principais), cada uma com a evolução no
  período De/Até do monit: por dia (padrão), por turno (A 07–15, B 15–23, C 23–07, pelo dia em que começa) ou por hora.
- Medidas: % do motor ligado acima do limite (padrão; linha tracejada = média da máquina no período), horas operando ×
  acima do limite (mesmo desenho do gráfico por frente) ou RPM máximo (vermelho quando passou do limite).
- Mesma escala em todas as máquinas da frente; cartão "Total da frente" primeiro; máquinas da que mais passou do limite
  para a que menos passou; pior período de cada uma; clique no número abre o detalhe da máquina; "Ver tabela".
- 11/12/2026: clicar no cartão da máquina (fora do número) abre, acima dos cartões, o **gráfico de linhas** da evolução
  dela no período escolhido: % acima do limite (com a linha da frente e a média da máquina), horas operando e acima do
  limite, ou RPM máximo e RPM médio com a linha do limite, conforme a Medida. Passar o mouse mostra os números do
  período; "Abrir detalhe" e "Fechar" no topo do gráfico; o cartão escolhido fica marcado.
- Mesmas regras de tempo e de limite do resto da aba (só motor ligado, leitura vale até a próxima, máx. 10 min, limite
  dos Parâmetros ou fixo, frotas na BASE/MAQNELSON fora). Usa De/Até e tipo de equipamento; ignora o filtro de horário.
  Só na tela: não entra no relatório do WhatsApp."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

R('''          <p class="note" style="margin:0;color:var(--muted);font-size:12.5px">Usa a frente e o equipamento escolhidos acima e mostra as horas do dia que têm leitura, sem o filtro de horário. Só motor ligado; cada leitura vale até a próxima (máx. 10 min). Passe o mouse nas barras para ver os detalhes.</p>
        </div>
      </details>''','''          <p class="note" style="margin:0;color:var(--muted);font-size:12.5px">Usa a frente e o equipamento escolhidos acima e mostra as horas do dia que têm leitura, sem o filtro de horário. Só motor ligado; cada leitura vale até a próxima (máx. 10 min). Passe o mouse nas barras para ver os detalhes.</p>
        </div>
      </details>
      <details class="mnevo" id="mnMaq">
        <summary>Evolução por máquina da frente <span class="note">todas as máquinas de uma frente, por dia, turno ou hora · só para ver, não entra no relatório</span></summary>
        <div class="mnevo-in">
          <div class="filters mnf">
            <label>Frente<select id="mnMaqFr"></select></label>
            <label>Período<select id="mnMaqPer"><option value="dia" selected>Por dia</option><option value="turno">Por turno (A, B, C)</option><option value="hora">Por hora</option></select></label>
            <label>Medida<select id="mnMaqMed"><option value="pct" selected>% do motor ligado acima do limite</option><option value="min">Horas operando e acima do limite</option><option value="max">RPM máximo</option></select></label>
          </div>
          <p class="note" id="mnMaqResumo" style="margin:0;font-size:13.5px"></p>
          <div class="mnevo-leg" id="mnMaqLeg"></div>
          <div class="tablebox mnevo-g" id="mnMaqGraf"></div>
          <details id="mnMaqTabD"><summary style="cursor:pointer;font-size:13px">Ver tabela</summary><div class="tablebox" style="margin-top:6px;overflow:auto"><table id="mnMaqTab"></table></div></details>
          <p class="note" style="margin:0;color:var(--muted);font-size:12.5px">Todas as máquinas da frente, da que mais passou do limite para a que menos passou, na mesma escala. Usa os dias De/Até e o tipo de equipamento escolhidos acima, sem o filtro de horário. Só motor ligado; cada leitura vale até a próxima (máx. 10 min); limite de RPM igual ao do resto da aba. Turno pelo dia em que começa (C = 23h às 07h). Clique no cartão da máquina para ver o gráfico de linhas dela, ou no número para abrir o detalhe; passe o mouse nas barras e nas linhas para ver os números.</p>
        </div>
      </details>''')

# redesenha junto com o resto da aba quando os filtros mudam
R('.mnevo-card{border:1px solid var(--line);border-radius:10px;padding:8px 10px;background:var(--bg)}','.mnevo-card{border:1px solid var(--line);border-radius:10px;padding:8px 10px;background:var(--bg)}#mnMaqGraf .mnevo-card[data-mnmaqsel]{cursor:pointer}#mnMaqGraf .mnevo-card[data-mnmaqsel]:hover{border-color:var(--accent,#1f6fd1)}#mnMaqGraf .mnevo-card.sel{border-color:var(--accent,#1f6fd1);box-shadow:0 0 0 2px var(--accent,#1f6fd1) inset}.mnmaq-linha{position:relative;border:1px solid var(--accent,#1f6fd1);border-radius:10px;padding:10px 12px;margin-bottom:10px;background:var(--surface-2,var(--bg))}.mnmaq-lh{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;margin-bottom:6px;font-size:13px}.mnmaq-lh .btn{padding:4px 10px;font-size:13px}.mnmaq-tip{position:absolute;pointer-events:none;z-index:5;background:var(--surface,#fff);color:var(--fg);border:1px solid var(--line);border-radius:8px;padding:6px 9px;font-size:12.5px;line-height:1.45;box-shadow:0 4px 14px rgba(0,0,0,.25);white-space:nowrap}.mnmaq-tip i{display:inline-block;width:10px;height:3px;border-radius:2px;margin-right:6px;vertical-align:3px}')
R('mnEvoOpcoes();if($("#mnEvo").open)mnEvoRender();mnHrRender();}','mnEvoOpcoes();if($("#mnEvo").open)mnEvoRender();mnHrRender();if($("#mnMaq").open)mnMaqRender();}')

R('$("#mnEvo").addEventListener("toggle",()=>{if($("#mnEvo").open)mnEvoRender();});','''$("#mnEvo").addEventListener("toggle",()=>{if($("#mnEvo").open)mnEvoRender();});
/* ---------- Evolução por máquina da frente: todas as máquinas de uma frente, por dia, turno ou hora, no período De/Até ---------- */
const MN_MAQ_PER={dia:{S:864e5,off:0,nome:"dia"},turno:{S:288e5,off:-36e5,nome:"turno"},hora:{S:36e5,off:0,nome:"hora"}};
try{const v=JSON.parse(localStorage.getItem("molh_monit_maq")||"{}");if(MN_MAQ_PER[v.per])$("#mnMaqPer").value=v.per;if(["pct","min","max"].includes(v.med))$("#mnMaqMed").value=v.med;}catch(e){}
function mnMaqOpcoes(){const sel=$("#mnMaqFr"),frs=[...new Set(MN.rows.filter(r=>mnConta(r)).map(r=>r.g))].sort((a,b)=>a.localeCompare(b,"pt",{numeric:true}));
  const fil=$("#mnFrente").value;let v=sel.value;if(fil&&fil!==MN.maqFil){v=fil;}MN.maqFil=fil;
  sel.innerHTML=frs.map(f=>`<option value="${esc(f)}">${esc(f)}</option>`).join("");sel.value=frs.includes(v)?v:(frs[0]||"");}
function mnMaqCalc(){mnAplicaLims();const per=$("#mnMaqPer").value,P=MN_MAQ_PER[per]||MN_MAQ_PER.dia,fr=$("#mnMaqFr").value,tp=$("#mnTipo").value,de=+$("#mnDe").value,ate=+$("#mnAte").value;
  const k2t=(k,mais)=>new Date(Math.floor(k/10000),Math.floor(k/100)%100-1,k%100+(mais||0)).getTime(),D0=k2t(de),D1=k2t(ate,1),o=D0+P.off,NB=Math.ceil((D1-o)/P.S);
  const nb=()=>Array.from({length:NB},()=>({lig:0,exc:0,max:0,ls:null}));const F=nb(),EQ=new Map(),porEq=new Map();
  for(const r of MN.rows){if(!mnConta(r)||r.g!==fr||(tp&&r.tipo!==tp))continue;(porEq.get(r.eq)||porEq.set(r.eq,[]).get(r.eq)).push(r);}
  for(const [eq,L0] of porEq){const L=[...L0].sort((a,b)=>a.t-b.t);
    for(let i=0;i<L.length;i++){const x=L[i],dur=Math.max(0,Math.min(((i+1<L.length?L[i+1].t:x.t+60000)-x.t)/1000,600));
      if(!x.lig||!dur)continue;const e=Math.min(x.t+dur*1000,D1);let s=Math.max(x.t,D0);if(s>=e)continue;
      let Q=EQ.get(eq);if(!Q){Q={tipo:x.tipo,ls:new Set(),lig:0,exc:0,max:0,tmax:0,B:nb()};EQ.set(eq,Q);}
      const sd=(e-s)/1000,ac=x.rpm>x.lim;Q.ls.add(x.lim);Q.lig+=sd;if(ac)Q.exc+=sd;if(x.rpm>Q.max){Q.max=x.rpm;Q.tmax=x.t;}
      while(s<e){const b=Math.floor((s-o)/P.S),nx=Math.min(e,o+(b+1)*P.S),sec=(nx-s)/1000;
        for(const B of [F[b],Q.B[b]]){B.lig+=sec;if(ac)B.exc+=sec;if(x.rpm>B.max)B.max=x.rpm;B.rs=(B.rs||0)+x.rpm*sec;}(Q.B[b].ls||(Q.B[b].ls=new Set())).add(x.lim);s=nx;}}}
  for(const Q of EQ.values()){Q.limVaria=Q.ls.size>1;Q.lim=Math.max(...Q.ls);Q.limR=mnLimRot(Q.ls);}
  return {fr,per,o,S:P.S,NB,F,EQ};}
/* rótulos do período: curto (eixo), dia (segunda linha no turno) e longo (dica) */
function mnMaqRot(C,b){const t=C.o+b*C.S,d=new Date(t),dd=String(d.getDate()).padStart(2,"0")+"/"+String(d.getMonth()+1).padStart(2,"0"),h=d.getHours();
  if(C.per==="turno"){const T=h===7?"A":h===15?"B":"C",hs={A:"07h–15h",B:"15h–23h",C:"23h–07h"}[T];return {c:T,d:T==="A"?dd:"",l:`Turno ${T} de ${dd} (${hs})`,dia:dd};}
  if(C.per==="hora"){const hh=String(h).padStart(2,"0");return {c:h===0?dd:"",d:"",l:`${dd} · ${hh}:00–${hh}:59`,dia:dd};}
  return {c:dd,d:"",l:mnDia(t),dia:dd};}
const mnMaqTopo=(v,passos)=>{for(const p of passos)if(v<=p)return p;return passos[passos.length-1];};
function mnMaqRender(){const g=$("#mnMaqGraf");if(!g)return;
  try{localStorage.setItem("molh_monit_maq",JSON.stringify({per:$("#mnMaqPer").value,med:$("#mnMaqMed").value}));}catch(e){}
  const vazio=t=>{g.innerHTML=`<p class="hint" style="padding:12px">${t}</p>`;$("#mnMaqLeg").innerHTML="";$("#mnMaqResumo").textContent="";$("#mnMaqTab").innerHTML="";};
  if(!MN.rows.length)return vazio("Importe o monit para ver a evolução.");
  mnMaqOpcoes();if(!$("#mnMaqFr").value)return vazio("Nenhuma frente com leituras.");
  const C=mnMaqCalc(),med=$("#mnMaqMed").value,bs=[];C.F.forEach((B,b)=>{if(B.lig>0)bs.push(b);});
  if(!bs.length)return vazio("Sem motor ligado nessa frente com esses filtros.");
  const IX=[];for(let b=bs[0];b<=bs[bs.length-1];b++)IX.push(b);const n=IX.length,R=IX.map(b=>mnMaqRot(C,b));
  const eqs=[...C.EQ.entries()].filter(([,q])=>q.lig>0).sort((a,b)=>b[1].exc-a[1].exc||b[1].lig-a[1].lig);
  const pc=B=>B&&B.lig>0?B.exc/B.lig:null,limTxt=q=>q&&!q.limVaria?"de "+mnNum(q.lim)+" RPM":"do limite";
  /* mesma escala para todas as máquinas da frente */
  let top=1,bot=0;
  if(med==="pct"){let m=0;for(const [,q] of eqs)for(const b of IX){const v=pc(q.B[b]);if(v!=null&&q.B[b].lig>=300)m=Math.max(m,v);}top=mnMaqTopo(Math.max(m,.05),[.05,.1,.2,.25,.4,.5,.75,1]);}
  else if(med==="min"){let m=0;for(const [,q] of eqs)for(const b of IX)m=Math.max(m,q.B[b].lig/3600);top=mnMaqTopo(Math.max(m,.25),[.25,.5,1,2,4,6,8,12,16,20,24]);}
  else{let m=0,mi=Infinity;for(const [,q] of eqs){m=Math.max(m,q.max,q.limVaria?0:q.lim);mi=Math.min(mi,q.limVaria?Infinity:q.lim);for(const b of IX)if(q.B[b].lig>0)mi=Math.min(mi,q.B[b].max);}
    top=Math.ceil(m/250)*250||2500;bot=isFinite(mi)?Math.max(0,Math.floor(mi*.9/250)*250):0;if(top-bot<500)bot=Math.max(0,top-500);}
  /* em horas, o total da frente soma as máquinas: escala própria */
  const topTot=med==="min"?mnMaqTopo(Math.max(.25,...IX.map(b=>C.F[b].lig/3600)),[.25,.5,1,2,4,6,8,12,16,20,24,36,48,72,96,120,144,168,192,240,360,480]):top;
  const W=460,H=C.per==="turno"?160:150,pl=36,pr=8,pt=14,pb=C.per==="turno"?30:20,PW=W-pl-pr,PH=H-pt-pb,bw=PW/n,Y=v=>pt+PH-Math.max(0,Math.min(1,(v-bot)/(top-bot)))*PH;
  const eixo=v=>med==="pct"?Math.round(v*100)+"%":med==="min"?(top<=1?Math.round(v*60)+" min":(Number.isInteger(v)?v:v.toLocaleString("pt-BR"))+" h"):mnNum(v);
  const graf=(Bs,q,rot)=>{const sv=top;if(!q)top=topTot;let o="";for(const v of [bot,(bot+top)/2,top])o+=`<line x1="${pl}" x2="${W-pr}" y1="${Y(v)}" y2="${Y(v)}" style="stroke:var(--line)"/><text x="${pl-4}" y="${Y(v)+3}" text-anchor="end" font-size="9.5" fill="currentColor" opacity=".65">${eixo(v)}</text>`;
    const passo=Math.max(1,Math.ceil(n/(C.per==="hora"?n:16)));
    IX.forEach((b,i)=>{const x=pl+i*bw,B=Bs[b],r=R[i];
      if(C.per==="turno"){if(bw>=9)o+=`<text x="${x+bw/2}" y="${H-17}" text-anchor="middle" font-size="9" fill="currentColor" opacity=".65">${r.c}</text>`;if(r.d)o+=`<text x="${x+1}" y="${H-5}" font-size="9.5" fill="currentColor" opacity=".75">${r.d}</text>`;}
      else if(r.c&&(C.per==="hora"||i%passo===0))o+=`<text x="${C.per==="hora"?x+1:x+bw/2}" y="${H-6}" ${C.per==="hora"?"":'text-anchor="middle"'} font-size="9.5" fill="currentColor" opacity=".65">${r.c}</text>`;
      if(C.per!=="dia"&&r.d!==undefined&&(C.per==="hora"?r.c:r.d))o+=`<line x1="${x}" x2="${x}" y1="${pt}" y2="${pt+PH}" style="stroke:var(--line)" stroke-dasharray="2 3"/>`;
      if(!B||!B.lig)return;const w=Math.max(1.5,bw*(C.per==="hora"?.85:.7)),bx=x+(bw-w)/2,v=pc(B);
      const tt=`${rot} · ${r.l} · operando ${mnHM(B.lig)} h · acima ${limTxt(q)} ${mnHM(B.exc)} h (${mnPct(v)}) · máx. ${mnNum(B.max)} RPM`;
      if(med==="pct"){o+=`<g><title>${tt}</title><rect x="${bx}" y="${Y(v)}" width="${w}" height="${pt+PH-Y(v)}" rx="${bw>6?2:0}" style="fill:var(--late)" opacity="${B.lig<1800?.45:1}"/>`+
          (bw>=24&&v>0?`<text x="${x+bw/2}" y="${Y(v)-3}" text-anchor="middle" font-size="9" fill="currentColor" opacity=".85">${Math.round(v*100)}%</text>`:"")+`</g>`;}
      else if(med==="min"){const ol=B.lig/3600,ex=B.exc/3600;o+=`<g><title>${tt}</title><rect x="${bx}" y="${Y(ol)}" width="${w}" height="${pt+PH-Y(ol)}" rx="${bw>6?2:0}" style="fill:var(--sky,#5fa8f0)" opacity=".45"/>${ex>0?`<rect x="${bx}" y="${Y(ex)}" width="${w}" height="${pt+PH-Y(ex)}" rx="${bw>6?2:0}" style="fill:var(--late)"/>`:""}`+
          (bw>=24?`<text x="${x+bw/2}" y="${Y(ol)-3}" text-anchor="middle" font-size="9" fill="currentColor" ${B.exc>0?'style="fill:var(--late);font-weight:600"':'opacity=".8"'}>${mnNum(B.max)}</text>`:"")+`</g>`;}
      else{const lb=B.ls?Math.max(...B.ls):(q?q.lim:Infinity),passou=B.exc>0||B.max>lb;o+=`<g><title>${tt}</title><rect x="${bx}" y="${Y(B.max)}" width="${w}" height="${pt+PH-Y(B.max)}" rx="${bw>6?2:0}" style="fill:${passou?"var(--late)":"var(--sky,#5fa8f0)"}" opacity="${passou?1:.6}"/>`+
          (bw>=30?`<text x="${x+bw/2}" y="${Y(B.max)-3}" text-anchor="middle" font-size="9" fill="currentColor" opacity=".85">${mnNum(B.max)}</text>`:"")+`</g>`;}});
    if(med==="pct"&&q&&q.lig){const m=q.exc/q.lig;o+=`<g><title>${rot} · média no período: ${mnPct(m)}</title><line x1="${pl}" x2="${W-pr}" y1="${Y(m)}" y2="${Y(m)}" style="stroke:currentColor" stroke-width="1.2" stroke-dasharray="5 4" opacity=".55"/></g>`;}
    if(med==="max"&&q&&!q.limVaria)o+=`<g><title>Limite ${mnNum(q.lim)} RPM</title><line x1="${pl}" x2="${W-pr}" y1="${Y(q.lim)}" y2="${Y(q.lim)}" style="stroke:var(--late)" stroke-width="1.2" stroke-dasharray="5 4" opacity=".8"/></g>`;
    top=sv;return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${rot}: evolução por ${MN_MAQ_PER[C.per].nome}">${o}</svg>`;};
  const pior=Bs=>{let bb=null,bv=-1;for(const b of IX){const B=Bs[b];if(B&&B.lig>=1800){const v=B.exc/B.lig;if(v>bv){bv=v;bb=b;}}}return bb==null||bv<=0?"":`pior ${MN_MAQ_PER[C.per].nome}: ${mnMaqRot(C,bb).l.replace(/ \\(.*\\)$/,"")} (${mnPct(bv)})`;};
  const tot=eqs.reduce((a,[,q])=>({lig:a.lig+q.lig,exc:a.exc+q.exc,max:Math.max(a.max,q.max)}),{lig:0,exc:0,max:0});
  $("#mnMaqResumo").innerHTML=`<b>${esc(C.fr)}</b> · ${eqs.length} máquina${eqs.length>1?"s":""} · ${R[0].l.replace(/ \\(.*\\)$/,"")} a ${R[n-1].l.replace(/ \\(.*\\)$/,"")} · operando ${mnHM(tot.lig)} h · acima do limite <b>${mnHM(tot.exc)} h (${mnPct(tot.lig?tot.exc/tot.lig:0)})</b>${pior(C.F)?" · "+pior(C.F):""}`;
  $("#mnMaqLeg").innerHTML=med==="pct"?`<span><i style="background:var(--late)"></i>% do motor ligado acima do limite no ${MN_MAQ_PER[C.per].nome}</span><span><i style="background:var(--late);opacity:.45"></i>menos de 30 min ligado</span><span><i style="background:none;border-top:2px dashed currentColor;height:0;opacity:.55"></i>média da máquina no período</span>`
    :med==="min"?`<span><i style="background:var(--sky,#5fa8f0);opacity:.45"></i>horas operando</span><span><i style="background:var(--late)"></i>horas acima do limite</span><span>número em cima = RPM máximo (vermelho se passou do limite)</span>`
    :`<span><i style="background:var(--late)"></i>RPM máximo acima do limite</span><span><i style="background:var(--sky,#5fa8f0);opacity:.6"></i>RPM máximo dentro do limite</span><span><i style="background:none;border-top:2px dashed var(--late);height:0"></i>limite da máquina</span>`;
  if(MN.maqSel&&!C.EQ.has(MN.maqSel))MN.maqSel=null;
  g.innerHTML=(MN.maqSel?mnMaqLinhaHTML(C,IX,R,MN.maqSel,med):"")+`<div class="mnevo-cards"><div class="mnevo-card mnevo-tot"><div class="mnevo-ct"><b>Total da frente</b>${med==="min"?`<span style="color:var(--muted)">soma das máquinas · escala própria</span>`:""}<span>oper. ${mnHM(tot.lig)} h · <b style="color:var(--late)">acima ${mnHM(tot.exc)} h (${mnPct(tot.lig?tot.exc/tot.lig:0)})</b> · máx ${mnNum(tot.max)}</span></div>${graf(C.F,null,esc(C.fr))}</div>`+
    eqs.map(([k,q])=>`<div class="mnevo-card${MN.maqSel===k?" sel":""}" data-mnmaqsel="${esc(k)}" title="Clique para ver o gráfico de linhas de ${esc(k)}"><div class="mnevo-ct"><button type="button" class="lk" data-mneq="${esc(k)}">${esc(k)}</button><span>${esc(mnTipoTxt(q.tipo))} · limite ${q.limR}</span><span>oper. ${mnHM(q.lig)} h · <b style="color:var(--late)">acima ${mnHM(q.exc)} h (${mnPct(q.exc/q.lig)})</b> · máx ${mnNum(q.max)}</span>${pior(q.B)?`<span style="color:var(--muted)">${pior(q.B)}</span>`:""}</div>${graf(q.B,q,esc(k))}</div>`).join("")+`</div>`;
  /* tabela: máquina × período, na medida escolhida */
  const cel=B=>!B||!B.lig?'<td style="color:var(--muted)">—</td>':med==="pct"?`<td${B.exc>0?' style="color:var(--late)"':""}>${mnPct(B.exc/B.lig)}</td>`:med==="min"?`<td>${mnHM(B.exc)} <span style="color:var(--muted)">/ ${mnHM(B.lig)}</span></td>`:`<td${B.exc>0?' style="color:var(--late)"':""}>${mnNum(B.max)}</td>`;
  const tit=med==="pct"?"% acima do limite":med==="min"?"horas acima / operando":"RPM máximo";
  $("#mnMaqTab").innerHTML=n>72?`<tr><td>São ${n} horas: abra a tabela por dia ou por turno.</td></tr>`:
    `<thead><tr><th>Máquina (${tit})</th>${R.map(r=>`<th>${C.per==="turno"?r.dia+" "+r.c:C.per==="hora"?r.l.replace(/:00–.*$/,"h"):r.c}</th>`).join("")}<th>No período</th></tr></thead><tbody>`+
    [["Total da frente",{B:C.F,lig:tot.lig,exc:tot.exc,max:tot.max},true]].concat(eqs.map(([k,q])=>[k,q,false])).map(([k,q,t])=>`<tr${t?' style="font-weight:600"':""}><td>${t?k:`<button type="button" class="lk" data-mneq="${esc(k)}">${esc(k)}</button>`}</td>${IX.map(b=>cel(q.B[b])).join("")}${cel({lig:q.lig,exc:q.exc,max:q.max})}</tr>`).join("")+`</tbody>`;}
$("#mnMaq").addEventListener("toggle",()=>{if($("#mnMaq").open)mnMaqRender();});
/* gráfico de linhas de uma máquina (abre ao clicar no cartão dela) */
function mnMaqLinhaHTML(C,IX,R,k,med){const q=C.EQ.get(k),n=IX.length,per=MN_MAQ_PER[C.per].nome;
  const pc=B=>B&&B.lig>0?B.exc/B.lig:null,serie=f=>IX.map(b=>{const B=q.B[b];return B&&B.lig>0?f(B):null;});let S,fmt,eixo,bot=0,top,ref=null,tit;
  if(med==="pct"){const fr=IX.map(b=>pc(C.F[b]));S=[{n:"% acima do limite",c:"var(--late)",v:serie(B=>B.exc/B.lig),w:2.5},{n:"Total da frente",c:"currentColor",v:fr,w:1.5,o:.55,dash:"5 4"}];
    const m=Math.max(.05,...S.flatMap(x=>x.v).filter(v=>v!=null));top=mnMaqTopo(m,[.05,.1,.2,.25,.4,.5,.75,1]);fmt=v=>v==null?"—":mnPct(v);eixo=v=>Math.round(v*100)+"%";ref={v:q.exc/q.lig,n:"média da máquina"};tit="% do motor ligado acima do limite";}
  else if(med==="min"){S=[{n:"Horas operando",c:"var(--sky,#5fa8f0)",v:serie(B=>B.lig/3600),w:2.5},{n:"Horas acima do limite",c:"var(--late)",v:serie(B=>B.exc/3600),w:2.5}];
    const m=Math.max(.25,...S.flatMap(x=>x.v).filter(v=>v!=null));top=mnMaqTopo(m,[.25,.5,1,2,4,6,8,12,16,20,24]);fmt=v=>v==null?"—":mnHM(v*3600)+" h";eixo=v=>top<=1?Math.round(v*60)+" min":(Number.isInteger(v)?v:v.toLocaleString("pt-BR"))+" h";tit="horas operando e acima do limite";}
  else{S=[{n:"RPM máximo",c:"var(--late)",v:serie(B=>B.max),w:2.5},{n:"RPM médio (motor ligado)",c:"var(--sky,#5fa8f0)",v:serie(B=>B.rs/B.lig),w:2.5}];
    const vs=S.flatMap(x=>x.v).filter(v=>v!=null).concat(q.limVaria?[]:[q.lim]);top=Math.ceil(Math.max(...vs)/250)*250;bot=Math.max(0,Math.floor(Math.min(...vs)*.9/250)*250);if(top-bot<500)bot=Math.max(0,top-500);
    fmt=v=>v==null?"—":mnNum(v)+" RPM";eixo=v=>mnNum(v);if(!q.limVaria)ref={v:q.lim,n:"limite "+mnNum(q.lim)+" RPM",c:"var(--late)"};tit="RPM máximo e RPM médio com motor ligado";}
  const W=980,H=280,pl=52,pr=150,pt=16,pb=C.per==="turno"?34:24,PW=W-pl-pr,PH=H-pt-pb,X=i=>pl+(n===1?PW/2:PW*i/(n-1)),Y=v=>pt+PH-Math.max(0,Math.min(1,(v-bot)/(top-bot)))*PH;
  /* marcas do eixo em passos redondos (1, 2, 2,5 ou 5 × 10^k) */
  const bruto=(top-bot)/5,ex=Math.pow(10,Math.floor(Math.log10(bruto))),pY=[1,2,2.5,5,10].map(k=>k*ex).find(k=>k>=bruto*.999);
  let o="";for(let v=Math.ceil(bot/pY-1e-9)*pY;v<=top+pY*1e-6;v+=pY){o+=`<line x1="${pl}" x2="${W-pr}" y1="${Y(v)}" y2="${Y(v)}" style="stroke:var(--line)"/><text x="${pl-6}" y="${Y(v)+3.5}" text-anchor="end" font-size="11" fill="currentColor" opacity=".65">${eixo(v)}</text>`;}
  const passo=C.per==="dia"?Math.max(1,Math.ceil(n/20)):1;
  IX.forEach((b,i)=>{const r=R[i],x=X(i);
    if(C.per==="turno"){if(n<=60)o+=`<text x="${x}" y="${H-19}" text-anchor="middle" font-size="10" fill="currentColor" opacity=".65">${r.c}</text>`;if(r.d){o+=`<text x="${x}" y="${H-5}" text-anchor="middle" font-size="10.5" fill="currentColor" opacity=".8">${r.d}</text><line x1="${x}" x2="${x}" y1="${pt}" y2="${pt+PH}" style="stroke:var(--line)" stroke-dasharray="2 3"/>`;}}
    else if(C.per==="hora"){if(r.c)o+=`<text x="${x}" y="${H-7}" text-anchor="middle" font-size="10.5" fill="currentColor" opacity=".8">${r.c}</text><line x1="${x}" x2="${x}" y1="${pt}" y2="${pt+PH}" style="stroke:var(--line)" stroke-dasharray="2 3"/>`;}
    else if(i%passo===0||i===n-1)o+=`<text x="${x}" y="${H-7}" text-anchor="middle" font-size="10.5" fill="currentColor" opacity=".8">${r.c}</text>`;});
  if(ref)o+=`<line x1="${pl}" x2="${W-pr}" y1="${Y(ref.v)}" y2="${Y(ref.v)}" style="stroke:${ref.c||"currentColor"}" stroke-width="1.2" stroke-dasharray="2 4" opacity=".75"/><text x="${W-pr+8}" y="${Y(ref.v)+3.5}" font-size="10.5" fill="currentColor" opacity=".7">${ref.n}</text>`;
  const fins=[];
  S.forEach(sr=>{let d="",on=false;sr.v.forEach((v,i)=>{if(v==null){on=false;return;}d+=(on?"L":"M")+X(i).toFixed(1)+" "+Y(v).toFixed(1);on=true;});
    o+=`<path d="${d}" fill="none" style="stroke:${sr.c}" stroke-width="${sr.w}" stroke-linejoin="round" stroke-linecap="round" ${sr.o?`opacity="${sr.o}"`:""} ${sr.dash?`stroke-dasharray="${sr.dash}"`:""}/>`;
    if(n<=60&&!sr.dash)sr.v.forEach((v,i)=>{if(v!=null)o+=`<circle cx="${X(i)}" cy="${Y(v)}" r="3.5" style="fill:${sr.c};stroke:var(--surface-2,var(--bg))" stroke-width="2"/>`;});
    let u=-1;sr.v.forEach((v,i)=>{if(v!=null)u=i;});if(u>=0)fins.push({y:Y(sr.v[u]),t:sr.n,c:sr.c});});
  fins.sort((a,b)=>a.y-b.y);for(let i=1;i<fins.length;i++)if(fins[i].y-fins[i-1].y<13)fins[i].y=fins[i-1].y+13;
  fins.forEach(f=>{o+=`<text x="${W-pr+8}" y="${f.y+4}" font-size="11" font-weight="600" style="fill:${f.c==="currentColor"?"currentColor":f.c}">${f.t}</text>`;});
  o+=`<line class="mnmaq-cx" x1="0" x2="0" y1="${pt}" y2="${pt+PH}" style="stroke:currentColor" opacity=".35" visibility="hidden"/>`;
  for(let i=0;i<n;i++){const x0=i===0?pl-4:(X(i-1)+X(i))/2,x1=i===n-1?W-pr+4:(X(i)+X(i+1))/2;o+=`<rect data-mnmaqi="${i}" data-x="${X(i)}" x="${x0}" y="${pt}" width="${Math.max(1,x1-x0)}" height="${PH+pb}" fill="transparent"/>`;}
  MN.maqTip={S,R,fmt,ref,q,IX,C};
  return `<div class="mnmaq-linha" id="mnMaqLinha"><div class="mnmaq-lh"><b style="font-size:15px">${esc(k)}</b><span>${esc(mnTipoTxt(q.tipo))} · limite ${q.limR} · ${tit}, por ${per}</span>
    <span>oper. ${mnHM(q.lig)} h · <b style="color:var(--late)">acima ${mnHM(q.exc)} h (${mnPct(q.exc/q.lig)})</b> · máx ${mnNum(q.max)}</span>
    <span style="margin-left:auto;display:flex;gap:6px"><button type="button" class="btn ghost" data-mneq="${esc(k)}">Abrir detalhe</button><button type="button" class="btn ghost" data-mnmaqfechar="1">Fechar</button></span></div>
    <svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;display:block;overflow:visible" role="img" aria-label="${esc(k)}: ${tit} por ${per}">${o}</svg><div class="mnmaq-tip" hidden></div></div>`;}
$("#mnMaqGraf").addEventListener("click",e=>{if(e.target.closest("[data-mneq]"))return;
  if(e.target.closest("[data-mnmaqfechar]")){MN.maqSel=null;mnMaqRender();return;}
  const c=e.target.closest("[data-mnmaqsel]");if(!c)return;const k=c.dataset.mnmaqsel;MN.maqSel=MN.maqSel===k?null:k;mnMaqRender();
  if(MN.maqSel){const p=$("#mnMaqLinha");if(p)p.scrollIntoView({block:"nearest",behavior:"smooth"});}});
$("#mnMaqGraf").addEventListener("mousemove",e=>{const r=e.target.closest&&e.target.closest("rect[data-mnmaqi]"),box=$("#mnMaqLinha");if(!box)return;const tip=box.querySelector(".mnmaq-tip"),cx=box.querySelector(".mnmaq-cx");
  if(!r||!MN.maqTip){if(tip)tip.hidden=true;if(cx)cx.setAttribute("visibility","hidden");return;}
  const T=MN.maqTip,i=+r.dataset.mnmaqi,B=T.q.B[T.IX[i]];cx.setAttribute("x1",r.dataset.x);cx.setAttribute("x2",r.dataset.x);cx.setAttribute("visibility","visible");
  tip.innerHTML=`<b>${T.R[i].l}</b>`+T.S.map(sr=>`<div><i style="background:${sr.c}"></i>${sr.n}: <b>${T.fmt(sr.v[i])}</b></div>`).join("")+
    (B&&B.lig?`<div style="opacity:.75">operando ${mnHM(B.lig)} h · acima ${mnHM(B.exc)} h · máx ${mnNum(B.max)} RPM</div>`:`<div style="opacity:.75">sem motor ligado</div>`);
  tip.hidden=false;const bb=box.getBoundingClientRect();let x=e.clientX-bb.left+14,y=e.clientY-bb.top+14;if(x+tip.offsetWidth>bb.width-6)x=e.clientX-bb.left-tip.offsetWidth-14;tip.style.left=x+"px";tip.style.top=y+"px";});
$("#mnMaqGraf").addEventListener("mouseleave",()=>{const box=$("#mnMaqLinha");if(!box)return;const t=box.querySelector(".mnmaq-tip"),cx=box.querySelector(".mnmaq-cx");if(t)t.hidden=true;if(cx)cx.setAttribute("visibility","hidden");});
["#mnMaqFr","#mnMaqPer","#mnMaqMed"].forEach(id=>$(id).addEventListener("change",()=>{if(id==="#mnMaqFr")MN.maqFil=$("#mnFrente").value;mnMaqRender();}));''')
open(p,'w').write(s)
