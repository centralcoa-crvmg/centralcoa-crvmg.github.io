"""Aplicada no oficial em 15/12/2026 (pedido do usuário). Monit RPM — "Evolução por máquina da frente" também com motor ocioso.
- Pedido do usuário: a evolução por máquina mostra o RPM; quer também o motor ocioso.
- Medida ganha duas opções: "% do motor ligado em motor ocioso" e "Horas operando e motor ocioso".
- Motor ocioso pela mesma regra do resto do Monit: sequência de leituras em PARADA com motor ligado (basculando não
  conta), cada leitura vale até a próxima (máx. 10 min), 90 s descontados de cada parada; o tempo é repartido pelos
  dias/turnos/horas em que caiu.
- Em %: barra verde (mesma cor do motor ocioso no gráfico por hora), linha tracejada da média da máquina e linha
  vermelha do limite de motor ocioso (filtro "Limite de motor ocioso", 10%). Em horas: horas operando (azul claro)
  e horas de motor ocioso (verde), com o % ocioso em cima da barra.
- Cartões, resumo, "pior hora/turno/dia", tabela e o gráfico de linhas da máquina (clique no cartão) seguem a medida
  escolhida; no ocioso o cartão mostra as horas, o % e o número de paradas. Ordem das máquinas: mais motor ocioso primeiro.
- As dicas (passar o mouse) mostram sempre acima do limite e motor ocioso."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

R('''<option value="max">RPM máximo</option></select></label>''',
  '''<option value="max">RPM máximo</option><option value="ocp">% do motor ligado em motor ocioso</option><option value="ocm">Horas operando e motor ocioso</option></select></label>''')
R('''<span class="note">todas as máquinas de uma frente, por dia, turno ou hora · só para ver, não entra no relatório''',
  '''<span class="note">todas as máquinas de uma frente, por dia, turno ou hora, em RPM ou motor ocioso · só para ver, não entra no relatório''')
R('''if(["pct","min","max"].includes(v.med))$("#mnMaqMed").value=v.med;''','''if(["pct","min","max","ocp","ocm"].includes(v.med))$("#mnMaqMed").value=v.med;''')
# cálculo: motor ocioso por período
R('''const nb=()=>Array.from({length:NB},()=>({lig:0,exc:0,max:0,ls:null}));''','''const nb=()=>Array.from({length:NB},()=>({lig:0,exc:0,oc:0,max:0,ls:null}));''')
R('''let Q=EQ.get(eq);if(!Q){Q={tipo:x.tipo,ls:new Set(),lig:0,exc:0,max:0,tmax:0,B:nb()};EQ.set(eq,Q);}''',
  '''let Q=EQ.get(eq);if(!Q){Q={tipo:x.tipo,ls:new Set(),lig:0,exc:0,oc:0,par:0,max:0,tmax:0,B:nb()};EQ.set(eq,Q);}''')
R('''        for(const B of [F[b],Q.B[b]]){B.lig+=sec;if(ac)B.exc+=sec;if(x.rpm>B.max)B.max=x.rpm;B.rs=(B.rs||0)+x.rpm*sec;}(Q.B[b].ls||(Q.B[b].ls=new Set())).add(x.lim);s=nx;}}}''',
  '''        for(const B of [F[b],Q.B[b]]){B.lig+=sec;if(ac)B.exc+=sec;if(x.rpm>B.max)B.max=x.rpm;B.rs=(B.rs||0)+x.rpm*sec;}(Q.B[b].ls||(Q.B[b].ls=new Set())).add(x.lim);s=nx;}}
    /* motor ocioso: PARADA com motor ligado em sequência, 90 s descontados de cada parada (como no resto do Monit) */
    const Ds=L.map((x,i)=>Math.max(0,Math.min(((i+1<L.length?L[i+1].t:x.t+60000)-x.t)/1000,600)));let i0=0;
    while(i0<L.length){if(!mnOcioso(L[i0])){i0++;continue;}let j=i0,dur=0;while(j<L.length&&mnOcioso(L[j])){dur+=Ds[j];j++;}
      const Q=EQ.get(eq);if(dur>90&&Q){const kf=(dur-90)/dur;let algum=false;
        for(let q2=i0;q2<j;q2++){const x=L[q2],e=Math.min(x.t+Ds[q2]*1000,D1);let s=Math.max(x.t,D0);if(s>=e)continue;algum=true;
          while(s<e){const b=Math.floor((s-o)/P.S),nx=Math.min(e,o+(b+1)*P.S),sec=(nx-s)/1000*kf;F[b].oc+=sec;Q.B[b].oc+=sec;Q.oc+=sec;s=nx;}}
        if(algum)Q.par++;}
      i0=j;}}''')
# desenho dos cartões
R('''  const C=mnMaqCalc(),med=$("#mnMaqMed").value,bs=[];''',
  '''  const C=mnMaqCalc(),med=$("#mnMaqMed").value,bs=[],ocM=med==="ocp"||med==="ocm",fld=ocM?"oc":"exc",bt=med==="ocp"?"pct":med==="ocm"?"min":med,CORB=ocM?MN_HR_OC:"var(--late)",ocl=(+$("#mnOc").value||10)/100;''')
R('''  const eqs=[...C.EQ.entries()].filter(([,q])=>q.lig>0).sort((a,b)=>b[1].exc-a[1].exc||b[1].lig-a[1].lig);
  const pc=B=>B&&B.lig>0?B.exc/B.lig:null,''',
  '''  const eqs=[...C.EQ.entries()].filter(([,q])=>q.lig>0).sort((a,b)=>b[1][fld]-a[1][fld]||b[1].lig-a[1].lig);
  const pc=B=>B&&B.lig>0?B[fld]/B.lig:null,''')
R('''  if(med==="pct"){let m=0;for(const [,q] of eqs)for(const b of IX){const v=pc(q.B[b]);if(v!=null&&q.B[b].lig>=300)m=Math.max(m,v);}top=mnMaqTopo(Math.max(m,.05),[.05,.1,.2,.25,.4,.5,.75,1]);}
  else if(med==="min"){''',
  '''  if(bt==="pct"){let m=0;for(const [,q] of eqs)for(const b of IX){const v=pc(q.B[b]);if(v!=null&&q.B[b].lig>=300)m=Math.max(m,v);}top=mnMaqTopo(Math.max(m,.05,med==="ocp"?ocl*1.1:0),[.05,.1,.2,.25,.4,.5,.75,1]);}
  else if(bt==="min"){''')
R('''const topTot=med==="min"?''','''const topTot=bt==="min"?''')
R('''const eixo=v=>med==="pct"?Math.round(v*100)+"%":med==="min"?''','''const eixo=v=>bt==="pct"?Math.round(v*100)+"%":bt==="min"?''')
R('''      const tt=`${rot} · ${r.l} · operando ${mnHM(B.lig)} h · acima ${limTxt(q)} ${mnHM(B.exc)} h (${mnPct(v)}) · máx. ${mnNum(B.max)} RPM`;
      if(med==="pct"){o+=`<g><title>${tt}</title><rect x="${bx}" y="${Y(v)}" width="${w}" height="${pt+PH-Y(v)}" rx="${bw>6?2:0}" style="fill:var(--late)" opacity="${B.lig<1800?.45:1}"/>`+''',
  '''      const tt=`${rot} · ${r.l} · operando ${mnHM(B.lig)} h · acima ${limTxt(q)} ${mnHM(B.exc)} h (${mnPct(B.exc/B.lig)}) · máx. ${mnNum(B.max)} RPM · motor ocioso ${mnHM(B.oc)} h (${mnPct(B.oc/B.lig)})`;
      if(bt==="pct"){o+=`<g><title>${tt}</title><rect x="${bx}" y="${Y(v)}" width="${w}" height="${pt+PH-Y(v)}" rx="${bw>6?2:0}" style="fill:${CORB}" opacity="${B.lig<1800?.45:1}"/>`+''')
R('''      else if(med==="min"){const ol=B.lig/3600,ex=B.exc/3600;o+=`<g><title>${tt}</title><rect x="${bx}" y="${Y(ol)}" width="${w}" height="${pt+PH-Y(ol)}" rx="${bw>6?2:0}" style="fill:var(--sky,#5fa8f0)" opacity=".45"/>${ex>0?`<rect x="${bx}" y="${Y(ex)}" width="${w}" height="${pt+PH-Y(ex)}" rx="${bw>6?2:0}" style="fill:var(--late)"/>`:""}`+
          (bw>=24?`<text x="${x+bw/2}" y="${Y(ol)-3}" text-anchor="middle" font-size="9" fill="currentColor" ${B.exc>0?'style="fill:var(--late);font-weight:600"':'opacity=".8"'}>${mnNum(B.max)}</text>`:"")+`</g>`;}''',
  '''      else if(bt==="min"){const ol=B.lig/3600,ex=B[fld]/3600;o+=`<g><title>${tt}</title><rect x="${bx}" y="${Y(ol)}" width="${w}" height="${pt+PH-Y(ol)}" rx="${bw>6?2:0}" style="fill:var(--sky,#5fa8f0)" opacity=".45"/>${ex>0?`<rect x="${bx}" y="${Y(ex)}" width="${w}" height="${pt+PH-Y(ex)}" rx="${bw>6?2:0}" style="fill:${CORB}"/>`:""}`+
          (bw>=24?(ocM?(B.oc>0?`<text x="${x+bw/2}" y="${Y(ol)-3}" text-anchor="middle" font-size="9" fill="currentColor" ${B.oc/B.lig>ocl?'style="fill:var(--late);font-weight:600"':'opacity=".8"'}>${Math.round(B.oc/B.lig*100)}%</text>`:""):`<text x="${x+bw/2}" y="${Y(ol)-3}" text-anchor="middle" font-size="9" fill="currentColor" ${B.exc>0?'style="fill:var(--late);font-weight:600"':'opacity=".8"'}>${mnNum(B.max)}</text>`):"")+`</g>`;}''')
R('''    if(med==="pct"&&q&&q.lig){const m=q.exc/q.lig;''','''    if(med==="ocp")o+=`<g><title>Limite de motor ocioso: ${mnPct(ocl)}</title><line x1="${pl}" x2="${W-pr}" y1="${Y(ocl)}" y2="${Y(ocl)}" style="stroke:var(--late)" stroke-width="1.2" stroke-dasharray="2 3" opacity=".8"/></g>`;
    if(bt==="pct"&&q&&q.lig){const m=q[fld]/q.lig;''')
R('''if(B&&B.lig>=1800){const v=B.exc/B.lig;if(v>bv){bv=v;bb=b;}}}''','''if(B&&B.lig>=1800){const v=B[fld]/B.lig;if(v>bv){bv=v;bb=b;}}}''')
R('''  const tot=eqs.reduce((a,[,q])=>({lig:a.lig+q.lig,exc:a.exc+q.exc,max:Math.max(a.max,q.max)}),{lig:0,exc:0,max:0});''',
  '''  const tot=eqs.reduce((a,[,q])=>({lig:a.lig+q.lig,exc:a.exc+q.exc,oc:a.oc+q.oc,par:a.par+q.par,max:Math.max(a.max,q.max)}),{lig:0,exc:0,oc:0,par:0,max:0});''')
R('''· acima do limite <b>${mnHM(tot.exc)} h (${mnPct(tot.lig?tot.exc/tot.lig:0)})</b>${pior(C.F)?" · "+pior(C.F):""}`;''',
  '''· acima do limite <b>${mnHM(tot.exc)} h (${mnPct(tot.lig?tot.exc/tot.lig:0)})</b> · motor ocioso <b>${mnHM(tot.oc)} h (${mnPct(tot.lig?tot.oc/tot.lig:0)})</b>${pior(C.F)?" · "+pior(C.F)+(ocM?" de motor ocioso":""):""}`;''')
R('''  $("#mnMaqLeg").innerHTML=med==="pct"?''',
  '''  $("#mnMaqLeg").innerHTML=med==="ocp"?`<span><i style="background:${MN_HR_OC}"></i>% do motor ligado em motor ocioso ${({hora:"na hora",turno:"no turno",dia:"no dia"})[C.per]||"no período"}</span><span><i style="background:${MN_HR_OC};opacity:.45"></i>menos de 30 min ligado</span><span><i style="background:none;border-top:2px dashed currentColor;height:0;opacity:.55"></i>média da máquina no período</span><span><i style="background:none;border-top:2px dotted var(--late);height:0"></i>limite de motor ocioso (${mnPct(ocl)})</span>`
    :med==="ocm"?`<span><i style="background:var(--sky,#5fa8f0);opacity:.45"></i>horas operando</span><span><i style="background:${MN_HR_OC}"></i>horas de motor ocioso</span><span>número em cima = % de motor ocioso, quando teve (vermelho acima de ${mnPct(ocl)})</span>`
    :med==="pct"?''')
R('''<span>oper. ${mnHM(tot.lig)} h · <b style="color:var(--late)">acima ${mnHM(tot.exc)} h (${mnPct(tot.lig?tot.exc/tot.lig:0)})</b> · máx ${mnNum(tot.max)}</span>''',
  '''<span>oper. ${mnHM(tot.lig)} h · ${ocM?`<b style="color:${MN_HR_OC}">ocioso ${mnHM(tot.oc)} h (${mnPct(tot.lig?tot.oc/tot.lig:0)})</b> · ${tot.par} parada${tot.par===1?"":"s"}`:`<b style="color:var(--late)">acima ${mnHM(tot.exc)} h (${mnPct(tot.lig?tot.exc/tot.lig:0)})</b> · máx ${mnNum(tot.max)}`}</span>''')
R('''${med==="min"?`<span style="color:var(--muted)">soma das máquinas · escala própria</span>`:""}''','''${bt==="min"?`<span style="color:var(--muted)">soma das máquinas · escala própria</span>`:""}''')
# cabeçalho da máquina (cartão e gráfico de linhas)
HQ_A='''<span>oper. ${mnHM(q.lig)} h · <b style="color:var(--late)">acima ${mnHM(q.exc)} h (${mnPct(q.exc/q.lig)})</b> · máx ${mnNum(q.max)}</span>'''
HQ_B='''<span>oper. ${mnHM(q.lig)} h · ${med==="ocp"||med==="ocm"?`<b style="color:${MN_HR_OC}">ocioso ${mnHM(q.oc)} h (${mnPct(q.oc/q.lig)})</b> · ${q.par} parada${q.par===1?"":"s"}`:`<b style="color:var(--late)">acima ${mnHM(q.exc)} h (${mnPct(q.exc/q.lig)})</b> · máx ${mnNum(q.max)}`}</span>'''
R(HQ_A+'''${pior(q.B)?''',HQ_B+'''${pior(q.B)?''')   # cartão da máquina
R('''\n    '''+HQ_A+'''\n''','''\n    '''+HQ_B+'''\n''')   # cabeçalho do gráfico de linhas (o da "Evolução do RPM no dia" fica igual)
# tabela
R('''  const cel=B=>!B||!B.lig?'<td style="color:var(--muted)">—</td>':med==="pct"?`<td${B.exc>0?' style="color:var(--late)"':""}>${mnPct(B.exc/B.lig)}</td>`:med==="min"?`<td>${mnHM(B.exc)} <span style="color:var(--muted)">/ ${mnHM(B.lig)}</span></td>`:''',
  '''  const cel=B=>!B||!B.lig?'<td style="color:var(--muted)">—</td>':med==="ocp"?`<td${B.oc/B.lig>ocl?' style="color:var(--late)"':""}>${mnPct(B.oc/B.lig)}</td>`:med==="ocm"?`<td>${mnHM(B.oc)} <span style="color:var(--muted)">/ ${mnHM(B.lig)}</span></td>`:med==="pct"?`<td${B.exc>0?' style="color:var(--late)"':""}>${mnPct(B.exc/B.lig)}</td>`:med==="min"?`<td>${mnHM(B.exc)} <span style="color:var(--muted)">/ ${mnHM(B.lig)}</span></td>`:''')
R('''  const tit=med==="pct"?"% acima do limite":med==="min"?"horas acima / operando":"RPM máximo";''',
  '''  const tit=med==="ocp"?"% de motor ocioso":med==="ocm"?"horas de motor ocioso / operando":med==="pct"?"% acima do limite":med==="min"?"horas acima / operando":"RPM máximo";''')
R('''[["Total da frente",{B:C.F,lig:tot.lig,exc:tot.exc,max:tot.max},true]]''','''[["Total da frente",{B:C.F,lig:tot.lig,exc:tot.exc,oc:tot.oc,max:tot.max},true]]''')
R('''${cel({lig:q.lig,exc:q.exc,max:q.max})}''','''${cel({lig:q.lig,exc:q.exc,oc:q.oc,max:q.max})}''')
# gráfico de linhas da máquina
R('''  else{S=[{n:"RPM máximo",c:"var(--late)",v:serie(B=>B.max),w:2.5},''',
  '''  else if(med==="ocp"){const ocl=(+$("#mnOc").value||10)/100,fr=IX.map(b=>{const B=C.F[b];return B&&B.lig>0?B.oc/B.lig:null;});S=[{n:"% motor ocioso",c:MN_HR_OC,v:serie(B=>B.oc/B.lig),w:2.5},{n:"Total da frente",c:"currentColor",v:fr,w:1.5,o:.55,dash:"5 4"}];
    const m=Math.max(.05,ocl*1.1,...S.flatMap(x=>x.v).filter(v=>v!=null));top=mnMaqTopo(m,[.05,.1,.2,.25,.4,.5,.75,1]);fmt=v=>v==null?"—":mnPct(v);eixo=v=>Math.round(v*100)+"%";ref={v:ocl,n:"limite "+mnPct(ocl),c:"var(--late)"};tit="% do motor ligado em motor ocioso";}
  else if(med==="ocm"){S=[{n:"Horas operando",c:"var(--sky,#5fa8f0)",v:serie(B=>B.lig/3600),w:2.5},{n:"Horas de motor ocioso",c:MN_HR_OC,v:serie(B=>B.oc/3600),w:2.5}];
    const m=Math.max(.25,...S.flatMap(x=>x.v).filter(v=>v!=null));top=mnMaqTopo(m,[.25,.5,1,2,4,6,8,12,16,20,24]);fmt=v=>v==null?"—":mnHM(v*3600)+" h";eixo=v=>top<=1?Math.round(v*60)+" min":(Number.isInteger(v)?v:v.toLocaleString("pt-BR"))+" h";tit="horas operando e motor ocioso";}
  else{S=[{n:"RPM máximo",c:"var(--late)",v:serie(B=>B.max),w:2.5},''')
R('''(B&&B.lig?`<div style="opacity:.75">operando ${mnHM(B.lig)} h · acima ${mnHM(B.exc)} h · máx ${mnNum(B.max)} RPM</div>`''',
  '''(B&&B.lig?`<div style="opacity:.75">operando ${mnHM(B.lig)} h · acima ${mnHM(B.exc)} h · máx ${mnNum(B.max)} RPM · ocioso ${mnHM(B.oc||0)} h</div>`''')
R('''% do motor ligado acima do limite no ${MN_MAQ_PER[C.per].nome}''','''% do motor ligado acima do limite ${({hora:"na hora",turno:"no turno",dia:"no dia"})[C.per]||"no período"}''')
R('''Todas as máquinas da frente, da que mais passou do limite para a que menos passou, na mesma escala.''',
  '''Todas as máquinas da frente, na mesma escala, da que mais passou do limite para a que menos passou (no motor ocioso, da que mais teve motor ocioso). Motor ocioso: parada com motor ligado, 90 s descontados de cada parada; basculando não conta.''')
open(p,'w').write(s)
