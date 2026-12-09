"""Aplicada no oficial em 09/12/2026 (pedido do usuário): Monit RPM sem as frotas que estão na BASE ou na MAQNELSON.
- A planilha de disponibilidade (Google Drive, coleta de 5 em 5 min) tem na coluna D ("CÓDIGO") o código da frente ou o
  lugar onde a frota está ("BASE", "MAQNELSON"). A coleta passou a guardar esse valor (disp_maquina_atual.local) e o banco
  guarda as mudanças com início e fim (disp_local_hist), em `supabase/monit_base.sql`.
- Na aba Monit, as leituras de uma frota no período em que ela estava na BASE ou na MAQNELSON saem de tudo (tabelas,
  gráficos, relatório em imagem e texto). Antes do começo do histórico (09/12/2026) vale a primeira situação vista.
- Aviso acima dos filtros com as frotas tiradas, o lugar e o período das leituras tiradas, a hora da última atualização da
  planilha e a opção "Incluir mesmo assim" (lembrada no navegador).
- Função do banco: molh_monit_locais (só leitura, igual para oficial e teste)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

# estilo do aviso
R('.mnsalvo.erro{color:var(--late)}','.mnsalvo.erro{color:var(--late)}.mnbase{margin:10px 0 0;padding:9px 12px;border:1px solid var(--line);border-left:4px solid var(--warn,#c98a00);border-radius:8px;background:var(--panel-2,var(--panel));font-size:13px;line-height:1.5}.mnbase b{font-weight:600}.mnbase .mnbl{display:flex;flex-wrap:wrap;gap:4px 14px;margin:4px 0}.mnbase label{display:flex;flex-direction:row;gap:6px;align-items:center;cursor:pointer;color:var(--muted);width:max-content;margin-top:4px;font-size:13px}.mnbase label input{width:auto;margin:0}.mnbase.erro{border-left-color:var(--late);color:var(--late)}')
# aviso logo abaixo da linha do arquivo
R('''      <span class="mnsalvo" id="mnSalvo"></span>
    </div>''','''      <span class="mnsalvo" id="mnSalvo"></span>
    </div>
    <div class="mnbase" id="mnBase" hidden></div>''')
# as contas passam a ignorar as leituras tiradas (a menos que "Incluir mesmo assim" esteja marcado)
R('const mnEhFrente=g=>/^frente\\b/i.test(String(g||"").trim());',
  '''const mnEhFrente=g=>/^frente\\b/i.test(String(g||"").trim());
/* leitura que conta: grupo FRENTE e frota fora da BASE/MAQNELSON na hora da leitura (planilha de disponibilidade) */
const mnConta=r=>mnEhFrente(r.g)&&!(r.fora&&!(MN.base&&MN.base.incluir));''')
s=s.replace('MN.rows.filter(r=>mnEhFrente(r.g)&&','MN.rows.filter(r=>mnConta(r)&&')
s=s.replace('if(!mnEhFrente(r.g))continue;','if(!mnConta(r))continue;')
s=s.replace('c&&mnEhFrente(r.g)?','c&&mnConta(r)?')
s=s.replace('MN.rows.filter(r=>mnEhFrente(r.g)).map(','MN.rows.filter(r=>mnConta(r)).map(')
# carrega a situação da planilha junto com os parâmetros e ao voltar para a aba
R('MN.limSujo=true;mnLimTab();mnParCarregar();}','MN.limSujo=true;mnLimTab();mnParCarregar();mnBaseCarregar(true);}')
R('async function mnRestaurar(){if(!token||MN.restaurando)return;','async function mnRestaurar(){if(MN.rows.length)mnBaseCarregar();if(!token||MN.restaurando)return;')
R('/* ao abrir a aba: traz o último monit salvo, se for diferente do que está na tela */','''/* BASE / MAQNELSON pela planilha de disponibilidade: marca r.fora nas leituras do período em que a frota estava lá */
const MN_FORA=/BASE|NELSON/i;
try{MN.base={incluir:localStorage.getItem("molh_monit_base_incluir")==="1"};}catch(e){MN.base={incluir:false};}
async function mnBaseCarregar(novo){if(!token||!MN.rows.length)return;let t0=Infinity,t1=-Infinity;for(const r of MN.rows){if(r.t<t0)t0=r.t;if(r.t>t1)t1=r.t;}
  const k=t0+"|"+t1,agora=Date.now();if(!novo&&MN.base.k===k&&(MN.base.busca||agora-(MN.base.em||0)<4*60e3))return;
  MN.base.k=k;MN.base.busca=true;const rowsRef=MN.rows;
  try{const L=await rpc("molh_monit_locais",{p_token:token,p_ambiente:OC_AMBIENTE,p_ini:new Date(t0-36e5).toISOString(),p_fim:new Date(t1).toISOString()});
    if(MN.rows!==rowsRef||MN.base.k!==k)return;
    const ini=L&&L.inicio?Date.parse(L.inicio):Infinity,per=new Map(),pri=new Map();
    for(const x of (L&&L.periodos)||[])if(MN_FORA.test(x.local)){const f=String(x.frota);(per.get(f)||per.set(f,[]).get(f)).push({l:x.local,d:Date.parse(x.desde),a:x.ate?Date.parse(x.ate):Infinity});}
    for(const x of (L&&L.primeiro)||[])if(MN_FORA.test(x.local))pri.set(String(x.frota),x.local);
    const res=new Map();
    for(const r of MN.rows){const f=String(r.eq);let l=null;
      if(r.t<ini)l=pri.get(f)||null;else{const P=per.get(f);if(P)for(const p of P)if(r.t>=p.d&&r.t<p.a){l=p.l;break;}}
      r.fora=l;if(l&&mnEhFrente(r.g)){const o=res.get(f)||res.set(f,{f,l,t0:r.t,t1:r.t,n:0,tipo:r.tipo}).get(f);o.n++;if(r.t<o.t0)o.t0=r.t;if(r.t>o.t1)o.t1=r.t;}}
    Object.assign(MN.base,{ok:true,erro:null,em:agora,lista:[...res.values()].sort((a,b)=>a.f.localeCompare(b.f)),atual:L&&L.atualizado_em,inicio:L&&L.inicio});}
  catch(err){if(MN.base.k===k){MN.base.erro=msgErr?msgErr(err):String(err.message||err);MN.base.ok=false;}}
  finally{if(MN.base.k===k)MN.base.busca=false;}
  mnBaseTxt();MN.limSujo=true;mnLimTab();mnRender();}
function mnBaseTxt(){const box=$("#mnBase");if(!box)return;const B=MN.base;
  if(!MN.rows.length||(!B.erro&&!(B.lista&&B.lista.length))){box.hidden=true;box.innerHTML="";return;}
  box.hidden=false;box.className="mnbase"+(B.erro?" erro":"");
  if(B.erro){box.textContent="Não deu para conferir na planilha de disponibilidade quais frotas estão na BASE ou na MAQNELSON ("+B.erro+"). Todas as frotas estão no relatório.";return;}
  const hm=t=>{const d=new Date(t);return mnDia(t).slice(0,5)+" "+String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0");};
  const ini=B.inicio?Date.parse(B.inicio):null,antes=ini&&B.lista.some(x=>x.t0<ini);
  box.innerHTML=`<b>${B.incluir?"Frotas na BASE ou na MAQNELSON (incluídas a pedido)":"Fora do relatório: frotas na BASE ou na MAQNELSON"}</b> · planilha de disponibilidade atualizada em ${B.atual?hm(Date.parse(B.atual)):"—"}
    <div class="mnbl">${B.lista.map(x=>`<span><b>${esc(x.f)}</b> ${esc(mnTipoTxt?mnTipoTxt(x.tipo):x.tipo)} · ${esc(x.l)} · leituras de ${hm(x.t0)} a ${hm(x.t1)}</span>`).join("")}</div>
    ${antes?`<span class="note" style="color:var(--muted)">Antes de ${hm(ini)} a Central ainda não guardava esse histórico: vale a situação da primeira atualização vista.</span> `:""}<label><input type="checkbox" id="mnBaseIncl"${B.incluir?" checked":""}> Incluir mesmo assim</label>`;}
document.addEventListener("change",e=>{if(e.target.id!=="mnBaseIncl")return;MN.base.incluir=e.target.checked;try{localStorage.setItem("molh_monit_base_incluir",MN.base.incluir?"1":"0");}catch(x){}mnBaseTxt();MN.limSujo=true;mnLimTab();mnRender();});
/* ao abrir a aba: traz o último monit salvo, se for diferente do que está na tela */''')
open(p,'w').write(s)
