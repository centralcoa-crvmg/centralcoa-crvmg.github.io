"""Aplicada no oficial em 15/12/2026 (pedido do usuário). Monit RPM — campo "Nº do equipamento".
- Pedido do usuário: igual ao "Código do operador", digitar o número do equipamento e ver as informações dele.
- Campo separado (há 48 códigos de operador com 5 dígitos, que podem bater com número de frota), ao lado do código do
  operador, com botão "Ver" (ou Enter). Abre a janela do equipamento (por hora do dia, por operador e por dia, com motor
  ligado, acima do limite, % do tempo, RPM máx., motor ocioso e % ocioso), respeitando os filtros de cima.
- Não achou: diz se o equipamento não aparece no monit, se está na BASE/MAQNELSON (fora do relatório), se não está em
  nenhuma frente ou se está fora dos filtros. A mensagem usa a mesma linha do código do operador."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

R('''<button type="button" class="btn small" id="mnCodBtn">Ver</button></span></label>''',
  '''<button type="button" class="btn small" id="mnCodBtn">Ver</button></span></label>
      <label>Nº do equipamento<span class="mncod"><input type="search" id="mnEqCod" inputmode="numeric" autocomplete="off" placeholder="Ex.: 62215"><button type="button" class="btn small" id="mnEqBtn">Ver</button></span></label>''')
R('''$("#mnCodBtn").addEventListener("click",mnCodBuscar);$("#mnCod").addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();mnCodBuscar();}});''',
  '''$("#mnCodBtn").addEventListener("click",mnCodBuscar);$("#mnCod").addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();mnCodBuscar();}});
/* número do equipamento: abre a janela da frota */
function mnEqBuscar(){const v=mnCodN($("#mnEqCod").value),msg=$("#mnCodMsg"),diz=(t,ruim)=>{msg.innerHTML=t;msg.hidden=!t;msg.style.color=ruim?"var(--late)":"";};
  if(!v)return diz("Digite o número do equipamento.",true);
  if(!MN.rows.length||!MN.res)return diz("Importe o monit primeiro.",true);
  const k=[...MN.res.EQ.keys()].find(x=>mnCodN(x)===v);
  if(k&&MN.res.EQ.get(k).lig>0){const e=MN.res.EQ.get(k);diz(`<b>${esc(k)}</b> · ${esc(mnTipoTxt(e.tipo))} · ${esc(e.g)} · <button type="button" class="lk" data-mneq="${esc(k)}">abrir de novo</button>`);mnAbrir("eq",k);return;}
  const rs=MN.rows.filter(r=>mnCodN(r.eq)===v);
  if(!rs.length)return diz(`Equipamento <b>${esc(v)}</b> não aparece no monit importado.`,true);
  const conta=rs.some(r=>mnConta(r));
  diz(`<b>${esc(rs[0].eq)}</b>: ${conta?"sem motor ligado com os filtros de cima (frente, equipamento, dia e hora). Mude os filtros para ver.":rs.some(r=>r.fora)?"está na BASE ou na MAQNELSON e fica fora do relatório (para ver, use \\"Incluir mesmo assim\\" no aviso de cima).":"não está em nenhuma frente no monit."}`,true);}
$("#mnEqBtn").addEventListener("click",mnEqBuscar);$("#mnEqCod").addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();mnEqBuscar();}});''')
open(p,'w').write(s)
