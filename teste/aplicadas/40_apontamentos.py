"""Em avaliação (23/12/2026, pedido do usuário). Manobras: apontamento de troca de turno e de refeição, além da manutenção.
- O botão "Parar" da frota disponível vira "Apontar": escolha Troca de turno, Refeição ou Manutenção, o horário e uma observação (o motivo é obrigatório só na manutenção).
- Frota em troca de turno ou refeição fica no seu grupo com bolinha amarela, a etiqueta do apontamento e há quanto tempo; o botão "Voltou" devolve a disponível. Não dá para lançar manobra nela até voltar.
- Contagem no topo, resumo dos grupos, imagem A4, planilha e texto do WhatsApp mostram os apontamentos.
- Histórico mostra também os apontamentos (início, fim e duração), com filtro Manobras/Apontamentos; a planilha do histórico leva os dois.
Banco: supabase/manobras_apontamentos.sql (situação turno/refeição e tabela manob_apontamentos)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
# situação
R('mbSt=f=>!f.em_uso?"fora":mbAberta(f)?"man":f.situacao==="manutencao"?"ofi":"dis";',
  'mbSt=f=>!f.em_uso?"fora":mbAberta(f)?"man":f.situacao==="manutencao"?"ofi":f.situacao==="turno"||f.situacao==="refeicao"?"pau":"dis";\nconst MB_P={turno:"Troca de turno",refeicao:"Refeição",manutencao:"Manutenção"};')
R('return{man:n("man"),dis:n("dis"),ofi:n("ofi")};};','return{man:n("man"),dis:n("dis"),ofi:n("ofi"),pau:n("pau"),tur:L.filter(f=>mbSt(f)==="pau"&&f.situacao==="turno").length,ref:L.filter(f=>mbSt(f)==="pau"&&f.situacao==="refeicao").length};};')
R('if(n.dis)r.push(mbPl(n.dis,"disponível","disponíveis"));','if(n.tur)r.push(n.tur+" em troca de turno");if(n.ref)r.push(n.ref+" em refeição");if(n.dis)r.push(mbPl(n.dis,"disponível","disponíveis"));')
R('mbOrd={man:0,dis:1,ofi:2};','mbOrd={man:0,pau:1,dis:2,ofi:3};')
R('  if(st==="ofi")return{tag:"Manutenção",','  if(st==="pau")return{tag:MB_P[f.situacao],ob:f.motivo||"",inf:"Desde "+mbQd(f.desde)+", há "+mbHa(f.desde),obs:""};\n  if(st==="ofi")return{tag:"Manutenção",')
# tela
R('[n.ofi,"em manutenção","var(--late)"]].map(([v,t,c])=>`<span>','[n.tur,"em troca de turno","var(--warn,#e0a100)"],[n.ref,"em refeição","var(--warn,#e0a100)"],[n.ofi,"em manutenção","var(--late)"]].filter(([v],i)=>v||i<2||i===4).map(([v,t,c])=>`<span>')
R(':st==="ofi"?`<strong>Manutenção:</strong> ${esc(x.ob)} · há ${mbHa(f.desde)}`:esc(f.posto||f.local||"Disponível");',
  ':st==="ofi"?`<strong>Manutenção:</strong> ${esc(x.ob)} · há ${mbHa(f.desde)}`:st==="pau"?`<strong>${x.tag}</strong>${x.ob?" · "+esc(x.ob):""} · há ${mbHa(f.desde)}`:esc(f.posto||f.local||"Disponível");')
R(':st==="dis"?bt("lancar",f.id,"Lançar")+bt("parar",f.id,"Parar",1):bt("liberar",f.id,"Liberar")}',':st==="dis"?bt("lancar",f.id,"Lançar")+bt("parar",f.id,"Apontar",1):st==="pau"?bt("liberar",f.id,"Voltou"):bt("liberar",f.id,"Liberar")}')
R('#v-manobras .mb-man .mb-pt{background:var(--water)}','#v-manobras .mb-man .mb-pt{background:var(--water)}#v-manobras .mb-pau .mb-pt{background:#e0a100}#v-manobras .mb-pau .t{color:var(--fg)}')
R('ofi:["Manutenção","var(--late)"],fora:','ofi:["Manutenção","var(--late)"],pau:["Turno / refeição","#e0a100"],fora:')
# formulário de apontamento
R('''  if(F.k==="parar"){b.innerHTML=`<div class="mb-bx"><div class="mb-sh"><h3>Parar para manutenção: ${esc(mbFr(f))}</h3></div><div class="mb-cp">${mbCampo("motivo","Motivo",v.motivo,'placeholder="Ex.: preventiva"')}${mbCampo("quando","Parada desde",v.quando,'type="datetime-local"')}</div>${mbAcoes("Salvar")}</div>`;return;}''',
  '''  if(F.k==="parar"){const sm=v.situacao==="manutencao";b.innerHTML=`<div class="mb-bx"><div class="mb-sh"><h3>Apontar: ${esc(mbFr(f))}</h3></div><div><div class="mb-lb">Apontamento</div>${mbChips("situacao",[["turno","Troca de turno"],["refeicao","Refeição"],["manutencao","Manutenção"]],v.situacao)}</div><div class="mb-cp">${mbCampo("motivo",sm?"Motivo":"Observação (opcional)",v.motivo,sm?'placeholder="Ex.: preventiva"':v.situacao==="turno"?'placeholder="Ex.: entrou o motorista Fulano"':'placeholder="Ex.: refeição no restaurante da usina"')}${mbCampo("quando",sm?"Parada desde":"Início",v.quando,'type="datetime-local"')}</div>${mbAcoes("Salvar")}</div>`;return;}''')
R('if(d.mbch==="atividade")F.v.atividade=d.val;','if(d.mbch==="atividade")F.v.atividade=d.val;if(d.mbch==="situacao"){F.v.situacao=d.val;F.v.motivo="";}')
R('''    if(F.k==="parar"&&!(v.motivo||"").trim()){setMsg("#mbMsg","Informe o motivo.",true);return;}''','''    if(F.k==="parar"&&v.situacao==="manutencao"&&!(v.motivo||"").trim()){setMsg("#mbMsg","Informe o motivo da manutenção.",true);return;}''')
R('''parar:`${nm} em manutenção.`}[F.k]''','''parar:`${nm}: ${(MB_P[v.situacao]||"Manutenção").toLowerCase()} apontada.`}[F.k]''')
R('''  if(d.mb==="parar"){MB.form={k:"parar",id,frota:id,v:{quando:toLocalInput(new Date())}};mbForm();mbVai();}''','''  if(d.mb==="parar"){MB.form={k:"parar",id,frota:id,v:{situacao:"refeicao",quando:toLocalInput(new Date())}};mbForm();mbVai();}''')
R('''  if(d.mb==="liberar"){const f=byId(MB.frotas,id);if(confirm(`Liberar a ${mbFr(f)}? Ela volta a ficar disponível.`))mbGravar("liberar",{id},`${mbFr(f)} disponível.`);}''',
  '''  if(d.mb==="liberar"){const f=byId(MB.frotas,id),pa=mbSt(f)==="pau";if(confirm(pa?`A ${mbFr(f)} voltou da ${MB_P[f.situacao].toLowerCase()}? Ela volta a ficar disponível.`:`Liberar a ${mbFr(f)}? Ela volta a ficar disponível.`))mbGravar("liberar",{id},`${mbFr(f)} disponível.`);}''')
# exportar
R('''      else if(st==="ofi")l+=` Manutenção: ${f.motivo||"motivo não informado"} · há ${mbHa(f.desde)}`;''','''      else if(st==="ofi")l+=` Manutenção: ${f.motivo||"motivo não informado"} · há ${mbHa(f.desde)}`;
      else if(st==="pau")l+=` ${MB_P[f.situacao]}${f.motivo?" · "+f.motivo:""} · há ${mbHa(f.desde)}`;''')
R('B={man:"🔵",dis:"🟢",ofi:"🔴"};','B={man:"🔵",dis:"🟢",ofi:"🔴",pau:"🟡"};')
R('st==="man"?mbObra(m):st==="ofi"?f.motivo:"",','st==="man"?mbObra(m):st==="ofi"||st==="pau"?f.motivo:"",')
R('const COR={man:"#1f6fd1",dis:"#1f8a4c",ofi:"#c23a3a"},NX=88,LH=19,HH=32,M=36,G=18,H0=104,RP=40;','const COR={man:"#1f6fd1",dis:"#1f8a4c",ofi:"#c23a3a",pau:"#d99a00"},NX=88,LH=19,HH=32,M=36,G=18,H0=104,RP=40;')
R('''    if(st==="ofi")return "Manutenção: "+(f.motivo||"motivo não informado")+" · há "+mbHa(f.desde);return f.posto||f.local||"Disponível";};''',
  '''    if(st==="ofi")return "Manutenção: "+(f.motivo||"motivo não informado")+" · há "+mbHa(f.desde);if(st==="pau")return MB_P[f.situacao]+(f.motivo?" · "+f.motivo:"")+" · há "+mbHa(f.desde);return f.posto||f.local||"Disponível";};''')
R('''[n.ofi,"em manutenção","ofi"]].forEach(([v,t,kk])=>{c.fillStyle=COR[kk];''','''[n.tur,"em troca de turno","pau"],[n.ref,"em refeição","pau"],[n.ofi,"em manutenção","ofi"]].filter(([v],i)=>v||i<2||i===4).forEach(([v,t,kk])=>{c.fillStyle=COR[kk];''')
R('''"Azul: em manobra · Verde: disponível · Vermelho: manutenção"''','''"Azul: em manobra · Amarelo: troca de turno ou refeição · Verde: disponível · Vermelho: manutenção"''')
# histórico com apontamentos
R('''<label>Frota<input id="mbFF" value="${esc(MB.fF)}" placeholder="Número"></label>''','''<label>Frota<input id="mbFF" value="${esc(MB.fF)}" placeholder="Número"></label><label>Mostrar<select id="mbFK">${[["","Manobras e apontamentos"],["man","Só manobras"],["apt","Só apontamentos"]].map(([v,t])=>`<option value="${v}"${v===(MB.fK||"")?" selected":""}>${t}</option>`).join("")}</select></label>''')
R('''const mbHist=()=>MB.manobras.filter(m=>{const f=byId(MB.frotas,m.frota_id);return f&&(!MB.fT||f.tipo===MB.fT)&&(!MB.fF||f.numero.toUpperCase().includes(MB.fF.trim().toUpperCase()))&&new Date(m.saida)>=Date.now()-MB.dias*864e5;});''',
  '''const mbFiltra=(fid,t0)=>{const f=byId(MB.frotas,fid);return f&&(!MB.fT||f.tipo===MB.fT)&&(!MB.fF||f.numero.toUpperCase().includes(MB.fF.trim().toUpperCase()))&&new Date(t0)>=Date.now()-MB.dias*864e5;};
const mbHist=()=>MB.fK==="apt"?[]:MB.manobras.filter(m=>mbFiltra(m.frota_id,m.saida));
const mbHistA=()=>MB.fK==="man"?[]:(MB.apontamentos||[]).filter(a=>mbFiltra(a.frota_id,a.inicio));''')
R('''  if(tb&&MB.aba==="historico"){tb.innerHTML=mbHist().map(m=>{const f=byId(MB.frotas,m.frota_id);return `<tr>''','''  if(tb&&MB.aba==="historico"){tb.innerHTML=[...mbHist().map(m=>({t:m.saida,m})),...mbHistA().map(a=>({t:a.inicio,a}))].sort((x,y)=>new Date(y.t)-new Date(x.t)).map(({m,a})=>{if(a){const f=byId(MB.frotas,a.frota_id);return `<tr class="mb-ha"><td><b>${esc(f.numero)}</b> ${MB_T[f.tipo]}</td><td class="wr"><span class="mb-tp${a.situacao==="manutencao"?"":" mb-tpp"}">${MB_P[a.situacao]}</span>${a.motivo?" "+esc(a.motivo):""}${a.lancado_por?`<br><span class="note">Apontado por ${esc(a.lancado_por)}</span>`:""}</td><td>—</td><td>—</td><td>—</td><td>${fmtDH(new Date(a.inicio))}</td><td>${a.fim?fmtDH(new Date(a.fim)):"Em andamento"}</td><td>${fmtDur((new Date(a.fim||Date.now())-new Date(a.inicio))/6e4)}</td><td></td></tr>`;}const f=byId(MB.frotas,m.frota_id);return `<tr>''')
R(''''<tr><td colspan="9">Nenhuma manobra no período.</td></tr>';}}''',''''<tr><td colspan="9">Nada no período.</td></tr>';}}''')
R('#v-manobras .mb-tp.mb-tpm{','#v-manobras .mb-tp.mb-tpp{color:#8a5a00;background:#fff1c7;border-color:#e0a100}#v-manobras .mb-tp.mb-tpm{')
# planilha do histórico com apontamentos
R('''m.pedido_por,m.obs,m.lancado_por,m.encerrado_por];})];baixarArquivo(''','''m.pedido_por,m.obs,m.lancado_por,m.encerrado_por];}),...mbHistA().map(a=>{const f=byId(MB.frotas,a.frota_id),dt=t=>t?new Date(t).toLocaleString("pt-BR").replace(",",""):"";return[f.numero,MB_T[f.tipo],MB_P[a.situacao],"","","","",dt(a.inicio),dt(a.fim),a.fim?Math.round((new Date(a.fim)-new Date(a.inicio))/6e4):"","",a.motivo,a.lancado_por,a.encerrado_por];})];baixarArquivo(''')
R('MB.frotas=r.frotas;MB.manobras=r.manobras;','MB.frotas=r.frotas;MB.manobras=r.manobras;MB.apontamentos=r.apontamentos||[];')
R('if(e.target.id==="mbFT"){MB.fT=e.target.value;mbLista();}','if(e.target.id==="mbFT"){MB.fT=e.target.value;mbLista();}if(e.target.id==="mbFK"){MB.fK=e.target.value;mbLista();}')
open(p,"w").write(s)
