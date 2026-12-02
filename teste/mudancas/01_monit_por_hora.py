"""Mudança: evolução por hora do dia na janela da frota (aba Monit)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R('''const EQ=new Map(),OP=new Map(),EO=new Map(),DIA=new Map();''','''const EQ=new Map(),OP=new Map(),EO=new Map(),DIA=new Map(),HR=new Map();''')
R('''dd=ac(DIA,eq+"|"+x.oper+"|"+mnDiaKey(x.t),{eq,oper:x.oper,dia:mnDiaKey(x.t)});
      for(const a of [e,o,eo,dd]){''','''dd=ac(DIA,eq+"|"+x.oper+"|"+mnDiaKey(x.t),{eq,oper:x.oper,dia:mnDiaKey(x.t)}),hh=ac(HR,eq+"|"+new Date(x.t).getHours(),{eq,h:new Date(x.t).getHours()});
      for(const a of [e,o,eo,dd,hh]){''')
R('''ac(DIA,eq+"|"+x.oper+"|"+mnDiaKey(x.t),{eq,oper:x.oper,dia:mnDiaKey(x.t)}).oc+=v;}''','''ac(DIA,eq+"|"+x.oper+"|"+mnDiaKey(x.t),{eq,oper:x.oper,dia:mnDiaKey(x.t)}).oc+=v;ac(HR,eq+"|"+new Date(x.t).getHours(),{eq,h:new Date(x.t).getHours()}).oc+=v;}''')
R('''tipos:tiposUsados,mediaTipo,EQ,OP,EO,DIA,tot,''','''tipos:tiposUsados,mediaTipo,EQ,OP,EO,DIA,HR,tot,''')
R('''function mnAbrir(tipo,k,voltar){''','''function mnHoras(k){const e=MN.res.EQ.get(k),tol=mnTol(e.tipo),ocl=(+$("#mnOc").value||10)/100;
  const H=Array.from({length:24},(_,h)=>MN.res.HR.get(k+"|"+h)||{h,lig:0,exc:0,oc:0,max:0});const usadas=H.filter(x=>x.lig>0);
  if(!usadas.length)return "";
  const BH=130,top=18,bw=24,gap=7.5,x0=14,W=x0+24*(bw+gap)+64;let bars="";
  H.forEach((x,h)=>{const p=x.lig?x.exc/x.lig:0,hgt=Math.round(p*BH),X=x0+h*(bw+gap),Y=top+BH-hgt,cor=x.lig?(p>tol?"var(--late)":"var(--sky,#1f6feb)"):"var(--line)";
    bars+=`<rect x="${X}" y="${x.lig?Y:top+BH-2}" width="${bw}" height="${x.lig?Math.max(hgt,1):2}" rx="3" fill="${cor}"><title>${String(h).padStart(2,"0")}h · ${mnHM(x.lig)} h ligado · ${mnPct(p)} acima de ${mnNum(e.lim)} RPM · ocioso ${mnPct(x.lig?x.oc/x.lig:0)}</title></rect>`;
    if(x.lig)bars+=`<text x="${X+bw/2}" y="${Y-4}" text-anchor="middle" font-size="10" fill="currentColor">${Math.round(p*100)}</text>`;
    bars+=`<text x="${X+bw/2}" y="${top+BH+14}" text-anchor="middle" font-size="10" fill="currentColor" opacity=".7">${String(h).padStart(2,"0")}</text>`;});
  const yt=top+BH-tol*BH;
  const svg=`<svg viewBox="0 0 ${W} ${top+BH+22}" width="100%" role="img" aria-label="Percentual do tempo acima do limite de RPM por hora do dia" style="display:block;max-width:100%;color:var(--ink,#13233a)">${bars}<line x1="${x0-4}" x2="${x0+24*(bw+gap)}" y1="${yt}" y2="${yt}" stroke="var(--late)" stroke-dasharray="4 4" opacity=".6"/><text x="${x0+24*(bw+gap)+4}" y="${yt+3}" font-size="10" fill="var(--late)">média</text><text x="${x0+24*(bw+gap)+4}" y="${yt+15}" font-size="10" fill="var(--late)">${mnPct(tol)}</text></svg>`;
  const pior=[...usadas].filter(x=>x.lig>=600).sort((a,b)=>b.exc/b.lig-a.exc/a.lig).slice(0,3).map(x=>String(x.h).padStart(2,"0")+"h").join(", ");
  return `<h3 style="margin:12px 0 4px;font-size:14px">Por hora do dia</h3>
    <p class="note" style="margin:0 0 6px;color:var(--muted);font-size:12.5px">% do motor ligado acima de ${mnNum(e.lim)} RPM em cada hora, somando todos os dias do filtro${pior?` · horários piores: <b>${pior}</b>`:""}. Barra vermelha = acima da média; passe o mouse para ver os detalhes.</p>
    <div class="tablebox" style="padding:8px 6px">${svg}</div>
    <details style="margin-top:6px"><summary style="cursor:pointer;font-size:13px">Ver tabela por hora</summary><div class="tablebox" style="margin-top:6px"><table class="mnt">${mnCab("Hora","")}<tbody>${usadas.map(x=>mnLinhaTab(String(x.h).padStart(2,"0")+":00–"+String(x.h).padStart(2,"0")+":59",x,"")).join("")}</tbody></table></div></details>`;}
function mnAbrir(tipo,k,voltar){''')
R('''    html=`<div class="tablebox"><table class="mnt">${mnCab("Operador",`<th class="num">% do tempo da frota</th>`)}''','''    html=mnHoras(k)+`<h3 style="margin:12px 0 6px;font-size:14px">Por operador</h3><div class="tablebox"><table class="mnt">${mnCab("Operador",`<th class="num">% do tempo da frota</th>`)}''')
open(p,'w').write(s)
