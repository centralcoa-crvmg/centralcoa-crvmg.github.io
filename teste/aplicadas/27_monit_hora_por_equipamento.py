"""Aplicada no oficial em 14/12/2026 (pedido do usuário). Monit RPM — "Evolução por hora: acima do RPM e motor ocioso" também por equipamento.
- Pedido do usuário: o mesmo gráfico de linhas (minutos acima do limite em azul e de motor ocioso em verde, hora a hora,
  com operando, acima, ocioso e pior hora no cabeçalho) para cada equipamento.
- Agrupar ganha "Por equipamento"; aparece o filtro Frente (uma frente ou todas). Em cima vem o total da frente
  (ou de todas), depois um cartão por frota, da que mais passou do limite para a que menos passou.
- Cabeçalho da frota: número (clique abre as leituras, como no resto do Monit), tipo, frente, limite e operando.
- Em minutos, a escala das frotas vai até no máximo 60 (uma hora); todas as frotas usam a mesma escala para comparar.
- O agrupamento e a frente escolhidos ficam guardados no navegador."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

R('''<span>por frente ou por tipo de frota · só na tela, não entra no relatório</span>''',
  '''<span>por frente, tipo de frota ou equipamento · só na tela, não entra no relatório</span>''')
R('''<option value="frtipo">Por frente e tipo de frota</option></select></label>''',
  '''<option value="frtipo">Por frente e tipo de frota</option><option value="equip">Por equipamento</option></select></label>
          <label id="mnHrFrL" style="display:none">Frente<select id="mnHrFr"></select></label>''')
R('''  const ag=$("#mnHrAg").value;let grupos;
  if(ag==="tipo"||ag==="frtipo"){''',
  '''  const ag=$("#mnHrAg").value;let grupos;
  /* por equipamento: escolhe a frente (ou todas) e mostra um gráfico por frota */
  const fSel=$("#mnHrFr");$("#mnHrFrL").style.display=ag==="equip"?"":"none";let frEq=null;
  if(ag==="equip"){let v0=fSel.value;if(!v0)try{v0=localStorage.getItem("molh_monit_hrfr")||"";}catch(e){}
    fSel.innerHTML=frs.map(f=>`<option value="${esc(f)}">${esc(f)}</option>`).join("")+(frs.length>1?'<option value="*">Todas as frentes</option>':"");
    fSel.value=frs.includes(v0)||(v0==="*"&&frs.length>1)?v0:(frs[0]||"");frEq=fSel.value;
    grupos=[...C.EQ.entries()].filter(([,Q])=>Q.lig>0&&(frEq==="*"||Q.g===frEq))
      .sort((a,b)=>(frEq==="*"?String(a[1].g).localeCompare(String(b[1].g),"pt",{numeric:true}):0)||b[1].exc-a[1].exc||(b[1].oc||0)-(a[1].oc||0)||a[0].localeCompare(b[0],"pt",{numeric:true}))
      .map(([k,Q])=>[k,Q.B,Q]);}
  else if(ag==="tipo"||ag==="frtipo"){''')
R('''  const cab=(nome,Bs,cls)=>{const T=soma(Bs),n=new Set(HS.flatMap(h=>Bs[h]?[...Bs[h].eqs]:[])).size;
    return `<div class="mnhr-ct"><b>${esc(nome)}</b><span>${n} equip. · operando ${mnHM(T.lig)} h</span>''',
  '''  const cab=(nome,Bs,Q)=>{const T=soma(Bs),n=new Set(HS.flatMap(h=>Bs[h]?[...Bs[h].eqs]:[])).size;
    return `<div class="mnhr-ct">${Q?`<button type="button" class="lk" data-mneq="${esc(nome)}" title="Ver as leituras de ${esc(nome)}">${esc(nome)}</button>`:`<b>${esc(nome)}</b>`}<span>${Q?`${esc(mnTipoTxt(Q.tipo))} · ${esc(String(Q.g).replace(/^frente\\s*/i,"F"))} · limite ${Q.limR}`:`${n} equip.`} · operando ${mnHM(T.lig)} h</span>''')
R('''let mx=0;for(const [,F] of grupos){for(const h of HS)mx=Math.max(mx,val(F[h],"exc"),val(F[h],"oc"));}const yF=teto(mx||1);''',
  '''let mx=0;for(const [,F] of grupos){for(const h of HS)mx=Math.max(mx,val(F[h],"exc"),val(F[h],"oc"));}const yF=ag==="equip"&&!pct?Math.min(60,teto(mx||1)):teto(mx||1);''')
R('''let mxT=0;for(const h of HS)mxT=Math.max(mxT,val(C.G[h],"exc"),val(C.G[h],"oc"));''',
  '''const TG=ag==="equip"&&frEq!=="*"?(C.FR.get(frEq)||C.G):C.G;let mxT=0;for(const h of HS)mxT=Math.max(mxT,val(TG[h],"exc"),val(TG[h],"oc"));''')
R('''const totNome=ag==="frente"?"Todas as frentes":ag==="tipo"?"Todos os tipos":"Total";''',
  '''const totNome=ag==="equip"?(frEq==="*"?"Todas as frentes":frEq+" · total"):ag==="frente"?"Todas as frentes":ag==="tipo"?"Todos os tipos":"Total";''')
R('''`<div class="mnhr-card mnhr-tot">${cab(totNome,C.G)}${graf(C.G,teto(mxT||1),totNome)}</div>`''',
  '''`<div class="mnhr-card mnhr-tot">${cab(totNome,TG)}${graf(TG,teto(mxT||1),esc(totNome))}</div>`''')
R('''grupos.map(([nome,F])=>`<div class="mnhr-card">${cab(nome,F)}${graf(F,yF,esc(nome))}</div>`).join("");''',
  '''grupos.map(([nome,F,Q])=>`<div class="mnhr-card">${cab(nome,F,Q)}${graf(F,yF,esc(nome))}</div>`).join("");''')
R('''${pct?"% de cada hora sobre o motor ligado naquela hora":"soma dos minutos de todas as frotas da frente em cada hora"}''',
  '''${pct?"% de cada hora sobre o motor ligado naquela hora":ag==="equip"?"minutos de cada frota em cada hora (até 60)":"soma dos minutos de todas as frotas da frente em cada hora"}''')
R('''passe o mouse na hora para ver os detalhes.`;}''',
  '''passe o mouse na hora para ver os detalhes${ag==="equip"?" · frotas da que mais passou do limite para a que menos passou · clique no número da frota para ver as leituras":""}.`;}''')
R('''if(["frente","tipo","frtipo"].includes(a))$("#mnHrAg").value=a;''',
  '''if(["frente","tipo","frtipo","equip"].includes(a))$("#mnHrAg").value=a;''')
R('''["#mnHrDia","#mnHrMed","#mnHrAg"].forEach(id=>$(id).addEventListener("change",()=>{if(id==="#mnHrAg")try{localStorage.setItem("molh_monit_hrag",$("#mnHrAg").value);}catch(e){}mnHrRender();}));''',
  '''["#mnHrDia","#mnHrMed","#mnHrAg","#mnHrFr"].forEach(id=>$(id).addEventListener("change",()=>{if(id==="#mnHrAg")try{localStorage.setItem("molh_monit_hrag",$("#mnHrAg").value);}catch(e){}
  if(id==="#mnHrFr")try{localStorage.setItem("molh_monit_hrfr",$("#mnHrFr").value);}catch(e){}mnHrRender();}));''')
R('''.mnhr-ct>b{font-size:14px}''',
  '''.mnhr-ct>b{font-size:14px}.mnhr-ct button.lk{background:none;border:0;padding:0;font:inherit;font-size:14px;font-weight:700;color:var(--sky,#1f6feb);text-decoration:underline;cursor:pointer}''')
R('''const T=soma(C.G);$("#mnHrNota").textContent=`No dia ${$("#mnHrDia").selectedOptions[0]?.textContent||""}:''',
  '''const T=soma(TG);$("#mnHrNota").textContent=`No dia ${$("#mnHrDia").selectedOptions[0]?.textContent||""}${TG!==C.G?", "+frEq:""}:''')
open(p,'w').write(s)
