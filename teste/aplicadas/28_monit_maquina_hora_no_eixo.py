"""Aplicada no oficial em 14/12/2026 (pedido do usuário). Monit RPM — "Evolução por máquina da frente", Período "Por hora": a hora aparece no pé de cada barra.
- Pedido do usuário: ver a hora embaixo das barras (antes só aparecia a data na meia-noite).
- Embaixo de cada barra vai a hora (00, 01, ...); com muitas horas e barras finas, a cada 2, 3, 4, 6 ou 12 horas para caber.
  A data fica numa segunda linha, na primeira barra e em cada meia-noite (com a linha tracejada que já existia).
- O gráfico de linhas da máquina (clique no cartão) ganha o mesmo eixo: hora em cada ponto e a data embaixo."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

# hora de cada barra no rótulo
R('''if(C.per==="hora"){const hh=String(h).padStart(2,"0");return {c:h===0?dd:"",d:"",l:`${dd} · ${hh}:00–${hh}:59`,dia:dd};}''',
  '''if(C.per==="hora"){const hh=String(h).padStart(2,"0");return {c:h===0?dd:"",d:"",l:`${dd} · ${hh}:00–${hh}:59`,dia:dd,hh,h};}''')
# cartões (barras): duas linhas no pé, hora e data
R('''const W=460,H=C.per==="turno"?160:150,pl=36,pr=8,pt=14,pb=C.per==="turno"?30:20,''',
  '''const W=460,H=C.per==="dia"?150:160,pl=36,pr=8,pt=14,pb=C.per==="dia"?20:30,''')
R('''    const passo=Math.max(1,Math.ceil(n/(C.per==="hora"?n:16)));
    IX.forEach((b,i)=>{const x=pl+i*bw,B=Bs[b],r=R[i];
      if(C.per==="turno"){''',
  '''    const passo=Math.max(1,Math.ceil(n/(C.per==="hora"?n:16))),pH=[1,2,3,4,6,12].find(k=>k*bw>=15)||24;
    IX.forEach((b,i)=>{const x=pl+i*bw,B=Bs[b],r=R[i];
      if(C.per==="hora"){if(r.h%pH===0)o+=`<text x="${x+bw/2}" y="${H-17}" text-anchor="middle" font-size="10" fill="currentColor" opacity=".7">${r.hh}</text>`;
        if(r.h===0||(i===0&&(24-r.h)*bw>=34))o+=`<text x="${x+1}" y="${H-4}" font-size="10" fill="currentColor" opacity=".8">${r.dia}</text>`;}
      else if(C.per==="turno"){''')
R('''      else if(r.c&&(C.per==="hora"||i%passo===0))o+=`<text x="${C.per==="hora"?x+1:x+bw/2}" y="${H-6}" ${C.per==="hora"?"":'text-anchor="middle"'} font-size="9.5" fill="currentColor" opacity=".65">${r.c}</text>`;''',
  '''      else if(r.c&&i%passo===0)o+=`<text x="${x+bw/2}" y="${H-6}" text-anchor="middle" font-size="9.5" fill="currentColor" opacity=".65">${r.c}</text>`;''')
# gráfico de linhas da máquina
R('''pb=C.per==="turno"?34:24,PW=W-pl-pr''','''pb=C.per==="dia"?24:34,PW=W-pl-pr''')
R('''    else if(C.per==="hora"){if(r.c)o+=`<text x="${x}" y="${H-7}" text-anchor="middle" font-size="10.5" fill="currentColor" opacity=".8">${r.c}</text><line x1="${x}" x2="${x}" y1="${pt}" y2="${pt+PH}" style="stroke:var(--line)" stroke-dasharray="2 3"/>`;}''',
  '''    else if(C.per==="hora"){const dx=n>1?PW/(n-1):PW,pH=[1,2,3,4,6,12].find(k=>k*dx>=18)||24;if(r.h%pH===0)o+=`<text x="${x}" y="${H-19}" text-anchor="middle" font-size="10" fill="currentColor" opacity=".65">${r.hh}</text>`;
      if(r.h===0||(i===0&&(24-r.h)*dx>=40))o+=`<text x="${x}" y="${H-5}" text-anchor="${i===0?"start":"middle"}" font-size="10.5" fill="currentColor" opacity=".8">${r.dia}</text>`;
      if(r.c)o+=`<line x1="${x}" x2="${x}" y1="${pt}" y2="${pt+PH}" style="stroke:var(--line)" stroke-dasharray="2 3"/>`;}''')
open(p,'w').write(s)
