"""Mudança (04/12/2026): Fadiga — operador pela matrícula, com a função, a partir da lista de ativos.
- Lista de ativos no banco (molh_colaboradores, por ambiente; só quem tem acesso à Fadiga lê). Admin troca a lista no botão
  "Atualizar lista de ativos" (relatório de funcionários ativos .xlsx: Código, Nome, Situ, Função, Depto/Seção).
  A lista NÃO vai para o GitHub (repositório público).
- Formulário: campo Matrícula. Digitou a matrícula, vem o nome e a função; escolheu o nome (lista com matrícula e função),
  vem a matrícula. Nome repetido na lista pede a matrícula. O "Usar" do monit também procura o nome na lista.
- A ocorrência guarda operador_matricula e operador_funcao (molh_oc_salvar). Aparecem na lista, no detalhe, no resumo
  para o RH e na ficha em PDF (tabela do operador e assinatura). A busca acha pela matrícula.
- Banco: supabase/colaboradores.sql."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

R('.ocform{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.ocform .full{grid-column:1/-1}',
  '.ocform{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.ocform .full{grid-column:1/-1}\n'
  '.occol{font-size:13px}.occol.warn{color:var(--late)}.ocmat{display:block;font-size:12px;color:var(--muted)}#ocColStatus:empty{display:none}')
R('''<span class="msg" id="ocMsg"></span></div>''',
  '''<label class="btn ghost" for="ocColArq" id="ocColBtn" hidden>Atualizar lista de ativos</label><input type="file" id="ocColArq" accept=".xlsx,.xls" hidden><span class="msg" id="ocMsg"></span></div>
    <p class="hint" id="ocColStatus" style="margin:-4px 0 10px"></p>''')
R('placeholder="Nº, frota ou operador"','placeholder="Nº, frota, operador ou matrícula"')
R('''      <label class="full">Operador<input id="ocOperador" maxlength="120" list="ocOps" placeholder="Nome do operador ou motorista" autocomplete="off"><datalist id="ocOps"></datalist></label>''',
  '''      <label>Matrícula<input id="ocMat" maxlength="9" inputmode="numeric" list="ocMats" placeholder="Digite a matrícula" autocomplete="off"><datalist id="ocMats"></datalist></label>
      <label>Operador<input id="ocOperador" maxlength="120" list="ocOps" placeholder="Nome do operador ou motorista" autocomplete="off"><datalist id="ocOps"></datalist></label>
      <p class="hint full occol" id="ocColInfo"></p>''')

# ---------- erros ----------
R('const msgErr=e=>','ERROS.COL_LISTA_INVALIDA="A lista de ativos veio vazia ou com formato errado.";\nconst msgErr=e=>')

# ---------- carregar a lista junto com as ocorrências ----------
R('ocFiltrosOpcoes();ocRender();if(OC.atual&&!$("#ocOv").hidden)ocAbrir(OC.atual);}',
  'ocFiltrosOpcoes();ocRender();if(OC.atual&&!$("#ocOv").hidden)ocAbrir(OC.atual);ocColCarregar();}')

# ---------- formulário ----------
R('''  ocOpHint();setMsg("#ocFormMsg","");$("#ocFormOv").hidden=false;setTimeout(()=>$("#ocFrota").focus(),30);}''',
  '''  $("#ocMat").value=o?(o.operador_matricula||""):"";OC.colSel=null;OC.colEdit=o||null;ocColListas();ocColPorMat(true);
  ocOpHint();setMsg("#ocFormMsg","");$("#ocFormOv").hidden=false;setTimeout(()=>$("#ocFrota").focus(),30);}
/* ---------- lista de ativos: matrícula → nome e função ---------- */
OC.col={ok:false,porMat:new Map(),porNome:new Map(),info:null};
const ocNorm=v=>String(v??"").normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").toUpperCase().replace(/\\s+/g," ").trim();
async function ocColCarregar(forcar){if(!ocPode()||(OC.col.ok&&!forcar)||OC.col.busca)return;OC.col.busca=true;
  try{const r=await rpc("molh_oc_col_lista",{p_token:token,p_ambiente:OC_AMBIENTE}),L=(r&&r.lista)||[],porMat=new Map(),porNome=new Map();
    for(const x of L){const c={mat:String(x[0]),nome:mnCap(x[1]),funcao:x[2]||"",setor:x[3]||"",sit:x[4]||""};porMat.set(c.mat,c);const k=ocNorm(x[1]);(porNome.get(k)||porNome.set(k,[]).get(k)).push(c);}
    OC.col={ok:true,porMat,porNome,info:(r&&r.info)||null};}
  catch(e){OC.col.erro=msgErr(e);}
  finally{OC.col.busca=false;}
  ocColStatus();ocColListas();if(!$("#ocFormOv").hidden)ocColPorMat(true);}
function ocColStatus(){const el=$("#ocColStatus");if(!el)return;const I=OC.col.info,adm=canAdmin();$("#ocColBtn").hidden=!adm;if(OC.colNova)return;
  el.innerHTML=OC.col.erro?`<span class="err">Lista de ativos: ${esc(OC.col.erro)}</span>`:!OC.col.ok?""
    :I&&OC.col.porMat.size?`Lista de ativos: <b>${OC.col.porMat.size.toLocaleString("pt-BR")}</b> colaboradores${I.data_ref?" (relatório de "+ocD(I.data_ref)+")":""} · atualizada por ${esc(I.importado_por||"—")} em ${ocDH(I.importado_em)}`
    :adm?`Lista de ativos ainda não carregada: clique em <b>Atualizar lista de ativos</b> e escolha o relatório de funcionários ativos (.xlsx).`:"Lista de ativos ainda não carregada (peça a um administrador).";}
function ocColListas(){if(!OC.col.ok)return;let hm="",hn="";const vistos=new Set();
  for(const c of OC.col.porMat.values()){hm+=`<option value="${esc(c.mat)}">${esc(c.nome+" · "+c.funcao)}</option>`;vistos.add(ocNorm(c.nome));hn+=`<option value="${esc(c.nome)}">${esc(c.mat+" · "+c.funcao)}</option>`;}
  for(const n of new Set(OC.lista.map(x=>x.operador).filter(Boolean)))if(!vistos.has(ocNorm(n)))hn+=`<option value="${esc(n)}">`;
  $("#ocMats").innerHTML=hm;$("#ocOps").innerHTML=hn;}
function ocColMostra(c,t){const el=$("#ocColInfo");if(!el)return;el.className="hint full occol"+(t&&t.warn?" warn":"");
  el.innerHTML=c?`Matrícula <b>${esc(c.mat)}</b> · ${esc(c.nome)} · Função: <b>${esc(c.funcao||"—")}</b>${c.setor?" · "+esc(c.setor):""}${c.sit&&c.sit!=="AT"?` · <span class="ocatr">situação no RH: ${esc(c.sit)}</span>`:""}`:(t?t.h:"");}
function ocColPorMat(soMostra){const m=$("#ocMat").value.replace(/\\D/g,"");if($("#ocMat").value!==m)$("#ocMat").value=m;const E=OC.colEdit;
  if(!m){OC.colSel=null;ocColMostra(null,OC.col.ok&&OC.col.porMat.size?{h:"Digite a matrícula para puxar o nome e a função, ou escolha o nome na lista."}:null);return;}
  const c=OC.col.porMat.get(m);
  if(c){OC.colSel=c;if(!soMostra)$("#ocOperador").value=c.nome;ocColMostra(c);}
  else if(E&&E.operador_matricula===m){OC.colSel={mat:m,nome:E.operador,funcao:E.operador_funcao||"",setor:"",sit:""};ocColMostra(OC.colSel);}
  else{OC.colSel=null;ocColMostra(null,{h:OC.col.ok?`A matrícula ${esc(m)} não está na lista de ativos.`:"A lista de ativos ainda não carregou.",warn:true});}
  if(!soMostra)ocOpHint();}
function ocColPorNome(){const n=ocNorm($("#ocOperador").value);if(OC.colSel&&ocNorm(OC.colSel.nome)===n)return;
  if(!n){OC.colSel=null;$("#ocMat").value="";ocColMostra(null);return;}
  const arr=OC.col.porNome.get(n)||[];
  if(arr.length===1){OC.colSel=arr[0];$("#ocMat").value=arr[0].mat;ocColMostra(arr[0]);return;}
  OC.colSel=null;$("#ocMat").value="";
  ocColMostra(null,arr.length>1?{h:`${arr.length} colaboradores com esse nome (${arr.map(c=>"matrícula "+esc(c.mat)+" · "+esc(c.funcao)).join("; ")}): digite a matrícula.`,warn:true}
    :OC.col.ok&&OC.col.porMat.size&&n.length>3?{h:"Nome fora da lista de ativos: a ocorrência fica sem matrícula e sem função."}:null);}
$("#ocMat").addEventListener("input",()=>ocColPorMat(false));
$("#ocOperador").addEventListener("input",ocColPorNome);
/* admin: troca a lista de ativos pelo relatório de funcionários ativos (.xlsx) */
$("#ocColArq").addEventListener("change",async e=>{const f=e.target.files[0];e.target.value="";if(!f)return;const el=$("#ocColStatus");
  try{el.textContent="Lendo "+f.name+"…";await loadScript(XLSX_URL);const wb=window.XLSX.read(await f.arrayBuffer(),{type:"array",cellDates:true});
    const R=window.XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]],{header:1,defval:"",raw:true});
    const hi=R.findIndex(r=>r.some(c=>ocNorm(c)==="CODIGO")&&r.some(c=>ocNorm(c)==="NOME"));if(hi<0)throw new Error("não achei o cabeçalho com Código e Nome no arquivo");
    const H=R[hi].map(ocNorm),iC=H.indexOf("CODIGO"),iN=H.indexOf("NOME"),iF=H.findIndex(h=>h.startsWith("FUNC")),iS=H.findIndex(h=>h.startsWith("SITU")),iD=H.findIndex(h=>h.startsWith("DEPTO"));
    const sp=v=>String(v??"").replace(/\\s+/g," ").trim(),L=[];
    for(const r of R.slice(hi+1)){const m=sp(r[iC]);if(!/^\\d{1,9}$/.test(m)||!sp(r[iN]))continue;
      L.push([+m,sp(r[iN]).toUpperCase(),iF>=0?sp(r[iF]):"",iD>=0?(sp(r[iD+1])||sp(r[iD])):"",iS>=0?sp(r[iS]):""]);}
    if(L.length<50)throw new Error(L.length?"só "+L.length+" colaboradores no arquivo":"nenhum colaborador no arquivo");
    let dref="";for(const r of R.slice(0,hi)){const i=r.findIndex(c=>/data considerada/i.test(String(c)));if(i<0)continue;const v=r.slice(i+1).find(x=>x!=="");
      if(v instanceof Date)dref=v.getFullYear()+"-"+pad(v.getMonth()+1)+"-"+pad(v.getDate());else{const m=String(v||"").match(/(\\d{1,2})\\/(\\d{1,2})\\/(\\d{4})/);if(m)dref=m[3]+"-"+pad(+m[2])+"-"+pad(+m[1]);}}
    OC.colNova={L,arquivo:f.name,dref};
    el.innerHTML=`Arquivo <b>${esc(f.name)}</b>: <b>${L.length.toLocaleString("pt-BR")}</b> colaboradores${dref?" (relatório de "+ocD(dref)+")":""}. Isso troca a lista de ativos atual${OC.col.porMat.size?" ("+OC.col.porMat.size.toLocaleString("pt-BR")+")":""}. <button class="btn small" type="button" id="ocColConf">Trocar a lista</button> <button class="btn small ghost" type="button" id="ocColCanc">Cancelar</button>`;}
  catch(err){OC.colNova=null;el.innerHTML=`<span class="err">Não deu para ler a lista: ${esc(err.message==="REDE"?"sem internet para carregar o leitor de .xlsx":err.message)}</span>`;}});
$("#ocColStatus").addEventListener("click",async e=>{if(e.target.id==="ocColCanc"){OC.colNova=null;ocColStatus();return;}if(e.target.id!=="ocColConf"||!OC.colNova)return;
  e.target.disabled=true;const N=OC.colNova;
  try{const r=await rpc("molh_oc_col_importar",{p_token:token,p_ambiente:OC_AMBIENTE,p_lista:N.L,p_info:{arquivo:N.arquivo,data_ref:N.dref}});OC.colNova=null;
    await ocColCarregar(true);setMsg("#ocMsg","Lista de ativos atualizada: "+Number(r&&r.total||0).toLocaleString("pt-BR")+" colaboradores.");}
  catch(err){OC.colNova=null;$("#ocColStatus").innerHTML=`<span class="err">Não deu para trocar a lista: ${esc(msgErr(err))}</span>`;}});''')

# ---------- "Usar" do monit procura o nome na lista ----------
R('''if(b.dataset.op)$("#ocOperador").value=b.dataset.op;if(b.dataset.fr)$("#ocFrente").value=b.dataset.fr;ocOpHint();});''',
  '''if(b.dataset.op){$("#ocOperador").value=b.dataset.op;ocColPorNome();}if(b.dataset.fr)$("#ocFrente").value=b.dataset.fr;ocOpHint();});''')

# ---------- salvar: matrícula e função ----------
R('''operador:$("#ocOperador").value.trim(),
    tipo:''','''operador:$("#ocOperador").value.trim(),operador_matricula:$("#ocMat").value.trim(),operador_funcao:"",
    tipo:''')
R('''  if(outro&&!dados.tipo)return setMsg("#ocFormMsg",ERROS.OC_SEM_TIPO_OUTRO,true);''',
  '''  dados.operador_funcao=OC.colSel&&OC.colSel.mat===dados.operador_matricula?OC.colSel.funcao||"":"";if(!dados.operador_matricula)dados.operador_funcao="";
  if(outro&&!dados.tipo)return setMsg("#ocFormMsg",ERROS.OC_SEM_TIPO_OUTRO,true);''')

# ---------- lista, busca, detalhe, resumo e PDF ----------
R('&&(!b||[o.numero,o.frota,o.operador].some(v=>','&&(!b||[o.numero,o.frota,o.operador,o.operador_matricula].some(v=>')
R('''<td class="wr">${esc(o.operador||"—")}${n?''',
  '''<td class="wr">${esc(o.operador||"—")}${o.operador_matricula?`<span class="ocmat">Mat. ${esc(o.operador_matricula)}${o.operador_funcao?" · "+esc(o.operador_funcao):""}</span>`:""}${n?''')
R('''["Operador",o.operador||"—"],''',
  '''["Operador",o.operador||"—"],...(o.operador_matricula?[["Matrícula",o.operador_matricula]]:[]),...(o.operador_funcao?[["Função",o.operador_funcao]]:[]),''')
R('''"Operador: "+(o.operador||"não identificado"),''',
  '''"Operador: "+(o.operador||"não identificado")+(o.operador_matricula?" · matrícula "+o.operador_matricula:"")+(o.operador_funcao?" · "+o.operador_funcao:""),''')
R('''T([["Operador",34],["Situação",22],["Observações",56]],[[o.operador||"Não identificado",''',
  '''T([["Operador",30],["Matrícula",14],["Função",24],["Situação",20],["Observações",40]],[[o.operador||"Não identificado",o.operador_matricula||"—",o.operador_funcao||"—",''')
R('''doc.text(o.operador||"",M+LW/2+3,y+15);''',
  '''doc.text((o.operador||"")+(o.operador_matricula?" · Mat. "+o.operador_matricula:""),M+LW/2+3,y+15);''')
open(p,'w').write(s)
