"""Mudança (03/12/2026): Monit RPM — "Evolução do RPM no dia" ganha a forma "Por equipamento, hora a hora" (padrão).
Tabela com uma linha por equipamento, agrupada por frente (do que mais passou do limite para o que menos passou), e uma coluna
por hora do dia com leitura: em cada hora, os minutos acima do limite de RPM e o RPM máximo da hora (só motor ligado).
Quanto mais minutos, mais vermelha a célula; "—" = motor desligado na hora. Última coluna: total do dia e máximo do dia.
Linha da frente com o total de cada hora. Clicar na frota abre o gráfico das leituras dela. Só na tela, fora do relatório."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)

R('<option value="geral">Geral</option>','<option value="tabela" selected>Por equipamento, hora a hora</option><option value="geral">Geral</option>')
R('Q={lim,tipo:x.tipo,g:x.g,lig:0,exc:0,max:0,tmax:0,ops:new Map()}','Q={lim,tipo:x.tipo,g:x.g,lig:0,exc:0,max:0,tmax:0,ops:new Map(),B:nb()}')
R('for(const B of [G[b],F[b]])','for(const B of [G[b],F[b],Q.B[b]])')
R('''const ver=$("#mnEvoVer").value,med=ver==="frota"?"rpm":$("#mnEvoMed").value,S=+$("#mnEvoInt").value||30,C=mnEvoCalc(+$("#mnEvoDia").value,S);''',
  '''const ver=$("#mnEvoVer").value,med=ver==="frota"?"rpm":$("#mnEvoMed").value,S=ver==="tabela"?60:(+$("#mnEvoInt").value||30),C=mnEvoCalc(+$("#mnEvoDia").value,S);''')
R('''$("#mnEvoFrotaL").hidden=ver!=="frota";$("#mnEvoMedL").hidden=ver==="frota";$("#mnEvoIntL").hidden=ver==="frota";''',
  '''$("#mnEvoFrotaL").hidden=ver!=="frota";$("#mnEvoMedL").hidden=ver==="frota"||ver==="tabela";$("#mnEvoIntL").hidden=ver==="frota"||ver==="tabela";
  if(ver==="tabela"){mnEvoTabela(C);return;}''')
R('''const sel=$("#mnEvoFrota"),v=sel.value,''','''const sel=$("#mnEvoFrota"),v=MN.evoEq||sel.value,''')
JS=r'''/* tabela hora a hora: minutos acima do limite e RPM máximo de cada hora, por equipamento e frente */
function mnEvoTabela(C){MN.evoEq=null;const g=$("#mnEvoGraf"),hrs=[];C.G.forEach((B,h)=>{if(B.lig>0)hrs.push(h);});
  if(!hrs.length){g.innerHTML='<p class="hint" style="padding:12px">Sem motor ligado nesse dia com esses filtros.</p>';$("#mnEvoLeg").innerHTML="";$("#mnEvoResumo").textContent="";return;}
  const h0=hrs[0],h1=hrs[hrs.length-1],HS=[];for(let h=h0;h<=h1;h++)HS.push(h);const hh=h=>String(h).padStart(2,"0");
  const fundo=m=>m<=0?"":`background:color-mix(in srgb,var(--late) ${Math.round(12+Math.min(60,m)/60*58)}%,transparent)`;
  const cel=(B,lim,rot)=>{if(!B||!B.lig)return `<td class="vz">—</td>`;const m=Math.round(B.exc/60);
    return `<td style="${fundo(m)}" title="${rot} · ${hh(B.__h)}h · ligado ${Math.round(B.lig/60)} min · acima${lim?" de "+mnNum(lim)+" RPM":" do limite"} ${m} min · máx. ${mnNum(B.max)} RPM"><b>${m} min</b><span>máx ${mnNum(B.max)}</span></td>`;};
  const frs=[...new Set([...C.EQ.values()].filter(q=>q.lig>0).map(q=>q.g))].sort((a,b)=>a.localeCompare(b,"pt",{numeric:true}));let corpo="";
  for(const f of frs){const eqs=[...C.EQ.entries()].filter(([,q])=>q.g===f&&q.lig>0).sort((a,b)=>b[1].exc-a[1].exc),F=C.FR.get(f)||[];
    const tf=eqs.reduce((a,[,q])=>({lig:a.lig+q.lig,exc:a.exc+q.exc,max:Math.max(a.max,q.max)}),{lig:0,exc:0,max:0});
    corpo+=`<tr class="mnevo-fr"><td>${esc(f)} <span>${eqs.length} equip. · ${mnHM(tf.exc)} h acima (${mnPct(tf.lig?tf.exc/tf.lig:0)})</span></td>${HS.map(h=>{const B=F[h];if(B)B.__h=h;return cel(B,null,esc(f));}).join("")}<td class="dia"><b>${mnHM(tf.exc)} h</b><span>máx ${mnNum(tf.max)}</span></td></tr>`;
    for(const [k,q] of eqs){corpo+=`<tr><td><button type="button" class="lk" data-mnevoeq="${esc(k)}">${esc(k)}</button><span>${esc(mnTipoTxt(q.tipo))} · limite ${mnNum(q.lim)}</span></td>${HS.map(h=>{const B=q.B[h];if(B)B.__h=h;return cel(B,q.lim,esc(k));}).join("")}<td class="dia"><b>${mnHM(q.exc)} h</b><span>máx ${mnNum(q.max)}</span></td></tr>`;}}
  g.innerHTML=`<table class="mnt mnevo-t"><thead><tr><th>Frota</th>${HS.map(h=>`<th>${hh(h)}h</th>`).join("")}<th>No dia</th></tr></thead><tbody>${corpo}</tbody></table>`;
  $("#mnEvoLeg").innerHTML=`<span>Minutos acima do limite em cada hora e o RPM máximo da hora (só motor ligado)</span><span><i style="background:color-mix(in srgb,var(--late) 20%,transparent)"></i>poucos minutos</span><span><i style="background:color-mix(in srgb,var(--late) 70%,transparent)"></i>a hora quase toda</span><span>— motor desligado</span>`;
  const T=[...C.EQ.values()].reduce((a,q)=>({lig:a.lig+q.lig,exc:a.exc+q.exc}),{lig:0,exc:0});
  $("#mnEvoResumo").innerHTML=`No dia: motor ligado <b>${mnHM(T.lig)} h</b> · acima do limite <b>${mnHM(T.exc)} h (${mnPct(T.lig?T.exc/T.lig:0)})</b> · ordem: mais tempo acima do limite primeiro · clique na frota para ver as leituras dela.`;}
$("#mnEvoGraf").addEventListener("click",e=>{const b=e.target.closest("[data-mnevoeq]");if(!b)return;MN.evoEq=b.dataset.mnevoeq;$("#mnEvoVer").value="frota";mnEvoRender();});
function mnHoras(k){'''
R('function mnHoras(k){',JS)
R('</style>\n</head>','''.mnevo-g:has(.mnevo-t){padding:0;overflow-x:auto}
.mnevo-t th,.mnevo-t td{text-align:center;padding:5px 6px;line-height:1.15;white-space:nowrap}
.mnevo-t th:first-child,.mnevo-t td:first-child{text-align:left;position:sticky;left:0;background:var(--surface);z-index:1}
.mnevo-t td b{display:block;font-size:12.5px}.mnevo-t td span{display:block;font-size:10.5px;color:var(--muted);font-weight:400}
.mnevo-t td.vz{color:var(--muted)}.mnevo-t td.dia{border-left:1px solid var(--line)}
.mnevo-t tr.mnevo-fr td{background:var(--surface-2);font-weight:600}.mnevo-t tr.mnevo-fr td:first-child{background:var(--surface-2)}
</style>
</head>''')
open(p,'w').write(s)
