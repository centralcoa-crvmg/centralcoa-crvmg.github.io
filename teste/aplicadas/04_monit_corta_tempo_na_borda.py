"""Mudança (03/12/2026, direto no oficial a pedido do usuário): cada leitura do monit vale o tempo até a próxima
(no máximo 10 min), mas agora esse tempo é cortado na borda do intervalo escolhido. Antes, a leitura das 08:57:53
com a próxima só às 09:04:12 contava os 6:19 inteiros na hora das 08 (a 62525 deu 1:04 em 08:00–08:59).
Agora conta só a parte dentro do intervalo, e a leitura que começa antes e entra no intervalo conta a parte de dentro.
Vale para motor ligado, tempo acima do limite, motor ocioso, por dia e por hora (cada pedaço vai para a sua hora)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)

R('''    const dentro=x=>{const d=new Date(x.t),mi=d.getHours()*60+d.getMinutes();const k=mnDiaKey(viraDe!=null&&mi>=viraDe?x.t+864e5:x.t);if(k<de||k>ate)return false;if(hi===0&&hf>=1439)return true;const incl=hf%60===59;return hi<=hf?(mi>=hi&&(incl?mi<=hf:mi<hf)):(mi>=hi||(incl?mi<=hf:mi<hf));};
''','''    const dentroT=ts=>{const d=new Date(ts),mi=d.getHours()*60+d.getMinutes();const k=mnDiaKey(viraDe!=null&&mi>=viraDe?ts+864e5:ts);if(k<de||k>ate)return false;if(hi===0&&hf>=1439)return true;const incl=hf%60===59;return hi<=hf?(mi>=hi&&(incl?mi<=hf:mi<hf)):(mi>=hi||(incl?mi<=hf:mi<hf));};
    /* cada leitura vale até a próxima, mas só a parte dentro do intervalo escolhido conta, e cada pedaço vai para a sua hora e o seu dia */
    const minInfo=m=>{let v=MINC.get(m);if(!v){const ts=m*6e4;v={ok:dentroT(ts),h:new Date(ts).getHours(),dia:mnDiaKey(ts)};MINC.set(m,v);}return v;};
    const partes=x=>{const out=[];if(!(x.d>0))return out;const fim=x.t+x.d*1000;let t=x.t;
      while(t<fim){const m=Math.floor(t/6e4),nx=Math.min(fim,(m+1)*6e4),I=minInfo(m);
        if(I.ok){const u=out[out.length-1];if(u&&u.h===I.h&&u.dia===I.dia&&u.fim===t){u.s+=(nx-t)/1000;u.fim=nx;}else out.push({h:I.h,dia:I.dia,s:(nx-t)/1000,fim:nx});}
        t=nx;}
      return out;};
    const PL=L.map(partes);
''')
R('''    for(const x of L){if(!x.lig||!dentro(x))continue;const e=ac(EQ,eq,{g:x.g,tipo:x.tipo,lim}),o=ac(OP,x.oper),eo=ac(EO,eq+"|"+x.oper,{eq,oper:x.oper,g:x.g}),dd=ac(DIA,eq+"|"+x.oper+"|"+mnDiaKey(x.t),{eq,oper:x.oper,dia:mnDiaKey(x.t)}),hh=ac(HR,eq+"|"+new Date(x.t).getHours(),{eq,h:new Date(x.t).getHours()});
      for(const a of [e,o,eo,dd,hh]){a.lig+=x.d;if(x.rpm>lim)a.exc+=x.d;if(x.rpm>a.max)a.max=x.rpm;}e.g=x.g;}
''','''    for(let n=0;n<L.length;n++){const x=L[n],P=PL[n];if(!x.lig||!P.length)continue;let sd=0;for(const pd of P)sd+=pd.s;
      const e=ac(EQ,eq,{g:x.g,tipo:x.tipo,lim}),o=ac(OP,x.oper),eo=ac(EO,eq+"|"+x.oper,{eq,oper:x.oper,g:x.g});
      for(const a of [e,o,eo]){a.lig+=sd;if(x.rpm>lim)a.exc+=sd;if(x.rpm>a.max)a.max=x.rpm;}
      for(const pd of P){const dd=ac(DIA,eq+"|"+x.oper+"|"+pd.dia,{eq,oper:x.oper,dia:pd.dia}),hh=ac(HR,eq+"|"+pd.h,{eq,h:pd.h});
        for(const a of [dd,hh]){a.lig+=pd.s;if(x.rpm>lim)a.exc+=pd.s;if(x.rpm>a.max)a.max=x.rpm;}}
      e.g=x.g;}
''')
R('''        if(dur>90){const k=(dur-90)/dur;for(let q=i;q<j;q++){const x=L[q];if(!dentro(x))continue;const v=x.d*k;
          ac(EQ,eq,{g:x.g}).oc+=v;ac(OP,x.oper).oc+=v;ac(EO,eq+"|"+x.oper,{eq,oper:x.oper,g:x.g}).oc+=v;ac(DIA,eq+"|"+x.oper+"|"+mnDiaKey(x.t),{eq,oper:x.oper,dia:mnDiaKey(x.t)}).oc+=v;ac(HR,eq+"|"+new Date(x.t).getHours(),{eq,h:new Date(x.t).getHours()}).oc+=v;}
          const x0=L[i];if(dentro(x0)){ac(EQ,eq,{g:x0.g}).par++;ac(OP,x0.oper).par++;}}''',
'''        if(dur>90){const k=(dur-90)/dur;let algum=false;for(let q=i;q<j;q++){const x=L[q];for(const pd of PL[q]){algum=true;const v=pd.s*k;
          ac(EQ,eq,{g:x.g}).oc+=v;ac(OP,x.oper).oc+=v;ac(EO,eq+"|"+x.oper,{eq,oper:x.oper,g:x.g}).oc+=v;ac(DIA,eq+"|"+x.oper+"|"+pd.dia,{eq,oper:x.oper,dia:pd.dia}).oc+=v;ac(HR,eq+"|"+pd.h,{eq,h:pd.h}).oc+=v;}}
          const x0=L[i];if(algum){ac(EQ,eq,{g:x0.g}).par++;ac(OP,x0.oper).par++;}}''')
# cache dos minutos, um por cálculo
R('''  const nv=()=>({lig:0,exc:0,oc:0,max:0,par:0});const EQ=new Map(),OP=new Map(),EO=new Map(),DIA=new Map(),HR=new Map();''',
  '''  const nv=()=>({lig:0,exc:0,oc:0,max:0,par:0});const EQ=new Map(),OP=new Map(),EO=new Map(),DIA=new Map(),HR=new Map(),MINC=new Map();''')
open(p,'w').write(s)
