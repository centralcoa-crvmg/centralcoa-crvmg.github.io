"""Mudança (04/12/2026): Monit RPM — o último monit importado fica salvo no sistema para todos, até a próxima importação.
- Ao importar: as leituras já lidas vão compactadas (gzip + base64, colunas com dicionário) em partes de até 1 MB para o
  banco (molh_monit_parte_salvar + molh_monit_publicar); vira o monit atual do ambiente.
- Ao abrir o Monit RPM (e ao entrar no sistema nessa aba): se o monit salvo for diferente do que está na tela, carrega
  (molh_monit_atual + molh_monit_parte) e mostra quem importou e quando. Se alguém importar outro, quem abrir a aba vê o novo.
- A base de teste grava e lê no ambiente 'teste' (separado do oficial).
- Banco: supabase/monit_atual.sql."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

R('.mnarq{color:var(--muted);font-size:13.5px}',
  '.mnarq{color:var(--muted);font-size:13.5px}.mnsalvo{flex-basis:100%;font-size:12.5px;color:var(--muted)}.mnsalvo:empty{display:none}.mnsalvo.ok{color:var(--ok)}.mnsalvo.erro{color:var(--late)}')
R('O arquivo é lido só neste navegador; nada é gravado no sistema.',
  'O último monit importado fica salvo no sistema para todos e continua na tela até a próxima importação.')
R('      <span class="mnarq" id="mnArq">Nenhum arquivo carregado.</span>',
  '      <span class="mnarq" id="mnArq">Nenhum arquivo carregado.</span>\n      <span class="mnsalvo" id="mnSalvo"></span>')

# ---------- funções ----------
R('function mnSalvaLims(){',
  r'''/* ===== monit salvo para todos: fica na tela até a próxima importação ===== */
const MN_PARTE=1000000;
const mnB64=u8=>{let t="";for(let i=0;i<u8.length;i+=32768)t+=String.fromCharCode.apply(null,u8.subarray(i,i+32768));return btoa(t);};
const mnDeB64=b=>{const t=atob(b),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);return u;};
async function mnGz(txt){if(typeof CompressionStream==="undefined")return {z:0,b:mnB64(new TextEncoder().encode(txt))};
  return {z:1,b:mnB64(new Uint8Array(await new Response(new Blob([txt]).stream().pipeThrough(new CompressionStream("gzip"))).arrayBuffer()))};}
async function mnDesGz(b,z){const u=mnDeB64(b);if(!z)return new TextDecoder().decode(u);return await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream("gzip"))).text();}
/* leituras em colunas, com dicionário para os textos e o horário em segundos (diferença da leitura anterior) */
function mnEmpacotar(rows){const R=[...rows].sort((a,b)=>a.eq<b.eq?-1:a.eq>b.eq?1:a.t-b.t),D={eq:[],est:[],oper:[],g:[],tipo:[],motivo:[]},M={};for(const k in D)M[k]=new Map();
  const id=(k,v)=>{let i=M[k].get(v);if(i===undefined){i=D[k].length;D[k].push(v);M[k].set(v,i);}return i;};
  const C={t:[],lig:[],rpm:[],eq:[],est:[],oper:[],g:[],tipo:[],motivo:[]};let ts=0;
  for(const r of R){const x=Math.round(r.t/1000);C.t.push(x-ts);ts=x;C.lig.push(r.lig?1:0);C.rpm.push(Math.round((+r.rpm||0)*10)/10);for(const k in D)C[k].push(id(k,r[k]));}
  return JSON.stringify({v:1,D,C});}
function mnDesempacotar(txt){const {D,C}=JSON.parse(txt),n=C.t.length,out=new Array(n);let ts=0;
  for(let i=0;i<n;i++){ts+=C.t[i];out[i]={eq:D.eq[C.eq[i]],t:ts*1000,est:D.est[C.est[i]],lig:!!C.lig[i],rpm:C.rpm[i],oper:D.oper[C.oper[i]],g:D.g[C.g[i]],tipo:D.tipo[C.tipo[i]],motivo:D.motivo[C.motivo[i]]};}
  return out;}
const mnQuando=iso=>{const d=new Date(iso);return isNaN(d)?"":d.toLocaleString("pt-BR",{day:"2-digit",month:"2-digit",hour:"2-digit",minute:"2-digit"}).replace(",","");};
function mnSalvoTxt(){const el=$("#mnSalvo"),I=MN.salvoInfo;if(!el)return;el.className="mnsalvo ok";
  el.textContent=I?`Salvo para todos · importado por ${I.nome||"—"} em ${mnQuando(I.em)} · fica na tela até a próxima importação`:"";}
function mnArqTxt(){let t0=Infinity,t1=-Infinity;for(const r of MN.rows){if(r.t<t0)t0=r.t;if(r.t>t1)t1=r.t;}
  $("#mnArq").innerHTML=`<b>${esc(MN.arqs.join(", "))}</b> · ${mnNum(MN.rows.length)} leituras · ${new Set(MN.rows.map(r=>r.eq)).size} equipamentos · ${mnDia(t0)} a ${mnDia(t1)}`;return [t0,t1];}
async function mnSalvarTodos(){const el=$("#mnSalvo"),imp=MN.impId;el.className="mnsalvo";MN.versao=null;MN.salvoInfo=null;
  try{el.textContent="Salvando no sistema para todos…";const [t0,t1]=mnArqTxt();
    const {z,b}=await mnGz(mnEmpacotar(MN.rows)),P=[];for(let i=0;i<b.length;i+=MN_PARTE)P.push(b.slice(i,i+MN_PARTE));
    if(P.length>100)throw new Error("arquivo grande demais para salvar");
    const versao=crypto.randomUUID?crypto.randomUUID():"10000000-1000-4000-8000-100000000000".replace(/[018]/g,c=>(c^crypto.getRandomValues(new Uint8Array(1))[0]&15>>c/4).toString(16));
    for(let i=0;i<P.length;i++){if(MN.impId!==imp)return;if(P.length>1)el.textContent=`Salvando no sistema para todos… ${Math.round(i/P.length*100)}%`;
      await rpc("molh_monit_parte_salvar",{p_token:token,p_ambiente:OC_AMBIENTE,p_versao:versao,p_parte:i,p_dados:P[i]});}
    if(MN.impId!==imp)return;
    const r=await rpc("molh_monit_publicar",{p_token:token,p_ambiente:OC_AMBIENTE,p_versao:versao,p_partes:P.length,p_meta:{arqs:MN.arqs,leituras:MN.rows.length,t0,t1,z}});
    if(MN.impId!==imp)return;MN.versao=versao;MN.salvoInfo={nome:(r&&r.importado_por_nome)||(perfil&&perfil.nome),em:(r&&r.importado_em)||new Date().toISOString()};mnSalvoTxt();}
  catch(err){if(MN.impId!==imp)return;el.className="mnsalvo erro";el.textContent=`Não deu para salvar no sistema (${msgErr?msgErr(err):err.message}). O monit está aberto só neste navegador; importe de novo para tentar outra vez.`;}}
/* ao abrir a aba: traz o último monit salvo, se for diferente do que está na tela */
async function mnRestaurar(){if(!token||MN.restaurando)return;MN.restaurando=true;const imp=MN.impId,el=$("#mnSalvo");
  try{const a=await rpc("molh_monit_atual",{p_token:token,p_ambiente:OC_AMBIENTE});if(!a||a.versao===MN.versao||MN.impId!==imp)return;
    if(MN.rows.length&&!MN.versao&&el.textContent.startsWith("Salvando"))return;
    el.className="mnsalvo";el.textContent=`Carregando o último monit importado (${a.importado_por_nome||"—"}, ${mnQuando(a.importado_em)})…`;
    let b="";for(let i=0;i<a.partes;i++){b+=await rpc("molh_monit_parte",{p_token:token,p_ambiente:OC_AMBIENTE,p_versao:a.versao,p_parte:i});if(MN.impId!==imp)return;}
    const rows=mnDesempacotar(await mnDesGz(b,a.meta&&a.meta.z));if(MN.impId!==imp)return;
    MN.rows=rows;MN.arqs=(a.meta&&a.meta.arqs)||["monit salvo"];MN.versao=a.versao;MN.salvoInfo={nome:a.importado_por_nome,em:a.importado_em};
    mnOpcoes();mnArqTxt();$("#mnFiltros").hidden=false;mnRender();mnSalvoTxt();}
  catch(err){if(MN.impId===imp){el.className="mnsalvo erro";el.textContent=`Não deu para carregar o último monit salvo (${msgErr?msgErr(err):err.message}).`;}}
  finally{MN.restaurando=false;}}
function mnSalvaLims(){''')

# ---------- importação: marca a importação e salva para todos ----------
R('''  $("#mnArq").textContent="Lendo "+fs.map(f=>f.name).join(", ")+"…";''',
  '''  MN.impId=(MN.impId||0)+1;$("#mnSalvo").textContent="";$("#mnArq").textContent="Lendo "+fs.map(f=>f.name).join(", ")+"…";''')
R('''    $("#mnFiltros").hidden=false;mnRender();}
  catch(err){$("#mnArq")''',
  '''    $("#mnFiltros").hidden=false;mnRender();mnSalvarTodos();}
  catch(err){$("#mnArq")''')

# ---------- ao abrir a aba Monit ----------
R('function aba(v){const ok=allowed();if(!ok.includes(v))v="painel";',
  'function aba(v){const ok=allowed();if(!ok.includes(v))v="painel";if(v==="monit"&&token)mnRestaurar();')
open(p,'w').write(s)
