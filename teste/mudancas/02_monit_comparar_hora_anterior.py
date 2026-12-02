"""Mudança: com um horário escolhido, compara cada frota e operador com o mesmo intervalo imediatamente anterior (ex.: 08:00–08:59 x 07:00–07:59)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R('''function mnCalc(){const LIMS=mnLims(),fr=$("#mnFrente").value,tp=$("#mnTipo").value,de=+$("#mnDe").value,ate=+$("#mnAte").value,hm2=v=>{const [h,mm]=(v||"0:0").split(":").map(Number);return (h||0)*60+(mm||0);},hi=hm2($("#mnHi").value||"00:00"),hf=hm2($("#mnHf").value||"23:59");''','''function mnCalc(o){o=o||{};const LIMS=mnLims(),fr=$("#mnFrente").value,tp=$("#mnTipo").value,de=+$("#mnDe").value,ate=+$("#mnAte").value,hm2=v=>{const [h,mm]=(v||"0:0").split(":").map(Number);return (h||0)*60+(mm||0);},hi=o.hi??hm2($("#mnHi").value||"00:00"),hf=o.hf??hm2($("#mnHf").value||"23:59"),viraDe=o.viraDe??null;''')
R('''const dentro=x=>{const k=mnDiaKey(x.t);if(k<de||k>ate)return false;if(hi===0&&hf>=1439)return true;const d=new Date(x.t),mi=d.getHours()*60+d.getMinutes();''','''const dentro=x=>{const d=new Date(x.t),mi=d.getHours()*60+d.getMinutes();const k=mnDiaKey(viraDe!=null&&mi>=viraDe?x.t+864e5:x.t);if(k<de||k>ate)return false;if(hi===0&&hf>=1439)return true;''')
R('''  MN.res={lim:''','''  const res__={lim:''')
R('''media:tot.lig?tot.exc/tot.lig:0};}''','''media:tot.lig?tot.exc/tot.lig:0};if(o.so)return res__;MN.res=res__;}
/* intervalo anterior, do mesmo tamanho, logo antes do escolhido (só quando não é o dia todo) */
function mnJanelaAnterior(){const hm2=v=>{const [h,mm]=(v||"0:0").split(":").map(Number);return (h||0)*60+(mm||0);},hi=hm2($("#mnHi").value||"00:00"),hf=hm2($("#mnHf").value||"23:59");
  if(hi===0&&hf>=1439)return null;const incl=hf%60===59,fimEx=(incl?hf+1:hf)%1440;let len=(fimEx-hi+1440)%1440;if(!len)return null;
  const ph=(hi-len+1440)%1440,pfEx=hi,pf=incl?(pfEx-1+1440)%1440:pfEx;const fmt=m=>String(Math.floor(m/60)).padStart(2,"0")+":"+String(m%60).padStart(2,"0");
  return {hi:ph,hf:pf,viraDe:hi-len<0?ph:null,txt:fmt(ph)+"–"+fmt(pf)};}''')
R('''function mnRender(){if(!MN.rows.length)return;mnCalc();''','''function mnRender(){if(!MN.rows.length)return;mnCalc();const JA=mnJanelaAnterior();MN.res.prev=JA?Object.assign(mnCalc({hi:JA.hi,hf:JA.hf,viraDe:JA.viraDe,so:true}),{txt:JA.txt}):null;''')
# colunas de comparação nas duas tabelas principais
R('''function mnLinhaTab(nome,x,extra,attr){''','''function mnComp(x,prev){if(!prev)return "";const p=x.lig?x.exc/x.lig:0;if(!prev.lig)return `<td class="num" style="color:var(--muted)">—</td><td class="num" style="color:var(--muted)">sem dados</td>`;
  const pp=prev.exc/prev.lig,d=(p-pp)*100,s=Math.abs(d)<0.05?"=":d>0?"▲":"▼",cor=s==="▲"?"var(--late)":s==="▼"?"var(--ok)":"var(--muted)";
  return `<td class="num">${mnPct(pp)}</td><td class="num" style="color:${cor};font-weight:700">${s} ${Math.abs(d).toLocaleString("pt-BR",{minimumFractionDigits:1,maximumFractionDigits:1})} p.p.</td>`;}
function mnLinhaTab(nome,x,extra,attr){''')
R('''<td class="num ${po>ocl?"exc":"okc"}">${mnPct(po)}</td></tr>`;}''','''<td class="num ${po>ocl?"exc":"okc"}">${mnPct(po)}</td>${x.__cmp??""}</tr>`;}''')
R('''<th class="num">% ocioso</th></tr></thead>`;''','''<th class="num">% ocioso</th>${mnCab.comp||""}</tr></thead>`;''')
R('''  $("#mnEq").className="mnt";$("#mnOp").className="mnt";''','''  $("#mnEq").className="mnt";$("#mnOp").className="mnt";
  const PV=MN.res.prev;mnCab.comp=PV?`<th class="num">% anterior<br><span style="font-weight:400;text-transform:none">${PV.txt}</span></th><th class="num">Variação</th>`:"";
  for(const [k,e] of eqs)e.__cmp=PV?mnComp(e,PV.EQ.get(k)||{lig:0}):"";for(const [k,o] of ops)o.__cmp=PV?mnComp(o,PV.OP.get(k)||{lig:0}):"";''')
R('''  $("#mnKpis").hidden=false;$("#mnRes").hidden=false;}''','''  mnCab.comp="";for(const [,e] of eqs)delete e.__cmp;for(const [,o] of ops)delete o.__cmp;
  if(PV){const pt=PV.tot.lig?PV.tot.exc/PV.tot.lig:0,d=(media-pt)*100;const el=document.querySelector("#mnKpis .kpi.late .lbl:last-child");if(el)el.innerHTML+=` · anterior (${PV.txt}): <b>${mnPct(pt)}</b> ${Math.abs(d)<0.05?"=":d>0?"▲":"▼"} ${Math.abs(d).toLocaleString("pt-BR",{maximumFractionDigits:1})} p.p.`;
    $("#mnNotaEq").textContent+=` · comparação: mesmo intervalo logo antes (${PV.txt}); ▲ = subiu (piorou), ▼ = caiu (melhorou)`;}
  $("#mnKpis").hidden=false;$("#mnRes").hidden=false;}''')
open(p,'w').write(s)
