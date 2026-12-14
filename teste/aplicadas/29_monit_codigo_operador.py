"""Aplicada no oficial em 14/12/2026 (pedido do usuário). Monit RPM — campo "Código do operador".
- Pedido do usuário: digitar o código (matrícula) do operador no Monit e puxar as informações dele.
- Ao lado do "Buscar": campo "Código do operador" + botão "Ver" (ou Enter). O código é procurado na lista de operadores
  da Central (a mesma da Contingência, `molh_cont_oper_lista`, só leitura; a lista fica no banco, não no GitHub).
- Achou o nome no monit com os filtros de cima: abre a janela do operador (motor ligado, acima do limite, % do tempo,
  RPM máx., motor ocioso e % ocioso, por frota e por dia) e mostra "código · nome" embaixo dos filtros.
- Não achou: diz se o código não está na lista, se o operador não aparece no monit importado ou se está fora dos filtros.
- O nome é comparado sem acento, maiúsculas/minúsculas e espaços a mais. Depois de usar o campo, a janela de qualquer
  operador mostra o código dele no título."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

R('''      <label>Buscar<input type="search" id="mnBusca" placeholder="Colhedora ou operador"></label>
    </div>''',
  '''      <label>Buscar<input type="search" id="mnBusca" placeholder="Colhedora ou operador"></label>
      <label>Código do operador<span class="mncod"><input type="search" id="mnCod" inputmode="numeric" autocomplete="off" placeholder="Ex.: 6024743"><button type="button" class="btn small" id="mnCodBtn">Ver</button></span></label>
    </div>
    <p class="note" id="mnCodMsg" hidden style="margin:2px 0 8px;font-size:13px"></p>''')
R('''.mnhr-ct>b{font-size:14px}''','''.mnhr-ct>b{font-size:14px}.mncod{display:flex;gap:6px;align-items:center}.mncod input{width:9.5em}#mnCodMsg button.lk{background:none;border:0;padding:0;font:inherit;color:var(--sky,#1f6feb);text-decoration:underline;cursor:pointer}''')
R('''  else{const o=OP.get(k),jan=($("#mnHi").value==="00:00"&&$("#mnHf").value==="23:59")?"":` das ${$("#mnHi").value} às ${$("#mnHf").value} ·`;tit=`${esc(k)}<small>''',
  '''  else{const o=OP.get(k),jan=($("#mnHi").value==="00:00"&&$("#mnHf").value==="23:59")?"":` das ${$("#mnHi").value} às ${$("#mnHf").value} ·`,cod=MN.opsCod&&MN.opsCod.porNome.get(mnNorm(k));tit=`${esc(k)}${cod?` <span style="font-weight:400;opacity:.75">· código ${esc(cod)}</span>`:""}<small>''')
R('''document.addEventListener("click",e=>{const eq=e.target.closest("[data-mneq]"),op=e.target.closest("[data-mnop]");if(!eq&&!op)return;if(!MN.res)return;''',
  '''/* código do operador: procura o nome na lista de operadores (a mesma da Contingência) e abre a janela dele */
const mnNorm=s=>String(s||"").normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").toUpperCase().replace(/\\s+/g," ").trim();
const mnCodN=s=>String(s||"").replace(/\\D/g,"").replace(/^0+/,"");
async function mnOpsLista(){if(MN.opsCod)return MN.opsCod;const r=await rpc("molh_cont_oper_lista",{p_token:token,p_ambiente:OC_AMBIENTE});
  const porCod=new Map(),porNome=new Map();for(const [c,n] of (r&&r.lista)||[]){porCod.set(mnCodN(c),n);porNome.set(mnNorm(n),String(c));}
  MN.opsCod={porCod,porNome};return MN.opsCod;}
async function mnCodBuscar(){const v=mnCodN($("#mnCod").value),msg=$("#mnCodMsg"),diz=(t,ruim)=>{msg.innerHTML=t;msg.hidden=!t;msg.style.color=ruim?"var(--late)":"";};
  if(!v)return diz("Digite o código do operador.",true);
  if(!MN.rows.length||!MN.res)return diz("Importe o monit primeiro.",true);
  let L;try{diz("Procurando o código…");L=await mnOpsLista();}catch(e){return diz("Não deu para ler a lista de operadores: "+esc(e.message||String(e)),true);}
  const nome=L.porCod.get(v);if(!nome)return diz(`Código <b>${esc(v)}</b> não está na lista de operadores da Central (a mesma da Contingência).`,true);
  const alvo=mnNorm(nome),k=[...MN.res.OP.keys()].find(x=>mnNorm(x)===alvo);
  if(k&&MN.res.OP.get(k).lig>0){diz(`<b>${esc(v)}</b> · ${esc(nome)} · <button type="button" class="lk" data-mnop="${esc(k)}">abrir de novo</button>`);mnAbrir("op",k);return;}
  const noArq=MN.rows.some(r=>mnNorm(r.oper)===alvo);
  diz(`<b>${esc(v)}</b> · ${esc(nome)}: ${noArq?"sem motor ligado com os filtros de cima (frente, equipamento, dia e hora). Mude os filtros para ver.":"não aparece no monit importado."}`,true);}
$("#mnCodBtn").addEventListener("click",mnCodBuscar);$("#mnCod").addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();mnCodBuscar();}});
document.addEventListener("click",e=>{const eq=e.target.closest("[data-mneq]"),op=e.target.closest("[data-mnop]");if(!eq&&!op)return;if(!MN.res)return;''')
open(p,'w').write(s)
