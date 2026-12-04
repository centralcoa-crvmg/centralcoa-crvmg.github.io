"""Mudança (04/12/2026): Monit RPM — o texto do relatório (WhatsApp) passa a ter o "hora a hora".
- No GERAL e em cada frente: uma linha por hora com motor ligado, com os minutos acima do limite de RPM e os minutos de
  motor ocioso daquela hora (e o % do motor ligado na hora). Respeita os mesmos filtros do relatório (dias, horário,
  frentes, tipo). Com mais de um dia no período, a linha leva o dia (ex.: 03/12 08h).
- A conta (mnCalc) passa a somar também por dia e hora (HD), com as mesmas regras de tempo acima do limite e de ocioso.
- Com uma hora só (relatório de 08:00 às 08:59, por exemplo), o hora a hora não aparece, porque repetiria o total.
- A imagem do relatório não muda."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

# ---------- conta por dia e hora ----------
R('const EQ=new Map(),OP=new Map(),EO=new Map(),DIA=new Map(),HR=new Map(),MINC=new Map();',
  'const EQ=new Map(),OP=new Map(),EO=new Map(),DIA=new Map(),HR=new Map(),HD=new Map(),MINC=new Map();')
R('for(const a of [dd,hh]){a.lig+=pd.s;if(x.rpm>x.lim)a.exc+=pd.s;',
  'for(const a of [dd,hh,ac(HD,pd.dia*100+pd.h,{dia:pd.dia,h:pd.h})]){a.lig+=pd.s;if(x.rpm>x.lim)a.exc+=pd.s;')
R('ac(HR,eq+"|"+pd.h,{eq,h:pd.h}).oc+=v;}}',
  'ac(HR,eq+"|"+pd.h,{eq,h:pd.h}).oc+=v;ac(HD,pd.dia*100+pd.h,{dia:pd.dia,h:pd.h}).oc+=v;}}')
R('EQ,OP,EO,DIA,HR,tot,media:','EQ,OP,EO,DIA,HR,HD,tot,media:')

# ---------- texto: hora a hora no geral e em cada frente ----------
R('''function mnRelTexto(){const D=mnRelDados(),T=D.R.tot,L=[];''',
  '''/* linhas "hora a hora" do texto: minutos acima do limite e de motor ocioso em cada hora com motor ligado */
function mnRelHoras(HD){const hs=[...(HD||new Map()).values()].filter(x=>x.lig>0).sort((a,b)=>a.dia-b.dia||a.h-b.h);
  const varios=new Set(hs.map(x=>x.dia)).size>1,dd=k=>String(k%100).padStart(2,"0")+"/"+String(Math.floor(k/100)%100).padStart(2,"0");
  const tm=sec=>{const m=Math.round(sec/60);return m<60?m+" min":mnHM(sec)+" h";};
  return hs.map(x=>(varios?dd(x.dia)+" ":"")+String(x.h).padStart(2,"0")+"h — acima "+tm(x.exc)+" ("+mnP(x.exc,x.lig)+") · ocioso "+tm(x.oc)+" ("+mnP(x.oc,x.lig)+")");}
function mnRelTexto(){const D=mnRelDados(),T=D.R.tot,L=[];''')
R('''    "Frotas acima de "+mnPL(D.excL)+" de RPM: "+D.nExc+" de "+D.nTodos,"Frotas acima de "+mnPL(D.ocl)+" de motor ocioso: "+D.nOc+" de "+D.nTodos);''',
  '''    "Frotas acima de "+mnPL(D.excL)+" de RPM: "+D.nExc+" de "+D.nTodos,"Frotas acima de "+mnPL(D.ocl)+" de motor ocioso: "+D.nOc+" de "+D.nTodos);
  {const hs=mnRelHoras(D.R.HD);if(hs.length>1)L.push("","_Hora a hora (acima do limite · motor ocioso):_",...hs);}''')
R('''      "Acima do limite "+mnHM(f.tot.exc)+" h ("+mnP(f.tot.exc,f.tot.lig)+")");''',
  '''      "Acima do limite "+mnHM(f.tot.exc)+" h ("+mnP(f.tot.exc,f.tot.lig)+")");
    {const hs=mnRelHoras(f.HD);if(hs.length>1)L.push("_Hora a hora:_",...hs);}''')
R('''return {fr,nome:fr.trim().toUpperCase(),tot:C.tot,rpm,oc,n:eqs.length};}''',
  '''return {fr,nome:fr.trim().toUpperCase(),tot:C.tot,HD:C.HD,rpm,oc,n:eqs.length};}''')
open(p,'w').write(s)
