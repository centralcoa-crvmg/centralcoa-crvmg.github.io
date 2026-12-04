"""Mudança (04/12/2026): Monit — "Evolução do RPM no dia" ganha a forma "Gráfico por frente" (padrão), pedido do usuário.
Uma seção por frente (total da frente no topo) com as frotas principais da frente (as 4 com mais tempo acima do limite;
botão "Mostrar todas" abre as outras). Cada frota tem um gráfico hora a hora: a barra é o tempo operando (motor ligado) na
hora, a parte vermelha é o tempo acima do limite e o número em cima é o RPM máximo da hora. Clicar no nome abre as leituras."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R('<option value="tabela" selected>Por equipamento, hora a hora</option>','<option value="graf" selected>Gráfico por frente (frotas principais)</option><option value="tabela">Tabela por equipamento, hora a hora</option>')
R('S=ver==="tabela"?60:','S=ver==="tabela"||ver==="graf"?60:')
R('$("#mnEvoMedL").hidden=ver==="frota"||ver==="tabela";$("#mnEvoIntL").hidden=ver==="frota"||ver==="tabela";','$("#mnEvoMedL").hidden=ver==="frota"||ver==="tabela"||ver==="graf";$("#mnEvoIntL").hidden=ver==="frota"||ver==="tabela"||ver==="graf";')
R('if(ver==="tabela"){mnEvoTabela(C);return;}','if(ver==="tabela"){mnEvoTabela(C);return;}if(ver==="graf"){mnEvoGrafFrentes(C);return;}')
JS=r'''/* gráfico por frente: frotas principais, hora a hora (operando, acima do limite e RPM máximo) */
const MN_EVO_TOP=4;MN.evoTodas=MN.evoTodas||new Set();
function mnEvoGrafFrentes(C){MN.evoEq=null;const g=$("#mnEvoGraf"),hrs=[];C.G.forEach((B,h)=>{if(B.lig>0)hrs.push(h);});
  if(!hrs.length){g.innerHTML='<p class="hint" style="padding:12px">Sem motor ligado nesse dia com esses filtros.</p>';$("#mnEvoLeg").innerHTML="";$("#mnEvoResumo").textContent="";return;}
  const h0=hrs[0],h1=hrs[hrs.length-1],HS=[];for(let h=h0;h<=h1;h++)HS.push(h);const hh=h=>String(h).padStart(2,"0");
  const W=460,H=170,pl=30,pr=6,pt=16,pb=20,PW=W-pl-pr,PH=H-pt-pb,bw=PW/HS.length,Y=m=>pt+PH-m/60*PH;
  const graf=(Bs,lim,rot,escala)=>{let o="";for(const v of [0,30,60])o+=`<line x1="${pl}" x2="${W-pr}" y1="${Y(v)}" y2="${Y(v)}" style="stroke:var(--line)"/><text x="${pl-4}" y="${Y(v)+3}" text-anchor="end" font-size="9.5" fill="currentColor" opacity=".65">${v*escala}</text>`;
    HS.forEach((h,i)=>{const x=pl+i*bw,B=Bs[h];o+=`<text x="${x+bw/2}" y="${H-6}" text-anchor="middle" font-size="9.5" fill="currentColor" opacity=".65">${hh(h)}</text>`;
      if(!B||!B.lig)return;const ol=Math.min(60,B.lig/60/escala),ex=Math.min(60,B.exc/60/escala),w=Math.max(2,bw*.72),bx=x+(bw-w)/2;
      const tt=`${rot} · ${hh(h)}h · operando ${Math.round(B.lig/60)} min · acima${lim?" de "+mnNum(lim)+" RPM":" do limite"} ${Math.round(B.exc/60)} min · máx. ${mnNum(B.max)} RPM`;
      o+=`<g><title>${tt}</title><rect x="${bx}" y="${Y(ol)}" width="${w}" height="${PH-(Y(ol)-pt)}" rx="2" style="fill:var(--sky,#5fa8f0)" opacity=".45"/>${ex>0?`<rect x="${bx}" y="${Y(ex)}" width="${w}" height="${PH-(Y(ex)-pt)}" rx="2" style="fill:var(--late)"/>`:""}`+
        (bw>=22?`<text x="${x+bw/2}" y="${Y(ol)-3}" text-anchor="middle" font-size="9" fill="currentColor" ${lim&&B.max>lim?'style="fill:var(--late);font-weight:600"':'opacity=".8"'}>${mnNum(B.max)}</text>`:"")+`</g>`;});
    return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${rot}: minutos operando e acima do limite por hora">${o}</svg>`;};
  const frs=[...new Set([...C.EQ.values()].filter(q=>q.lig>0).map(q=>q.g))].sort((a,b)=>a.localeCompare(b,"pt",{numeric:true}));let html="";
  for(const f of frs){const eqs=[...C.EQ.entries()].filter(([,q])=>q.g===f&&q.lig>0).sort((a,b)=>b[1].exc-a[1].exc||b[1].lig-a[1].lig),F=C.FR.get(f)||[];
    const tf=eqs.reduce((a,[,q])=>({lig:a.lig+q.lig,exc:a.exc+q.exc,max:Math.max(a.max,q.max)}),{lig:0,exc:0,max:0}),todas=MN.evoTodas.has(f),mostra=todas?eqs:eqs.slice(0,MN_EVO_TOP);
    const esc2=Math.max(1,Math.ceil(Math.max(...F.map(B=>B?B.lig/3600:0))));
    html+=`<section class="mnevo-frente"><div class="mnevo-fh"><b>${esc(f)}</b><span>${eqs.length} equip. · operando ${mnHM(tf.lig)} h · acima do limite <b>${mnHM(tf.exc)} h (${mnPct(tf.lig?tf.exc/tf.lig:0)})</b> · máx ${mnNum(tf.max)}</span>${eqs.length>MN_EVO_TOP?`<button type="button" class="btn ghost" data-mnevotodas="${esc(f)}" style="margin-left:auto;padding:4px 10px;font-size:13px">${todas?"Só as principais":"Mostrar todas ("+eqs.length+")"}</button>`:""}</div>
      <div class="mnevo-cards"><div class="mnevo-card mnevo-tot"><div class="mnevo-ct"><b>Total da frente</b><span>soma das frotas · escala ${esc2>1?esc2+"× 60 min":"60 min"}</span></div>${graf(F,null,esc(f),esc2)}</div>`+
      mostra.map(([k,q])=>`<div class="mnevo-card"><div class="mnevo-ct"><button type="button" class="lk" data-mnevoeq="${esc(k)}">${esc(k)}</button><span>${esc(mnTipoTxt(q.tipo))} · limite ${mnNum(q.lim)}</span><span>oper. ${mnHM(q.lig)} h · <b style="color:var(--late)">acima ${mnHM(q.exc)} h (${mnPct(q.exc/q.lig)})</b> · máx ${mnNum(q.max)}</span></div>${graf(q.B,q.lim,esc(k),1)}</div>`).join("")+`</div></section>`;}
  g.innerHTML=html;
  $("#mnEvoLeg").innerHTML=`<span><i style="background:var(--sky,#5fa8f0);opacity:.45"></i>minutos operando na hora</span><span><i style="background:var(--late)"></i>minutos acima do limite</span><span>número em cima = RPM máximo da hora (vermelho se passou do limite)</span>`;
  const T=[...C.EQ.values()].reduce((a,q)=>({lig:a.lig+q.lig,exc:a.exc+q.exc}),{lig:0,exc:0});
  $("#mnEvoResumo").innerHTML=`No dia: operando <b>${mnHM(T.lig)} h</b> · acima do limite <b>${mnHM(T.exc)} h (${mnPct(T.lig?T.exc/T.lig:0)})</b> · em cada frente aparecem as ${MN_EVO_TOP} frotas com mais tempo acima do limite · passe o mouse na barra para ver os minutos · clique na frota para ver as leituras.`;}
$("#mnEvoGraf").addEventListener("click",e=>{const b=e.target.closest("[data-mnevotodas]");if(!b)return;const f=b.dataset.mnevotodas;if(MN.evoTodas.has(f))MN.evoTodas.delete(f);else MN.evoTodas.add(f);mnEvoRender();});
/* tabela hora a hora:'''
R('/* tabela hora a hora:',JS)
R('</style>\n</head>','''.mnevo-g:has(.mnevo-frente){padding:10px;display:flex;flex-direction:column;gap:14px}
.mnevo-fh{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;padding:4px 2px 8px;border-bottom:1px solid var(--line);margin-bottom:8px}
.mnevo-fh>b{font-size:15px}.mnevo-fh>span{font-size:13px;color:var(--muted)}
.mnevo-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px}
.mnevo-card{border:1px solid var(--line);border-radius:10px;padding:8px 10px;background:var(--bg)}.mnevo-tot{background:var(--surface-2)}
.mnevo-ct{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 10px;font-size:12.5px;margin-bottom:4px}.mnevo-ct span{color:var(--muted)}
.mnevo-ct .lk{font-size:14px;font-weight:600}.mnevo-card svg{display:block;width:100%;height:auto;color:var(--fg)}
</style>
</head>''')
open(p,'w').write(s)
