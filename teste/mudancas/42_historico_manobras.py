"""Em avaliação (23/12/2026, pedido do usuário). Manobras › Histórico: "quero ter um histórico de manobras caso alguém precise".
- Período: Hoje, 7, 30 ou 90 dias, último ano ou **Tudo** (até 10 anos; o banco guarda tudo, nada é apagado sozinho).
- Campo **Buscar**: acha por máquina ou carga, origem, destino, motorista, quem pediu, observação ou quem lançou.
- Contagem do que está na lista e planilha (CSV) com o que estiver filtrado."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
R('[[7,"Últimos 7 dias"],[30,"Últimos 30 dias"],[90,"Últimos 90 dias"],[365,"Último ano"]]','[[1,"Hoje"],[7,"Últimos 7 dias"],[30,"Últimos 30 dias"],[90,"Últimos 90 dias"],[365,"Último ano"],[3660,"Tudo"]]')
R('''<label>Frota<input id="mbFF" value="${esc(MB.fF)}" placeholder="Número"></label>''','''<label>Frota<input id="mbFF" value="${esc(MB.fF)}" placeholder="Número"></label><label>Buscar<input id="mbFB" value="${esc(MB.fB||"")}" placeholder="Máquina, destino, motorista…"></label>''')
R('''<button class="btn ghost" type="button" id="mbCsv">Baixar planilha (CSV)</button></div>''','''<button class="btn ghost" type="button" id="mbCsv">Baixar planilha (CSV)</button></div><p class="note" id="mbHN" style="margin:0 0 10px"></p>''')
R('''const mbFiltra=(fid,t0)=>{const f=byId(MB.frotas,fid);return f&&(!MB.fT||f.tipo===MB.fT)&&(!MB.fF||f.numero.toUpperCase().includes(MB.fF.trim().toUpperCase()))&&new Date(t0)>=Date.now()-MB.dias*864e5;};''',
  '''const mbIni=()=>{if(MB.dias===1){const d=new Date();d.setHours(0,0,0,0);return d.getTime();}return Date.now()-MB.dias*864e5;},mbNorm=t=>String(t||"").normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").toLowerCase();
const mbFiltra=(fid,t0,x)=>{const f=byId(MB.frotas,fid);if(!(f&&(!MB.fT||f.tipo===MB.fT)&&(!MB.fF||f.numero.toUpperCase().includes(MB.fF.trim().toUpperCase()))&&new Date(t0)>=mbIni()))return false;const b=mbNorm((MB.fB||"").trim());return !b||mbNorm([f.numero,f.modelo,...(x||[])].join(" ")).includes(b);};''')
R('''const mbHist=()=>MB.fK==="apt"?[]:MB.manobras.filter(m=>mbFiltra(m.frota_id,m.saida));''','''const mbHist=()=>MB.fK==="apt"?[]:MB.manobras.filter(m=>mbFiltra(m.frota_id,m.saida,[m.atividade,m.carga,m.origem,m.destino,m.motorista,m.pedido_por,m.obs,m.lancado_por,m.encerrado_por]));''')
R('''const mbHistA=()=>MB.fK==="man"?[]:(MB.apontamentos||[]).filter(a=>mbFiltra(a.frota_id,a.inicio));''','''const mbHistA=()=>MB.fK==="man"?[]:(MB.apontamentos||[]).filter(a=>mbFiltra(a.frota_id,a.inicio,[MB_P[a.situacao],a.motivo,a.lancado_por,a.encerrado_por]));''')
R('''if(tb&&MB.aba==="historico"){tb.innerHTML=''','''if(tb&&MB.aba==="historico"){const nH=mbHist().length,nA=mbHistA().length,hn=$("#mbHN");if(hn)hn.textContent=`${nH} ${nH===1?"manobra":"manobras"}${nA?` e ${nA} ${nA===1?"apontamento":"apontamentos"}`:""} no período.`;tb.innerHTML=''')
R('''if(e.target.id==="mbFF"){MB.fF=e.target.value;mbLista();}''','''if(e.target.id==="mbFF"){MB.fF=e.target.value;mbLista();}if(e.target.id==="mbFB"){MB.fB=e.target.value;mbLista();}''')
R('''"Manobras.csv");return;}''','''"Histórico de manobras "+toLocalInput(new Date()).slice(0,10)+".csv");return;}''')
open(p,"w").write(s)
