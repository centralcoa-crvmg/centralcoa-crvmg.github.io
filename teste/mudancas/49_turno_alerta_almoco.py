"""Em avaliação (23/12/2026, pedido do usuário): "caso passe 05:30 desde o início do turno e ainda não tenha sido informada a saída pro almoço, que chegue um alerta".
- Do turno que está acontecendo agora (1º começa 07h, 2º começa 19h): às 5h30 do início (12h30 e 00h30), quem está lançado no turno e ainda não tem saída para o almoço gera um aviso no canto da tela, com som e notificação do navegador (se permitida): "3 operadores sem saída para o almoço", com os nomes e a área. "Ver" abre o Turno.
- O aviso funciona em qualquer aba da Central com a página aberta (confere a cada minuto). Cada operador avisa uma vez por turno neste navegador.
- Na lista do turno, a situação desses operadores fica em vermelho: "Sem saída para o almoço (5h30 do turno)"."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
R('function tnSit(r){const p=[];','''const TN_ALM=330,tnInicio=(dia,t)=>{const d=new Date(dia+"T00:00:00");d.setHours(t==="2"?19:7,0,0,0);return d;},tnSemAlm=r=>!r.alm_ini&&(t=>Date.now()-t>=TN_ALM*6e4&&Date.now()-t<12*36e5)(tnInicio(r.dia,r.turno).getTime());
function tnSit(r){const p=[];if(tnSemAlm(r))p.push({c:"atr",t:"Sem saída para o almoço (5h30 do turno)"});''')
R('setInterval(()=>{if(perfil&&TN.ok&&!TN.salvando)tnCarregar();},60000);','''setInterval(()=>{if(perfil&&TN.ok&&!TN.salvando)tnCarregar();},60000);
/* alerta: 5h30 do início do turno e ainda sem saída para o almoço */
async function tnChecaAlmoco(){if(!perfil||!token)return;const dia=tnDiaAgora(),t=tnTurnoAgora(),ini=tnInicio(dia,t).getTime();if(Date.now()-ini<TN_ALM*6e4)return;
  let L;if(TN.ok&&TN.dia===dia&&TN.turno===t)L=TN.linhas;else{try{const r=await rpc("molh_cont_turno_dados",{p_token:token,p_ambiente:OC_AMBIENTE,p_dia:dia,p_turno:t});L=r.linhas||[];}catch(e){return;}}
  const nv=L.filter(r=>!r.alm_ini&&!tnAvisados.has("sa"+r.id));if(!nv.length)return;nv.forEach(r=>tnAvisados.add("sa"+r.id));try{localStorage.setItem("tnAvisados_"+OC_AMBIENTE,JSON.stringify([...tnAvisados].slice(-300)));}catch(e){}
  const box=$("#mbAlertas")||(()=>{const d=document.createElement("div");d.id="mbAlertas";d.setAttribute("role","alert");d.setAttribute("aria-live","assertive");document.body.appendChild(d);return d;})();
  const tt=`${nv.length} ${nv.length===1?"operador sem saída":"operadores sem saída"} para o almoço`,c=`5h30 do ${TN_T[t]}. `+nv.slice(0,8).map(r=>`${r.nome.split(" ").slice(0,2).join(" ")} (${TN_A[r.area]}${r.frota?" "+r.frota:""})`).join(", ")+(nv.length>8?` e mais ${nv.length-8}`:"")+".";
  const el=document.createElement("div");el.className="mb-al";el.innerHTML=`<b>⏰ ${esc(tt)}</b><span>${esc(c)}</span><div><button class="btn small" type="button" data-mbal="turno">Ver</button><button class="btn small ghost" type="button" data-mbal="ok">Ok</button></div>`;box.appendChild(el);
  try{if("Notification"in window&&Notification.permission==="granted")new Notification(tt,{body:c,tag:"turno-alm-"+dia+t});}catch(e){}mbSom();if(MB.aba==="turno")tnLista();}
setInterval(tnChecaAlmoco,60000);setTimeout(tnChecaAlmoco,5000);''')
open(p,"w").write(s)
