"""Em avaliação (16/12/2026, pedido do usuário). **Modo TV**: tela cheia para a TV da sala, trocando de quadro sozinha.
- Menu Frota › "Modo TV" abre outra janela (endereço com ?tv=1), já em modo TV. Precisa estar logado (qualquer perfil).
- Quadros: 1) Entrada de cana (por hora, por frente, meta, projeção, pátio); 2) Ranking de motor ocioso; 3) Ranking de RPM
  (colhedoras e transbordos lado a lado, 10 primeiros); 4) Máquinas paradas (planilha de disponibilidade).
- Troca a cada 20 s. Setas mudam o quadro, espaço pausa, F põe em tela cheia; os botões aparecem ao mexer o mouse.
- Rankings: mesmas contas do Monit RPM (mnCalc), sempre com o último monit OFICIAL importado, só o último dia dele, limite dos
  Parâmetros do turno e sem as frotas na BASE/MAQNELSON. Só frota, sem nome de operador.
- Frente 6 do monit aparece como Frente 20, como nas planilhas de entrada de cana e de disponibilidade.
- Mostra a hora de cada dado; fica amarelo quando está velho (monit 2 h, planilha de cana 1 h 30, disponibilidade 20 min).
- Banco: `supabase/tv.sql` (molh_tv_cana, só leitura; ainda NÃO aplicado) e função `cana-coleta` (lê a planilha ENTRADA DE CANA a cada 5 min)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

CSS='''<style>
#tv{position:fixed;inset:0;z-index:9999;background:#06121f;color:#eaf3fc;font-family:var(--body);font-size:min(1vw,1.778vh);display:flex;flex-direction:column;overflow:hidden;line-height:1.25;--tl:#1c3a58;--tm:#9db8d3;--ts:#0c2036;--ok:#4cc283;--am:#f0b440;--vm:#ff7b7b;--az:#5aa2f2;--vp:#3fb8ad}
#tv *{box-sizing:border-box}#tv b,#tv strong{font-weight:600}
#tv .th{display:flex;align-items:center;gap:1.6em;padding:1em 2em .8em;background:#0b2a4a}
#tv .th h1{font:700 2.7em/1 var(--display);margin:0;letter-spacing:.01em}#tv .th .sub{color:#c3d8ee;font-size:1.25em}
#tv .th .hr{margin-left:auto;text-align:right;font:600 2.7em/1 var(--display);font-variant-numeric:tabular-nums}#tv .th .hr small{display:block;font:400 .42em/1.3 var(--body);color:#c3d8ee}
#tv .tp{height:.3em;background:#0b2a4a}#tv .tp i{display:block;height:100%;width:0;background:var(--az)}
#tv .tc{flex:1;min-height:0;padding:1.3em 2em 1em;display:flex;flex-direction:column;gap:1.2em}
#tv .tf{display:flex;gap:2.4em;align-items:center;padding:.7em 2em;border-top:1px solid var(--tl);font-size:1.15em;color:var(--tm)}#tv .tf .vel{color:var(--am);font-weight:600}#tv .tf .pts{margin-left:auto;display:flex;gap:.6em}#tv .tf .pts i{width:.75em;height:.75em;border-radius:50%;background:var(--tl)}#tv .tf .pts i.on{background:var(--az)}
#tv .kp{display:grid;grid-template-columns:repeat(6,1fr);gap:1em}#tv .kp div{background:var(--ts);border-radius:.8em;padding:.8em 1.1em}#tv .kp span{display:block;font-size:1.15em;color:var(--tm)}#tv .kp b{display:block;font:700 3.3em/1.05 var(--display);font-variant-numeric:tabular-nums}#tv .kp b small{font-size:.5em;font-weight:600}#tv .kp em{font-style:normal;font-size:1.1em;color:var(--tm)}
#tv .d2{flex:1;min-height:0;display:grid;gap:1.6em;grid-template-columns:1.15fr 1fr}#tv .d2.ig{grid-template-columns:1fr 1fr}
#tv .cx{background:var(--ts);border-radius:.8em;padding:1em 1.3em;display:flex;flex-direction:column;min-height:0;min-width:0}#tv .cx>h2{font:600 1.9em/1.1 var(--display);margin:0 0 .4em;display:flex;align-items:baseline;gap:.6em}#tv .cx>h2 small{font:400 .62em var(--body);color:var(--tm)}
#tv .gh{flex:1;min-height:0;display:grid;grid-template-columns:repeat(24,minmax(0,1fr));gap:.3em;position:relative;margin-bottom:1.7em}#tv .gh .c{position:relative;display:flex;flex-direction:column;justify-content:flex-end;min-height:0}#tv .gh .c i{display:block;border-radius:.25em .25em 0 0;background:var(--az);min-height:0}#tv .gh .c.ok i{background:var(--ok)}#tv .gh .c b{font-size:1em;margin:0 -.3em;white-space:nowrap;text-align:center;font-variant-numeric:tabular-nums}#tv .gh .c span{position:absolute;top:100%;left:0;right:0;text-align:center;font-size:1.05em;color:var(--tm);padding-top:.25em}#tv .gh .mt{position:absolute;left:0;right:0;border-top:.14em dashed var(--am)}#tv .gh .mt b{position:absolute;right:0;bottom:.15em;color:var(--am);font-size:1.15em}
#tv table{width:100%;min-width:0;font-size:1em;border-collapse:collapse;font-variant-numeric:tabular-nums}#tv .tfz{flex:1;min-height:0;display:flex}#tv .tfz table{height:100%}#tv th{font-weight:500;font-size:1.2em;text-transform:none;letter-spacing:0;background:none;color:var(--tm);text-align:right;padding:.2em .4em}#tv td{text-align:right;border-top:1px solid var(--tl);padding:.2em .4em;font-size:1.55em}#tv th:first-child,#tv td:first-child{text-align:left}#tv td .ba{display:inline-block;width:5.6em;height:.7em;background:#17324d;border-radius:.3em;overflow:hidden;vertical-align:middle;margin-right:.5em}#tv td .ba i{display:block;height:100%}
#tv .rk{flex:1;min-height:0;display:grid;grid-template-rows:repeat(10,1fr)}#tv .rk .r{display:grid;grid-template-columns:2em 8.2em 1fr 6em 8.5em;align-items:center;gap:1em;border-top:1px solid var(--tl);min-height:0}#tv .rk .r:first-child{border-top:0}#tv .rk .p{font:600 1.7em var(--display);color:var(--tm);text-align:right}#tv .rk .n b{font:700 2.2em/1 var(--display)}#tv .rk .n small{font-size:1.1em;color:var(--tm);margin-left:.5em}#tv .rk .bb{height:1.5em;background:#17324d;border-radius:.3em;overflow:hidden}#tv .rk .bb i{display:block;height:100%}#tv .rk .v{font:700 2.2em/1 var(--display);text-align:right;font-variant-numeric:tabular-nums}#tv .rk .x{font-size:1.15em;color:var(--tm);line-height:1.2;font-variant-numeric:tabular-nums}
#tv .al{color:var(--vm)}#tv .vd{color:var(--ok)}#tv .amr{color:var(--am)}
#tv .vz{flex:1;display:flex;align-items:center;justify-content:center;text-align:center;font-size:1.7em;color:var(--tm);padding:1em}
#tv .pl{flex:1;min-height:0;overflow:hidden}#tv .pl td{font-size:1.55em;padding:.5em .4em;text-align:left;white-space:nowrap}#tv .pl th{text-align:left}#tv .pl td.mo{color:#c3d8ee;font-size:1.35em;width:46%;max-width:0;overflow:hidden;text-overflow:ellipsis}
#tv .ctl{position:absolute;left:50%;bottom:4.6em;transform:translateX(-50%);display:none;gap:.6em;background:#0b2a4a;border:1px solid var(--tl);border-radius:.8em;padding:.6em}#tv.mx .ctl{display:flex}#tv .ctl button{font:600 max(14px,1.2em) var(--body);background:#17324d;color:#eaf3fc;border:0;border-radius:.5em;padding:.6em 1em;min-height:44px;cursor:pointer}#tv:not(.mx){cursor:none}
</style>
</head>'''
assert s.count('</head>')>=1
i=s.index('</head>'); s=s[:i]+CSS+s[i+len('</head>'):]

ICONE='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg>'
i=s.index('<button data-v="contingencia" id="tabCont">'); j=s.index('</button>',i)+len('</button>')
s=s[:j]+'\n      <button type="button" id="tabTv">'+ICONE+'<span>Modo TV</span></button>'+s[j:]

R('document.body.classList.toggle("app",v==="vApp");','document.body.classList.toggle("app",v==="vApp");if(TV_ON){if(v==="vApp")tvIniciar();else tvSair();}')
R('const VIEWS=["vConfig","vLogin","vSenha","vApp"];','const TV_ON=new URLSearchParams(location.search).get("tv")==="1";\nconst VIEWS=["vConfig","vLogin","vSenha","vApp"];')

JS=r'''/* ===== Modo TV: tela cheia que troca de quadro sozinha (entrada de cana, motor ocioso, RPM e máquinas paradas) ===== */
$("#tabTv").addEventListener("click",e=>{e.stopPropagation();window.open(location.pathname+"?tv=1","_blank","noopener");});
const TV={el:null,q:0,ini:0,pausa:false,d:null,dErro:null,dEm:0,mn:null,mnErro:null,mnVer:null,seg:20,quadros:["cana","ocioso","rpm","paradas"],carregando:false};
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
  const el=TV.el=document.createElement("div");el.id="tv";el.innerHTML='<div class="th"><div><h1></h1><div class="sub"></div></div><div class="hr"></div></div><div class="tp"><i></i></div><div class="tc"><div class="vz">Carregando…</div></div><div class="tf"></div><div class="ctl"><button data-tv="-1">◀ Anterior</button><button data-tv="p">Pausar</button><button data-tv="1">Próximo ▶</button><button data-tv="f">Tela cheia</button><button data-tv="s">Sair do modo TV</button></div>';
  document.body.appendChild(el);document.documentElement.style.overflow="hidden";
  let mx=null;const mostra=()=>{el.classList.add("mx");clearTimeout(mx);mx=setTimeout(()=>el.classList.remove("mx"),3500);};
  ["mousemove","touchstart"].forEach(n=>el.addEventListener(n,mostra,{passive:true}));
  el.addEventListener("click",e=>{const b=e.target.closest("[data-tv]");if(b)tvCmd(b.dataset.tv);});
  document.addEventListener("keydown",TV.tecla=e=>{const c={ArrowRight:"1",ArrowLeft:"-1"," ":"p",f:"f",F:"f"}[e.key];if(c){e.preventDefault();tvCmd(c);}});
  const wake=()=>{if(navigator.wakeLock&&!document.hidden)navigator.wakeLock.request("screen").catch(()=>{});};wake();document.addEventListener("visibilitychange",wake);
  const ini=Date.now();TV.ini=ini;
  TV.t1=setInterval(()=>{const n=Date.now();if(TV.pausa)TV.ini+=500;const p=(n-TV.ini)/(TV.seg*1000);if(p>=1){tvIr(1);}else el.querySelector(".tp i").style.width=(p*100).toFixed(1)+"%";tvRelogio();
    /* uma vez por dia, de madrugada, recarrega para pegar versão nova */
    const d=new Date(n);if(d.getHours()===4&&n-ini>2*36e5)location.reload();},500);
  TV.t2=setInterval(()=>tvBuscar().then(tvDesenha),60000);
  tvRelogio();tvBuscar().then(tvDesenha);}
function tvSair(){if(!TV.el)return;clearInterval(TV.t1);clearInterval(TV.t2);document.removeEventListener("keydown",TV.tecla);TV.el.remove();TV.el=null;document.documentElement.style.overflow="";}
function tvCmd(c){if(c==="p"){TV.pausa=!TV.pausa;TV.el.querySelector('[data-tv="p"]').textContent=TV.pausa?"Continuar":"Pausar";tvDesenha();}
  else if(c==="f"){if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen().catch(()=>{});}
  else if(c==="s")location.href=location.pathname;else tvIr(+c);}
function tvIr(d){TV.q=(TV.q+d+TV.quadros.length)%TV.quadros.length;TV.ini=Date.now();tvDesenha();}
function tvRelogio(){const n=new Date();TV.el.querySelector(".hr").innerHTML=String(n.getHours()).padStart(2,"0")+":"+String(n.getMinutes()).padStart(2,"0")+`<small>${n.toLocaleDateString("pt-BR",{weekday:"long",day:"2-digit",month:"2-digit"})}</small>`;}
function tvDesenha(){if(!TV.el)return;const q=TV.quadros[TV.q],r=({cana:tvCana,ocioso:()=>tvRank("oc"),rpm:()=>tvRank("exc"),paradas:tvParadas})[q]();
  TV.el.querySelector("h1").textContent=r.t;TV.el.querySelector(".sub").textContent=r.s||"";TV.el.querySelector(".tc").innerHTML=r.h;
  TV.el.querySelector(".tf").innerHTML=(r.f||[]).map(x=>`<span class="${x[1]?"vel":""}">${esc(x[0])}</span>`).join("")+(TV.pausa?'<span class="vel">Pausado</span>':"")+(TV.dErro?`<span class="vel">Sem atualizar desde ${TV.dEm?tvHora(TV.dEm):"o início"}: ${esc(TV.dErro)}</span>`:"")+`<span class="pts">${TV.quadros.map((_,i)=>`<i class="${i===TV.q?"on":""}"></i>`).join("")}</span>`;}
const tvVazio=m=>`<div class="vz"><div>${esc(m)}</div></div>`;
function tvCana(){const t="Entrada de cana",c=TV.d&&TV.d.cana,D=c&&c.dados;if(!TV.d)return {t,h:tvVazio(TV.dErro?"Sem conexão com o sistema.":"Carregando…")};
  if(TV.semCana)return {t,h:tvVazio("Falta ligar a leitura da planilha ENTRADA DE CANA.")};
  if(!D)return {t,h:tvVazio("A planilha ENTRADA DE CANA ainda não foi lida."+(c&&/^SEM_ACESSO/.test(c.erro||"")?" Falta liberar o arquivo por link no Google Drive.":""))};
  const pl=Date.parse(c.planilha_em),vel=Date.now()-pl,outro=mnDiaKey(pl)!==mnDiaKey(Date.now()),ef=D.meta_ac?D.total/D.meta_ac:0,cor=p=>p>=1?"vd":p>=.7?"amr":"al",cr=p=>p>=1?"var(--ok)":p>=.7?"var(--am)":"var(--vm)";
  const uh=D.ultima>=0?D.horas[D.ultima]:null,mx=Math.max(D.meta_hora||0,...D.horas.map(x=>x.t))*1.12||1,hh=h=>String(h).padStart(2,"0");
  const kp=[["Entrada do dia",tvN(D.total)+"<small> t</small>",tvN(D.viagens)+" viagens"],["Da meta até agora",`<i style="font-style:normal" class="${cor(ef)}">${tvN(ef*100)}%</i>`,"meta "+tvN(D.meta_ac)+" t"],
    ["Última hora"+(uh?" ("+hh(uh.h)+"h)":""),uh?tvN(uh.t)+"<small> t</small>":"—",uh?uh.v+" viagens":""],["Média por hora",tvN(D.media)+"<small> t</small>","meta "+tvN(D.meta_hora)+" t"],
    ["Projeção do dia",tvN(D.projecao)+"<small> t</small>","meta "+tvN(D.meta_dia)+" t"],["Carregados no pátio",tvN(D.patio),tvN(D.trajeto)+" no trajeto"]];
  const h=`<div class="kp">${kp.map(k=>`<div><span>${k[0]}</span><b>${k[1]}</b><em>${k[2]}</em></div>`).join("")}</div>
    <div class="d2"><div class="cx"><h2>Toneladas por hora</h2><div class="gh">${D.horas.map(x=>`<div class="c${D.meta_hora&&x.t>=D.meta_hora?" ok":""}">${x.h<=D.ultima?`<b>${tvN(x.t)}</b>`:""}<i style="height:${(x.t/mx*100).toFixed(1)}%"></i><span>${hh(x.h)}</span></div>`).join("")}${D.meta_hora?`<div class="mt" style="bottom:${(D.meta_hora/mx*100).toFixed(1)}%"><b>meta ${tvN(D.meta_hora,D.meta_hora%1?1:0)} t/h</b></div>`:""}</div></div>
    <div class="cx"><h2>Por frente</h2><div class="tfz"><table><thead><tr><th>Frente</th><th>Entrada (t)</th><th>Da meta até agora</th><th>Viagens</th><th>t/viagem</th></tr></thead><tbody>${D.frentes.map(f=>{const p=f.meta_ac?f.t/f.meta_ac:null;return `<tr><td><b>${f.f}</b></td><td><b>${tvN(f.t)}</b></td><td>${p==null?"—":`<span class="ba"><i style="width:${Math.min(100,p*100).toFixed(0)}%;background:${cr(p)}"></i></span><b class="${cor(p)}" style="display:inline-block;min-width:2.6em">${tvN(p*100)}%</b>`}</td><td>${tvN(f.v)}</td><td>${f.dens==null?"—":tvN(f.dens,1)}</td></tr>`;}).join("")}</tbody></table></div></div></div>`;
  return {t,s:outro?"Dados de "+mnDia(pl):"Hoje, pela planilha ENTRADA DE CANA",h,f:[["Planilha salva às "+tvHora(pl)+(vel>54e5?" (há "+tvDur(vel)+")":""),vel>54e5||outro],...(c.erro?[["Última leitura falhou às "+tvHora(c.erro_em),true]]:[])]};}
function tvRank(cp){const oc=cp==="oc",t=oc?"Motor ocioso":"RPM acima do limite",M=TV.mn;if(!M)return {t,h:tvVazio(TV.mnErro?"Não deu para carregar o monit: "+TV.mnErro:TV.d?"Nenhum monit importado.":"Carregando…")};
  const vel=Date.now()-M.t1,lista=(tp,tit)=>{const L=M.L.filter(x=>x.tp===tp),A=L.filter(x=>x[cp]>0).sort((a,b)=>b[cp]/b.lig-a[cp]/a.lig).slice(0,10),lig=L.reduce((a,x)=>a+x.lig,0),g=lig?L.reduce((a,x)=>a+x[cp],0)/lig:0,mx=A.length?A[0][cp]/A[0].lig:1;
    return `<div class="cx"><h2>${tit}<small>${L.length?`${L.length} máquinas · geral ${mnPct(g)}`:""}</small></h2>${A.length?`<div class="rk">${A.map((x,i)=>{const p=x[cp]/x.lig,al=p>(oc?.1:x.med);return `<div class="r"><span class="p">${i+1}</span><span class="n"><b>${esc(x.k)}</b><small>F${x.fr??"—"}</small></span><span class="bb"><i style="width:${Math.max(2,p/mx*100).toFixed(1)}%;background:${oc?"var(--vp)":"var(--az)"}"></i></span><span class="v ${al?"al":""}">${mnPct(p)}</span><span class="x">${mnHM(x[cp])} h<br>${oc?x.par+(x.par===1?" parada":" paradas"):"máx. "+mnNum(x.max)}</span></div>`;}).join("")}</div>`:tvVazio(L.length?"Nenhuma máquina "+(oc?"com motor ocioso.":"acima do limite."):"Sem leituras no monit.")}</div>`;};
  return {t,s:`${oc?"Tempo parado com motor ligado":"Tempo acima do limite de RPM do turno"}, em % do motor ligado · ${mnDia(M.t1)}, das ${mnEvoHora(M.t0)} às ${mnEvoHora(M.t1)}`,h:`<div class="d2 ig">${lista("Colhedora","Colhedoras")}${lista("Trator","Transbordos")}</div>`,
    f:[["Monit até "+tvHora(M.t1)+(vel>72e5?" (há "+tvDur(vel)+")":""),vel>72e5],["Vermelho: "+(oc?"acima da meta de 10%":"acima da média do tipo"),false],["Só máquinas com "+tvDur(M.min*1000)+" ou mais de motor ligado",false],...(M.baseErro?[["Frotas na BASE e na MAQNELSON podem estar incluídas",true]]:[])]};}
const mnEvoHora=t=>{const d=new Date(t);return String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0");};
function tvParadas(){const t="Máquinas paradas",P=TV.d&&TV.d.disp;if(!P)return {t,h:tvVazio(TV.dErro?"Sem conexão com o sistema.":"Carregando…")};
  const M=P.maquinas||[];if(!M.length)return {t,h:tvVazio("Sem dados da planilha de disponibilidade.")};
  const at=Date.parse(P.atualizado_em),vel=Date.now()-at,ST={MAN:"Manutenção",PREV:"Preventiva",REF:"Reforma",OPE:"Operacional"},frs=[...new Set(M.map(m=>m.frente))].sort((a,b)=>a-b);
  const cel=(f,tp)=>{const L=M.filter(m=>(f==null||m.frente===f)&&m.tipo===tp);if(!L.length)return "<td>—</td>";const ok=L.filter(m=>m.status==="OK").length,p=ok/L.length;return `<td><b>${ok}</b> de ${L.length} <b class="${p>=.85?"vd":p>=.7?"amr":"al"}" style="display:inline-block;min-width:2.8em">${tvN(p*100)}%</b></td>`;};
  const vistas=new Set(),par=M.filter(m=>m.status!=="OK"&&!vistas.has(m.frota)&&vistas.add(m.frota)).sort((a,b)=>(Date.parse(b.parada_desde)||0)-(Date.parse(a.parada_desde)||0)),N=10,semCol=!M.some(m=>m.tipo==="Colhedora");
  const h=`<div class="d2" style="grid-template-columns:1fr 1.75fr"><div class="cx"><h2>Disponíveis por frente</h2><div class="tfz"><table><thead><tr><th>Frente</th><th>Colhedoras</th><th>Transbordos</th></tr></thead><tbody>${frs.map(f=>`<tr><td><b>${f}</b></td>${cel(f,"Colhedora")}${cel(f,"Transbordo")}</tr>`).join("")}<tr><td><b>Total</b></td>${cel(null,"Colhedora")}${cel(null,"Transbordo")}</tr></tbody></table></div></div>
    <div class="cx"><h2>Paradas mais recentes<small>${par.length} paradas${par.length>N?`, mostrando ${N}`:""}</small></h2>${par.length?`<div class="pl"><table><thead><tr><th>Frota</th><th>Frente</th><th>Situação</th><th>Parada há</th><th>Motivo</th></tr></thead><tbody>${par.slice(0,N).map(m=>{const q=String(m.motivo||"—").toLowerCase().replace(/^\S/,c=>c.toUpperCase());return `<tr><td><b>${m.frota}</b> ${m.tipo==="Colhedora"?"colh.":"transb."}</td><td>${m.frente}</td><td>${esc(ST[m.status]||m.status)}</td><td>${m.parada_desde?tvDur(Date.now()-Date.parse(m.parada_desde)):"—"}</td><td class="mo">${esc(q)}</td></tr>`;}).join("")}</tbody></table></div>`:tvVazio("Nenhuma máquina parada.")}</div></div>`;
  return {t,s:"Colhedoras e transbordos, pela planilha de disponibilidade",h,f:[["Planilha lida às "+tvHora(at)+(vel>12e5?" (há "+tvDur(vel)+")":""),vel>12e5],...(semCol?[["Colhedoras sem leitura na planilha",true]]:[])]};}

/* ---------- início ---------- */'''
R('/* ---------- início ---------- */',JS)
open(p,'w').write(s)
