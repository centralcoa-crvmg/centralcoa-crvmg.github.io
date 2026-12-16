"""Em avaliação (16/12/2026, pedido do usuário). **Modo TV**: uma tela só para a TV da sala, com todos os relatórios juntos o tempo todo.
- 16/12/2026, pedido do usuário: "não quero que fique passando". Saiu a troca de quadros; tudo fica fixo e só os números mudam.
- Menu Frota › "Modo TV" abre outra janela (endereço com ?tv=1), já em modo TV. Precisa estar logado (qualquer perfil).
- Da esquerda para a direita: entrada de cana (cartões em cima, por hora e por frente), motor ocioso, RPM acima do limite
  (7 piores colhedoras e 7 piores transbordos em cada) e máquinas (disponíveis por frente e paradas mais recentes).
- Busca dados novos a cada minuto. F põe em tela cheia; os botões aparecem ao mexer o mouse.
- Rankings: mesmas contas do Monit RPM (mnCalc), sempre com o último monit OFICIAL importado, só o último dia dele, limite dos
  Parâmetros do turno e sem as frotas na BASE/MAQNELSON. Só frota, sem nome de operador.
- Frente 6 do monit aparece como Frente 20, como nas planilhas de entrada de cana e de disponibilidade.
- Mostra a hora de cada dado; fica amarelo quando está velho (monit 2 h, planilha de cana 1 h 30, disponibilidade 20 min).
- Banco: `supabase/tv.sql` (molh_tv_cana, só leitura) e função `cana-coleta` (lê a planilha ENTRADA DE CANA a cada 5 min)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

CSS='''<style>
#tv{position:fixed;inset:0;z-index:9999;background:#06121f;color:#eaf3fc;font-family:var(--body);font-size:min(1vw,1.778vh);display:flex;flex-direction:column;overflow:hidden;line-height:1.25;--tl:#1c3a58;--tm:#9db8d3;--ts:#0c2036;--ok:#4cc283;--am:#f0b440;--vm:#ff7b7b;--az:#5aa2f2;--vp:#3fb8ad}
#tv *{box-sizing:border-box}#tv b{font-weight:600}#tv:not(.mx){cursor:none}
#tv .th{display:flex;align-items:baseline;gap:1.2em;padding:.5em 1.2em .45em;background:#0b2a4a}#tv .th h1{font:700 2em/1 var(--display);margin:0}#tv .th .hr{margin-left:auto;display:flex;align-items:baseline;gap:.5em;font:600 2.3em/1 var(--display);font-variant-numeric:tabular-nums}#tv .th .hr small{order:-1;font:400 .5em/1.3 var(--body);color:#c3d8ee}
#tv .tc{flex:1;min-height:0;padding:.8em 1em;display:flex;flex-direction:column;gap:.8em}
#tv .tf{display:flex;gap:1.5em;align-items:center;padding:.4em 1.2em;border-top:1px solid var(--tl);font-size:1em;color:var(--tm);white-space:nowrap;overflow:hidden}#tv .tf .vel{color:var(--am);font-weight:600}
#tv .kp{display:grid;grid-template-columns:repeat(6,1fr);gap:.8em}#tv .kp div{background:var(--ts);border-radius:.6em;padding:.45em .9em;display:grid;grid-template-columns:auto 1fr;align-items:baseline;column-gap:.7em}#tv .kp span{grid-column:1/-1;font-size:1.1em;color:var(--tm)}#tv .kp b{font:700 2.8em/1.05 var(--display);font-variant-numeric:tabular-nums;white-space:nowrap}#tv .kp b small{font-size:.5em;font-weight:600}#tv .kp em{font-style:normal;font-size:1.05em;color:var(--tm);white-space:nowrap}
#tv .gr{flex:1;min-height:0;display:grid;grid-template-columns:1.22fr 1fr 1fr 1.14fr;gap:.8em}#tv .co{display:flex;flex-direction:column;gap:.8em;min-height:0;min-width:0}
#tv .cx{flex:1 1 0;background:var(--ts);border-radius:.6em;padding:.6em .9em;display:flex;flex-direction:column;min-height:0;min-width:0}#tv .cx>h2{font:600 1.6em/1.1 var(--display);margin:0 0 .3em;display:flex;align-items:baseline;gap:.5em;white-space:nowrap}#tv .cx>h2 small{font:400 .66em var(--body);color:var(--tm);margin-left:auto}
#tv .gh{flex:1;min-height:0;display:grid;grid-template-columns:repeat(24,minmax(0,1fr));gap:.18em;position:relative;margin-bottom:1.4em}#tv .gh .c{position:relative;display:flex;flex-direction:column;justify-content:flex-end;min-height:0}#tv .gh .c i{display:block;border-radius:.2em .2em 0 0;background:var(--az)}#tv .gh .c.ok i{background:var(--ok)}#tv .gh .c b{font-size:1.05em;text-align:center;white-space:nowrap;font-variant-numeric:tabular-nums}#tv .gh .c i b{display:block;writing-mode:vertical-rl;transform:rotate(180deg);color:#06121f;font-size:.92em;margin:.3em auto 0;line-height:1;font-style:normal;text-align:right;height:calc(100% - .25em)}#tv .gh .c span{position:absolute;top:100%;left:0;right:0;text-align:center;font-size:1em;color:var(--tm);padding-top:.1em}#tv .gh .mt{position:absolute;left:0;right:0;border-top:.12em dashed var(--am)}#tv .gh .mt b{position:absolute;right:0;bottom:.1em;color:var(--am);font-size:1em}
#tv table{width:100%;min-width:0;font-size:1em;border-collapse:collapse;font-variant-numeric:tabular-nums}#tv .tfz{flex:1;min-height:0;display:flex}#tv .tfz table{height:100%}#tv th{font-weight:500;font-size:1em;text-transform:none;letter-spacing:0;background:none;color:var(--tm);text-align:right;padding:.1em .3em;white-space:nowrap}#tv td{text-align:right;border-top:1px solid var(--tl);padding:.1em .3em;font-size:1.35em;white-space:nowrap}#tv th:first-child,#tv td:first-child{text-align:left}#tv td .ba{display:inline-block;width:3.4em;height:.6em;background:#17324d;border-radius:.3em;overflow:hidden;vertical-align:middle;margin-right:.4em}#tv td .ba i{display:block;height:100%}
#tv .rk{flex:1;min-height:0;display:grid;grid-template-rows:repeat(7,minmax(0,1fr))}#tv .rk .r{display:grid;grid-template-columns:1.2em 7.9em minmax(0,1fr) 5.9em;align-items:center;gap:.6em;border-top:1px solid var(--tl)}#tv .rk .r:first-child{border-top:0}#tv .rk .p{font:600 1.4em/1 var(--display);color:var(--tm);text-align:right}#tv .rk .n{white-space:nowrap}#tv .rk .n b{font:700 1.85em/1 var(--display)}#tv .rk .n small{font-size:1em;color:var(--tm);margin-left:.3em}#tv .rk .bb u{display:block;height:.75em;background:#17324d;border-radius:.3em;overflow:hidden}#tv .rk .bb u i{display:block;height:100%}#tv .rk .bb small{display:block;font-size:.95em;line-height:1.15;color:var(--tm);white-space:nowrap;font-variant-numeric:tabular-nums;margin-top:.15em}#tv .rk .v{font:700 1.95em/1 var(--display);text-align:right;font-variant-numeric:tabular-nums}
#tv .al{color:var(--vm)}#tv .vd{color:var(--ok)}#tv .amr{color:var(--am)}
#tv .vz{flex:1;display:flex;align-items:center;justify-content:center;text-align:center;font-size:1.35em;color:var(--tm);padding:1em}
#tv .pl{flex:1;min-height:0;display:grid;grid-template-rows:repeat(5,minmax(0,1fr))}#tv .pl div{border-top:1px solid var(--tl);display:flex;flex-direction:column;justify-content:center;min-height:0;min-width:0}#tv .pl div:first-child{border-top:0}#tv .pl p{margin:0;font-size:1.15em;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--tm)}#tv .pl p b{font-size:1.2em;color:#eaf3fc}#tv .pl p em{float:right;font-style:normal;color:#eaf3fc}#tv .pl p.mo{color:#d5e5f5}
#tv .ctl{position:absolute;left:50%;bottom:3.4em;transform:translateX(-50%);display:none;gap:.6em;background:#0b2a4a;border:1px solid var(--tl);border-radius:.8em;padding:.6em}#tv.mx .ctl{display:flex}#tv .ctl button{font:600 max(14px,1.2em) var(--body);background:#17324d;color:#eaf3fc;border:0;border-radius:.5em;padding:.6em 1em;min-height:44px;cursor:pointer}
</style>
</head>'''
assert s.count('</head>')>=1
i=s.index('</head>'); s=s[:i]+CSS+s[i+len('</head>'):]

ICONE='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg>'
i=s.index('<button data-v="monit" id="tabMonit">'); j=s.index('</button>',i)+len('</button>')
s=s[:j]+'\n      <button type="button" id="tabTv">'+ICONE+'<span>Modo TV</span></button>'+s[j:]

R('document.body.classList.toggle("app",v==="vApp");','document.body.classList.toggle("app",v==="vApp");if(TV_ON){if(v==="vApp")tvIniciar();else tvSair();}')
R('const VIEWS=["vConfig","vLogin","vSenha","vApp"];','const TV_ON=new URLSearchParams(location.search).get("tv")==="1";\nconst VIEWS=["vConfig","vLogin","vSenha","vApp"];')

JS=r'''/* ===== Modo TV: uma tela só, fixa, com entrada de cana, motor ocioso, RPM e máquinas ===== */
$("#tabTv").addEventListener("click",e=>{e.stopPropagation();window.open(location.pathname+"?tv=1","_blank","noopener");});
const TV={el:null,d:null,dErro:null,dEm:0,mn:null,mnErro:null,mnVer:null,carregando:false};
/* só leitura: o monit da TV é sempre o oficial, também na base de teste */
const tvRpc=(f,a)=>(typeof rpcOficial==="function"?rpcOficial:rpc)(f,a);
const tvN=(v,c=0)=>v==null||!isFinite(v)?"—":Number(v).toLocaleString("pt-BR",{minimumFractionDigits:c,maximumFractionDigits:c});
const tvHora=t=>{const d=new Date(t),h=String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0");return mnDiaKey(d.getTime())===mnDiaKey(Date.now())?h:mnDia(d.getTime()).slice(0,5)+" "+h;};
const tvDur=ms=>{const m=Math.max(0,Math.round(ms/6e4));return m<60?m+" min":m<1440?Math.floor(m/60)+" h"+(m%60?" "+String(m%60).padStart(2,"0"):""):Math.floor(m/1440)+(Math.floor(m/1440)===1?" dia":" dias");};
const tvFrTxt=f=>"Frente "+f;
async function tvBuscar(){if(TV.carregando||!token)return;TV.carregando=true;
  const ag=new Date().toISOString();
  try{const r=await rpc("molh_cont_disp",{p_token:token,p_ambiente:OC_AMBIENTE,p_ini:ag,p_fim:ag});TV.d={disp:{atualizado_em:r.atualizado_em,maquinas:r.maquinas||[]},cana:TV.d&&TV.d.cana};TV.dErro=null;TV.dEm=Date.now();}catch(e){if(e.message==="SESSAO_EXPIRADA"||e.message==="FORA_HORARIO"){TV.carregando=false;return;}TV.dErro=msgErr(e);}
  /* a entrada de cana só aparece depois que supabase/tv.sql e a função cana-coleta estiverem no banco */
  try{const c=await tvRpc("molh_tv_cana",{p_token:token});if(TV.d)TV.d.cana=c;TV.semCana=false;}catch(e){if(/Could not find the function|HTTP 404/i.test(e.message))TV.semCana=true;else if(!TV.dErro)TV.dErro=msgErr(e);}
  try{await tvMonit();TV.mnErro=null;}catch(e){TV.mnErro=msgErr(e);}
  TV.carregando=false;}
async function tvMonit(){const a=await tvRpc("molh_monit_atual",{p_token:token,p_ambiente:"oficial"});if(!a){TV.mn=null;return;}
  if(a.versao!==TV.mnVer){let b="";for(let i=0;i<a.partes;i++)b+=await tvRpc("molh_monit_parte",{p_token:token,p_ambiente:"oficial",p_versao:a.versao,p_parte:i});
    MN.rows=mnDesempacotar(await mnDesGz(b,a.meta&&a.meta.z));MN.arqs=(a.meta&&a.meta.arqs)||[];MN.limEdit={};MN.base.incluir=false;$("#mnLimModo").value="par";mnOpcoes();TV.mnVer=a.versao;}
  else mnBaseCarregar();
  for(let i=0;i<60&&(MN.par.busca||(MN.base&&MN.base.busca));i++)await new Promise(r=>setTimeout(r,250));
  if(!MN.rows.length){TV.mn=null;return;}
  /* só o último dia do monit, o dia inteiro, todos os equipamentos, sem os ajustes guardados neste navegador */
  document.querySelectorAll("[data-mnlim]").forEach(i=>{i.value=MN_LIM_PADRAO[i.dataset.mnlim.toUpperCase()]||2000;});MN.limSujo=true;
  const ops=$("#mnAte").options,dia=ops[ops.length-1].value;$("#mnDe").value=dia;$("#mnAte").value=dia;$("#mnTipo").value=$("#mnTipo").options[0].value;
  let t0=Infinity,t1=-Infinity;for(const r of MN.rows)if(String(mnDiaKey(r.t))===dia&&mnEhFrente(r.g)){if(r.t<t0)t0=r.t;if(r.t>t1)t1=r.t;}
  const C=mnCalc({so:true,fr:"",hi:0,hf:1439}),min=Math.min(3600,Math.max(600,(t1-t0)/1000*.25)),L=[...C.EQ.entries()].filter(([,x])=>x.lig>=min).map(([k,x])=>({k,tp:mnTipoTxt(x.tipo),fr:mnFrN(x.g)===6?20:mnFrN(x.g),lig:x.lig,exc:x.exc,oc:x.oc,par:x.par||0,max:x.max,lim:x.limR,med:C.mediaTipo[x.tipo]||0}));
  TV.mn={L,t0,t1,min,em:a.importado_em,baseErro:!(MN.base&&MN.base.ok)};}
function tvIniciar(){if(TV.el)return;document.title="Modo TV · "+document.title;
  const el=TV.el=document.createElement("div");el.id="tv";el.innerHTML='<div class="th"><h1>Central COA</h1><div class="hr"></div></div><div class="tc"><div class="vz">Carregando…</div></div><div class="tf"></div><div class="ctl"><button data-tv="f">Tela cheia</button><button data-tv="s">Sair do modo TV</button></div>';
  document.body.appendChild(el);document.documentElement.style.overflow="hidden";
  let mx=null;const mostra=()=>{el.classList.add("mx");clearTimeout(mx);mx=setTimeout(()=>el.classList.remove("mx"),3500);};
  ["mousemove","touchstart"].forEach(n=>el.addEventListener(n,mostra,{passive:true}));
  el.addEventListener("click",e=>{const b=e.target.closest("[data-tv]");if(b)tvCmd(b.dataset.tv);});
  document.addEventListener("keydown",TV.tecla=e=>{if(e.key==="f"||e.key==="F"){e.preventDefault();tvCmd("f");}});
  const wake=()=>{if(navigator.wakeLock&&!document.hidden)navigator.wakeLock.request("screen").catch(()=>{});};wake();document.addEventListener("visibilitychange",wake);
  const ini=Date.now();
  /* uma vez por dia, de madrugada, recarrega para pegar versão nova */
  TV.t1=setInterval(()=>{tvRelogio();if(new Date().getHours()===4&&Date.now()-ini>2*36e5)location.reload();},5000);
  TV.t2=setInterval(()=>tvBuscar().then(tvDesenha),60000);
  tvRelogio();tvBuscar().then(tvDesenha);}
function tvSair(){if(!TV.el)return;clearInterval(TV.t1);clearInterval(TV.t2);document.removeEventListener("keydown",TV.tecla);TV.el.remove();TV.el=null;document.documentElement.style.overflow="";}
function tvCmd(c){if(c==="f"){if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen().catch(()=>{});}else location.href=location.pathname;}
function tvRelogio(){const n=new Date();TV.el.querySelector(".hr").innerHTML=String(n.getHours()).padStart(2,"0")+":"+String(n.getMinutes()).padStart(2,"0")+`<small>${n.toLocaleDateString("pt-BR",{weekday:"long",day:"2-digit",month:"2-digit"})}</small>`;}
function tvDesenha(){if(!TV.el)return;const c=tvCana(),o=tvRank("oc"),r=tvRank("exc"),p=tvMaquinas();
  TV.el.querySelector(".tc").innerHTML=(c.kp||"")+`<div class="gr"><div class="co">${c.h}</div><div class="co">${o.h}</div><div class="co">${r.h}</div><div class="co">${p.h}</div></div>`;
  TV.el.querySelector(".tf").innerHTML=(TV.dErro?`<span class="vel">Sem atualizar desde ${TV.dEm?tvHora(TV.dEm):"o início"}: ${esc(TV.dErro)}</span>`:"")+[...c.f,...o.f,...p.f].sort((a,b)=>b[1]-a[1]).map(x=>`<span class="${x[1]?"vel":""}">${esc(x[0])}</span>`).join("");}
const tvVazio=m=>`<div class="vz"><div>${esc(m)}</div></div>`;
const tvCx=(t,m)=>`<div class="cx"><h2>${t}</h2>${tvVazio(m)}</div>`;
function tvCana(){const T="Entrada de cana",c=TV.d&&TV.d.cana,D=c&&c.dados,er=m=>({h:tvCx(T,m),f:[]});
  if(!TV.d)return er(TV.dErro?"Sem conexão com o sistema.":"Carregando…");if(TV.semCana)return er("Falta ligar a leitura da planilha ENTRADA DE CANA.");
  if(!D)return er("A planilha ENTRADA DE CANA ainda não foi lida."+(c&&/^SEM_ACESSO/.test(c.erro||"")?" Falta liberar o arquivo por link no Google Drive.":""));
  const pl=Date.parse(c.planilha_em),vel=Date.now()-pl,outro=mnDiaKey(pl)!==mnDiaKey(Date.now()),ef=D.meta_ac?D.total/D.meta_ac:0,cor=p=>p>=1?"vd":p>=.7?"amr":"al",cr=p=>p>=1?"var(--ok)":p>=.7?"var(--am)":"var(--vm)";
  const uh=D.ultima>=0?D.horas[D.ultima]:null,mx=Math.max(D.meta_hora||0,...D.horas.map(x=>x.t))*1.14||1,hh=h=>String(h).padStart(2,"0"),mh=D.meta_hora&&D.meta_hora%1?1:0;
  const K=[["Entrada de cana "+(outro?"em "+mnDia(pl).slice(0,5):"hoje"),tvN(D.total)+"<small> t</small>",tvN(D.viagens)+" viagens"],["Da meta até agora",`<i style="font-style:normal" class="${cor(ef)}">${tvN(ef*100)}%</i>`,"meta "+tvN(D.meta_ac)+" t"],
    ["Última hora"+(uh?" ("+hh(uh.h)+"h)":""),uh?tvN(uh.t)+"<small> t</small>":"—",uh?uh.v+" viagens":""],["Média por hora",tvN(D.media)+"<small> t</small>","meta "+tvN(D.meta_hora,mh)+" t"],
    ["Projeção do dia",tvN(D.projecao)+"<small> t</small>","meta "+tvN(D.meta_dia)+" t"],["Carregados no pátio",tvN(D.patio),tvN(D.trajeto)+" no trajeto"]];
  return {kp:`<div class="kp">${K.map(k=>`<div><span>${k[0]}</span><b>${k[1]}</b><em>${k[2]}</em></div>`).join("")}</div>`,
    h:`<div class="cx"><h2>Entrada por hora<small>toneladas</small></h2><div class="gh">${D.horas.map(x=>`<div class="c${D.meta_hora&&x.t>=D.meta_hora?" ok":""}">${x.h<=D.ultima&&x.t/mx<.2?`<b>${tvN(x.t)}</b>`:""}<i style="height:${(x.t/mx*100).toFixed(1)}%">${x.t/mx>=.2?`<b>${tvN(x.t)}</b>`:""}</i><span>${x.h%2?"":hh(x.h)}</span></div>`).join("")}${D.meta_hora?`<div class="mt" style="bottom:${(D.meta_hora/mx*100).toFixed(1)}%"><b>meta ${tvN(D.meta_hora,mh)} t/h</b></div>`:""}</div></div>
    <div class="cx"><h2>Entrada por frente</h2><div class="tfz"><table><thead><tr><th>Frente</th><th>Toneladas</th><th>Da meta até agora</th><th>Viagens</th></tr></thead><tbody>${D.frentes.map(f=>{const p=f.meta_ac?f.t/f.meta_ac:null;return `<tr><td><b>${f.f}</b></td><td><b>${tvN(f.t)}</b></td><td>${p==null?"—":`<span class="ba"><i style="width:${Math.min(100,p*100).toFixed(0)}%;background:${cr(p)}"></i></span><b class="${cor(p)}" style="display:inline-block;min-width:2.6em">${tvN(p*100)}%</b>`}</td><td>${tvN(f.v)}</td></tr>`;}).join("")}</tbody></table></div></div>`,
    f:[["Cana: salva às "+tvHora(pl)+(vel>54e5?" (há "+tvDur(vel)+")":""),vel>54e5||outro],...(c.erro?[["Cana: última leitura falhou às "+tvHora(c.erro_em),true]]:[])]};}
function tvRank(cp){const oc=cp==="oc",T=oc?"Motor ocioso":"Acima do RPM",M=TV.mn;if(!M)return {h:tvCx(T,TV.mnErro?"Não deu para carregar o monit: "+TV.mnErro:TV.d?"Nenhum monit importado.":"Carregando…"),f:[]};
  const vel=Date.now()-M.t1,hm=t=>{const d=new Date(t);return String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0");},lista=(tp,tit)=>{const L=M.L.filter(x=>x.tp===tp),A=L.filter(x=>x[cp]>0).sort((a,b)=>b[cp]/b.lig-a[cp]/a.lig).slice(0,7),mx=A.length?A[0][cp]/A[0].lig:1;
    return `<div class="cx"><h2>${T}<small>${tit}</small></h2>${A.length?`<div class="rk">${A.map((x,i)=>{const p=x[cp]/x.lig,al=p>(oc?.1:x.med);return `<div class="r"><span class="p">${i+1}</span><span class="n"><b>${esc(x.k)}</b><small>F${x.fr??"—"}</small></span><span class="bb"><u><i style="width:${Math.max(2,p/mx*100).toFixed(1)}%;background:${oc?"var(--vp)":"var(--az)"}"></i></u><small>${mnHM(x[cp])} h</small></span><span class="v ${al?"al":""}">${mnPct(p)}</span></div>`;}).join("")}</div>`:tvVazio(L.length?"Nenhuma máquina "+(oc?"com motor ocioso.":"acima do limite."):"Sem leituras no monit.")}</div>`;};
  return {h:lista("Colhedora","colhedoras")+lista("Trator","transbordos"),
    f:[[`Monit: ${mnDia(M.t1).slice(0,5)}, das ${hm(M.t0)} às ${hm(M.t1)}`+(vel>72e5?" (há "+tvDur(vel)+")":""),vel>72e5],["% do motor ligado · vermelho: ocioso acima de 10%, RPM acima da média do tipo",false],...(M.baseErro?[["Frotas na BASE e na MAQNELSON podem estar incluídas",true]]:[])]};}
function tvMaquinas(){const T="Máquinas disponíveis",P=TV.d&&TV.d.disp,er=m=>({h:tvCx(T,m),f:[]});if(!P)return er(TV.dErro?"Sem conexão com o sistema.":"Carregando…");
  const M=P.maquinas||[];if(!M.length)return er("Sem dados da planilha de disponibilidade.");
  const at=Date.parse(P.atualizado_em),vel=Date.now()-at,ST={MAN:"",PREV:"Preventiva: ",REF:"Reforma: ",OPE:"Operacional: "},frs=[...new Set(M.map(m=>m.frente))].sort((a,b)=>a-b);
  const cel=(f,tp)=>{const L=M.filter(m=>(f==null||m.frente===f)&&m.tipo===tp);if(!L.length)return "<td>—</td>";const ok=L.filter(m=>m.status==="OK").length,p=ok/L.length;return `<td><b>${ok}</b>/${L.length} <b class="${p>=.85?"vd":p>=.7?"amr":"al"}" style="display:inline-block;min-width:2.8em">${tvN(p*100)}%</b></td>`;};
  const vistas=new Set(),par=M.filter(m=>m.status!=="OK"&&!vistas.has(m.frota)&&vistas.add(m.frota)).sort((a,b)=>(Date.parse(b.parada_desde)||0)-(Date.parse(a.parada_desde)||0)),N=5;
  return {h:`<div class="cx"><h2>${T}<small>boas/total</small></h2><div class="tfz"><table><thead><tr><th>Frente</th><th>Colhedoras</th><th>Transbordos</th></tr></thead><tbody>${frs.map(f=>`<tr><td><b>${f}</b></td>${cel(f,"Colhedora")}${cel(f,"Transbordo")}</tr>`).join("")}<tr><td><b>Total</b></td>${cel(null,"Colhedora")}${cel(null,"Transbordo")}</tr></tbody></table></div></div>
    <div class="cx"><h2>Paradas mais recentes<small>${par.length>N?`${N} de ${par.length}`:par.length}</small></h2>${par.length?`<div class="pl">${par.slice(0,N).map(m=>{const q=(ST[m.status]||"")+String(m.motivo||"sem motivo").toLowerCase();return `<div><p><b>${m.frota}</b> ${m.tipo==="Colhedora"?"colhedora":"transbordo"} · F${m.frente}<em>${m.parada_desde?"há "+tvDur(Date.now()-Date.parse(m.parada_desde)):""}</em></p><p class="mo">${esc(q.replace(/^\S/,c=>c.toUpperCase()))}</p></div>`;}).join("")}</div>`:tvVazio("Nenhuma máquina parada.")}</div>`,
    f:[["Disponibilidade: lida às "+tvHora(at)+(vel>12e5?" (há "+tvDur(vel)+")":""),vel>12e5],...(!M.some(m=>m.tipo==="Colhedora")?[["Colhedoras sem leitura na planilha",true]]:[])]};}

/* ---------- início ---------- */'''
R('/* ---------- início ---------- */',JS)
open(p,'w').write(s)
