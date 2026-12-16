"""Em avaliação (16/12/2026, pedido do usuário). **Modo TV**: uma tela só para a TV da sala, com todos os relatórios juntos o tempo todo.
- 16/12/2026, pedido do usuário: "não quero que fique passando". Saiu a troca de quadros; tudo fica fixo e só os números mudam.
- Menu Frota › "Modo TV" abre outra janela (endereço com ?tv=1), já em modo TV. Precisa estar logado (qualquer perfil).
- 16/12/2026, pedido do usuário: montagem colorida com (1) o acompanhamento de manutenção no estilo do Painel CTT do SIGA-MG e
  (2) o quadro da planilha ENTRADA DE CANA (moagem da hora). Embaixo, motor ocioso e RPM acima do limite (5 piores de cada tipo).
- O Painel CTT do SIGA não dá para pôr dentro da tela (o login dele não vale dentro de outro site). O layout é o dele, com os dados da
  planilha de disponibilidade do Drive: frentes, canavieiros, dedicados, reboques e O.S. Geral = tudo somado, como no SIGA.
- Busca dados novos a cada minuto. F põe em tela cheia; os botões aparecem ao mexer o mouse.
- Rankings: mesmas contas do Monit RPM (mnCalc), sempre com o último monit OFICIAL importado, só o último dia dele, limite dos
  Parâmetros do turno e sem as frotas na BASE/MAQNELSON. Só frota, sem nome de operador.
- Frente 6 do monit aparece como Frente 20, como nas planilhas de entrada de cana e de disponibilidade.
- Mostra a hora de cada dado; fica amarelo quando está velho (monit 2 h, planilha de cana 1 h 30, disponibilidade 20 min).
- Disponibilidade: `supabase/tv_manutencao.sql` (molh_tv_manut) e função `tv-manutencao` (abas Colhedora, Transbordos, Caminhões e Reboques).
  Meta 80%, a mesma do SIGA: verde na meta, amarelo de 75%, vermelho abaixo. Disponível = só "ROD" (OK), como na planilha.
- Entrada de cana: `supabase/tv.sql` (molh_tv_cana) e função `cana-coleta`. Densidade verde a partir de 67 t, como na planilha."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

CSS='''<style>
#tv{position:fixed;inset:0;z-index:9999;background:#dbe3ee;color:#1b2a41;font-family:var(--body);font-size:min(1vw,1.778vh);display:flex;flex-direction:column;overflow:hidden;line-height:1.2;--tl:#dde4ee;--tm:#5b6b82;--nv:#1f3f95;--es:#2f3747;--ok:#1c8f4b;--am:#e08a00;--vm:#d5333f;--az:#2f7fd6}
#tv *{box-sizing:border-box}#tv b{font-weight:700}#tv i{font-style:normal}#tv:not(.mx){cursor:none}
#tv .th{display:flex;align-items:center;gap:1.2em;padding:.35em 1em;background:#0b4a80;color:#fff;border-bottom:.25em solid #1c9a55}#tv .th h1{font:700 1.8em/1.1 var(--display);margin:0;color:#fff}#tv .th .hr{margin-left:auto;display:flex;align-items:baseline;gap:.5em;font:700 2em/1 var(--display);font-variant-numeric:tabular-nums}#tv .th .hr small{order:-1;font:400 .55em/1.3 var(--body)}
#tv .tc{flex:1;min-height:0;padding:.6em .7em;display:flex;flex-direction:column;gap:.6em}
#tv .tf{display:flex;gap:1.5em;align-items:center;padding:.25em 1em;background:#fff;font-size:.9em;color:var(--tm);white-space:nowrap;overflow:hidden}#tv .tf .vel{color:#b35c00;font-weight:700}
#tv .mt2{flex:1;min-height:0;display:grid;grid-template-columns:minmax(0,59fr) minmax(0,41fr);gap:.6em}#tv .co{display:flex;flex-direction:column;gap:.6em;min-height:0;min-width:0}
#tv .cx{background:#fff;border-radius:.5em;overflow:hidden;display:flex;flex-direction:column;min-height:0;min-width:0;box-shadow:0 .08em .25em #1b2a4126}#tv .cx>h2{font:700 1.1em/1 var(--body);margin:0;padding:.42em .7em;background:var(--nv);color:#fff;display:flex;align-items:center;justify-content:center;gap:.6em;white-space:nowrap;text-transform:uppercase;letter-spacing:0}#tv .cx>h2 svg{width:1.9em;height:1.25em;margin:-.2em 0}#tv .cx>h2 em{font:700 .9em/1 var(--body);background:#fff;color:#1b2a41;border-radius:1em;padding:.2em .55em}
#tv .cx>h2.es{background:var(--es);font-size:.95em;gap:.3em;padding:.5em .3em}#tv .cx>h2 svg{flex:none}#tv .cx>h2.vm{background:var(--vm)}#tv .cx>h2.vd{background:#1c8f4b;color:#fff}#tv .cx>h2.lj{background:#e9730c}#tv .cx>h2.rx{background:#6b3fa8}
#tv .gz{display:grid;grid-template-columns:8.2em repeat(4,minmax(0,1fr));flex:none}#tv .gz>div{display:flex;align-items:center;justify-content:center;gap:.35em;padding:.3em .3em;border-left:1px solid var(--tl)}#tv .gz>div:first-child{border-left:0;background:#eef2f8}#tv .gz .gw{position:relative;flex:none}#tv .gz svg.g{width:6.1em;height:3.5em;display:block}#tv .gz .gw b{position:absolute;left:0;right:0;bottom:-.1em;text-align:center;font:700 1.12em/1 var(--display);font-variant-numeric:tabular-nums}#tv .gz p{margin:0;font-size:.95em;font-weight:700;line-height:1.15;white-space:nowrap}#tv .gz p small{display:block;font-weight:500;color:var(--tm);font-size:.88em}#tv .gz .os{text-align:center;font-size:.95em;font-weight:600;line-height:1.1;white-space:nowrap}#tv .gz .os b{display:block;font:700 1.9em/1 var(--display)}#tv .gz>div:first-child{gap:.9em}
#tv .fr2{flex:1;min-height:0;display:grid;grid-template-columns:minmax(0,1fr) 12.8em;gap:.6em}#tv .cx>h2.am{background:#e8bf17;color:#1b2a41}#tv .tr{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:space-evenly;padding:.2em .6em}
#tv .fs{display:grid;gap:.4em;padding:.4em;background:#eef2f8;flex:1;min-height:0}#tv .fs>div{background:#fff;border-radius:.4em;padding:.2em .5em;display:flex;flex-direction:column;justify-content:space-evenly;min-width:0;box-shadow:0 .05em .15em #1b2a4122}#tv .fs h3{font:700 1.1em/1 var(--body);margin:0;text-align:center;color:var(--nv);text-transform:none;letter-spacing:0;white-space:nowrap}
#tv .fs .tp{font-size:.76em}#tv .tp{display:flex;align-items:center;justify-content:center;gap:.4em;font-weight:700;white-space:nowrap;font-size:.82em}#tv .tp i{background:var(--es);color:#fff;border-radius:1em;padding:.08em .5em}
#tv .nn{display:grid;grid-template-columns:2.4em 1fr 1fr;align-items:center;text-align:center;line-height:1}#tv .nn svg{width:2.4em;height:1.7em}#tv .nn b{display:block;font:700 1.6em/1 var(--display)}#tv .nn small{font-size:.66em;color:var(--tm)}#tv .tr .nn span{display:flex;align-items:baseline;justify-content:center;gap:.2em}#tv .tr .nn b{font-size:1.3em}#tv .tr .nn small{font-size:.6em}#tv .tr .nn{grid-template-columns:2.4em 1.15fr 1fr;column-gap:.3em}
#tv .br{display:flex;align-items:center;gap:.35em;font-weight:700;font-size:.98em;font-variant-numeric:tabular-nums}#tv .br u{flex:1;height:.8em;background:var(--vm);display:block;border-radius:.15em;overflow:hidden}#tv .br u i{display:block;height:100%;background:var(--ok)}
#tv .pr{display:grid;grid-template-columns:1.05fr 2.1fr .92fr .84fr;gap:.5em;flex:none;height:17.9em}
#tv table{width:100%;min-width:0;font-size:1em;border-collapse:collapse;font-variant-numeric:tabular-nums}#tv th{font-weight:700;font-size:.85em;text-transform:none;letter-spacing:0;background:none;color:var(--nv);text-align:left;padding:.15em .3em;white-space:nowrap}#tv th{border:0}#tv td{text-align:left;border:0;border-top:1px solid var(--tl);padding:0 .2em;font-size:.93em;white-space:nowrap;height:1.1em;line-height:1.1;color:inherit;background:none}
#tv .ls{flex:1;min-height:0;display:flex;gap:.6em;padding:.05em .35em;align-items:flex-start}#tv .ls td b{font-weight:700}#tv .ls td.mo{width:60%;max-width:0;overflow:hidden;text-overflow:ellipsis;color:#33445d}#tv .ls.gr td{height:1.75em;font-size:1.02em}#tv .bl{display:inline-block;width:.75em;height:.75em;border-radius:50%;vertical-align:-.05em}
#tv .ds{flex:1;min-height:0;display:grid;grid-template-rows:1fr 1fr 1fr;align-items:center;justify-items:center;padding:.3em}#tv .dn{margin:0 auto;width:3.25em;height:3.25em;border-radius:50%;display:grid;place-items:center}#tv .dn i{width:2.1em;height:2.1em;border-radius:50%;background:#fff;display:grid;place-items:center;font:700 1em/1 var(--display)}#tv .dn i b{font-size:1.4em}#tv .ds>div{text-align:center;font-size:.95em;font-weight:600}#tv .ds>div>span{display:block;margin-bottom:.05em;font-size:.9em}#tv .lg{display:flex;flex-wrap:wrap;gap:0 .5em;justify-content:center;font-size:.72em;line-height:1.2;padding:0 .1em .3em}
#tv .mo2 table{height:100%}#tv .mo2{flex:none;height:16.6em}#tv .mo2 th,#tv .mo2 td{text-align:right;padding:0 .35em;height:auto;font-size:.93em}#tv .mo2 thead th{background:#213a63;color:#fff;text-align:center;font-size:.84em}#tv .mo2 thead th:first-child{background:#ffe81a;color:#111}#tv .mo2 td:first-child{background:#14265c;color:#fff;text-align:left;font-weight:600}#tv .mo2 td+td{border-left:1px solid var(--tl);font-weight:700}#tv .mo2 .az td+td{background:#e2ecf9}#tv .mo2 .pt td{background:#111a2b;color:#fff;border-color:#2c3a52}#tv .mo2 td:last-child{background:#eef2f8}#tv .mo2 .az td:last-child{background:#cfdff3}#tv .mo2 .pt td:last-child{background:#111a2b}
#tv .kp{display:grid;grid-template-columns:repeat(6,auto);gap:.5em;flex:none}#tv .kp div{border-radius:.5em;padding:.4em .6em;color:#fff;min-width:0}#tv .kp span{display:block;font-size:.8em;font-weight:600;white-space:nowrap}#tv .kp b{font:700 1.6em/1.1 var(--display);font-variant-numeric:tabular-nums;white-space:nowrap}
#tv .gc{flex:1 1 0}#tv .gh{flex:1;min-height:0;display:grid;grid-template-columns:repeat(24,minmax(0,1fr));gap:.2em;position:relative;margin:.4em .5em 1.25em}#tv .gh .c{position:relative;display:flex;flex-direction:column;justify-content:flex-end;min-height:0}#tv .gh .c i{display:block;border-radius:.15em .15em 0 0}#tv .gh .c b{font-size:.82em;line-height:1.15;text-align:center;white-space:nowrap;margin:0 -.3em;font-variant-numeric:tabular-nums}#tv .gh .c span{position:absolute;top:100%;left:0;right:0;text-align:center;font-size:.8em;color:var(--tm);padding-top:.1em}#tv .gh .mt{position:absolute;left:0;right:0;border-top:.14em dashed #e9730c}#tv .gh .mt b{position:absolute;right:0;bottom:.05em;color:#c25a00;font-size:.9em}
#tv .rks{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.6em;flex:none;height:9.8em}
#tv .rk{flex:1;min-height:0;display:grid;grid-template-rows:repeat(5,minmax(0,1fr));padding:.1em .6em}#tv .rk .r{display:grid;grid-template-columns:1em 5.9em minmax(0,1fr) 3.1em 3.9em;align-items:center;gap:.5em;border-top:1px solid var(--tl);white-space:nowrap;font-variant-numeric:tabular-nums;line-height:1}#tv .rk .r:first-child{border-top:0}#tv .rk .p{font-weight:700;color:var(--tm)}#tv .rk .n b{font-size:1.2em}#tv .rk .n small{font-size:.85em;color:var(--tm);margin-left:.25em}#tv .rk u{display:block;height:.8em;background:#e6ebf3;border-radius:.2em;overflow:hidden}#tv .rk u i{display:block;height:100%}#tv .rk .h{color:var(--tm);text-align:right}#tv .rk .v{font-size:1.25em;font-weight:700;text-align:right}
#tv .al{color:var(--vm)}#tv .vd{color:var(--ok)}#tv .amr{color:var(--am)}
#tv .vz{flex:1;display:flex;align-items:center;justify-content:center;text-align:center;font-size:1.2em;color:var(--tm);padding:1em}
#tv .ctl{position:absolute;left:50%;bottom:3em;transform:translateX(-50%);display:none;gap:.6em;background:#0b4a80;border-radius:.8em;padding:.6em}#tv.mx .ctl{display:flex}#tv .ctl button{font:600 max(14px,1.1em) var(--body);background:#fff;color:#0b4a80;border:0;border-radius:.5em;padding:.6em 1em;min-height:44px;cursor:pointer}
</style>
</head>'''
assert s.count('</head>')>=1
i=s.index('</head>'); s=s[:i]+CSS+s[i+len('</head>'):]

ICONE='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg>'
i=s.index('<button data-v="monit" id="tabMonit">'); j=s.index('</button>',i)+len('</button>')
s=s[:j]+'\n      <button type="button" id="tabTv">'+ICONE+'<span>Modo TV</span></button>'+s[j:]

R('document.body.classList.toggle("app",v==="vApp");','document.body.classList.toggle("app",v==="vApp");if(TV_ON){if(v==="vApp")tvIniciar();else tvSair();}')
R('const VIEWS=["vConfig","vLogin","vSenha","vApp"];','const TV_ON=new URLSearchParams(location.search).get("tv")==="1";\nconst VIEWS=["vConfig","vLogin","vSenha","vApp"];')

JS=r'''/* ===== Modo TV: uma tela só, fixa, com manutenção por frente, moagem de cana, motor ocioso e RPM ===== */
$("#tabTv").addEventListener("click",e=>{e.stopPropagation();window.open(location.pathname+"?tv=1","_blank","noopener");});
const TV={el:null,d:null,dErro:null,dEm:0,mn:null,mnErro:null,mnVer:null,carregando:false};
/* só leitura: o monit da TV é sempre o oficial, também na base de teste */
const tvRpc=(f,a)=>(typeof rpcOficial==="function"?rpcOficial:rpc)(f,a);
const tvN=(v,c=0)=>v==null||!isFinite(v)?"—":Number(v).toLocaleString("pt-BR",{minimumFractionDigits:c,maximumFractionDigits:c});
const tvHora=t=>{const d=new Date(t),h=String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0");return mnDiaKey(d.getTime())===mnDiaKey(Date.now())?h:mnDia(d.getTime()).slice(0,5)+" "+h;};
const tvDur=ms=>{const m=Math.max(0,Math.round(ms/6e4));return m<60?m+" min":m<1440?Math.floor(m/60)+" h"+(m%60?" "+String(m%60).padStart(2,"0"):""):Math.floor(m/1440)+(Math.floor(m/1440)===1?" dia":" dias");};
const tvFrTxt=f=>"Frente "+f;
async function tvBuscar(){if(TV.carregando||!token)return;TV.carregando=true;
  try{const r=await tvRpc("molh_tv_manut",{p_token:token});TV.d={man:r,cana:TV.d&&TV.d.cana};TV.dErro=null;TV.dEm=Date.now();}catch(e){if(e.message==="SESSAO_EXPIRADA"||e.message==="FORA_HORARIO"){TV.carregando=false;return;}TV.dErro=msgErr(e);}
  try{const c=await tvRpc("molh_tv_cana",{p_token:token});if(TV.d)TV.d.cana=c;TV.canaErro=null;}catch(e){TV.canaErro=msgErr(e);}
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
const tvVazio=m=>`<div class="vz"><div>${esc(m)}</div></div>`;
const tvCx=(t,m,c="")=>`<div class="cx" style="flex:1"><h2 class="${c}">${t}</h2>${tvVazio(m)}</div>`;
const TV_IC={Canavieiro:'<svg viewBox="0 0 48 32"><path d="M18 9h28v13H18z" fill="#1c8f4b"/><path d="M24 9v13M31 9v13M38 9v13" stroke="#0f6433" stroke-width="1.5"/><path d="M2 24V13l5-6h9v17z" fill="#2f6fc4"/><path d="M5 14l4-4.5h4V14z" fill="#cfe6f7"/><circle cx="9" cy="25" r="4" fill="#27344b"/><circle cx="26" cy="25" r="4" fill="#27344b"/><circle cx="38" cy="25" r="4" fill="#27344b"/></svg>',
  Reboque:'<svg viewBox="0 0 48 32"><path d="M6 7h40v14H6z" fill="#2f6fc4"/><path d="M14 7v14M22 7v14M30 7v14M38 7v14" stroke="#1b4a8c" stroke-width="1.5"/><path d="M0 22h46v2H0z" fill="#27344b"/><circle cx="14" cy="26" r="4" fill="#27344b"/><circle cx="32" cy="26" r="4" fill="#27344b"/><circle cx="41" cy="26" r="4" fill="#27344b"/></svg>',
  Colhedora:'<svg viewBox="0 0 48 32"><path d="M4 24V13l7-2h14l3 4h8v9z" fill="#1c8f4b"/><path d="M15 4h10v8H15z" fill="#27344b"/><path d="M17 6h6v5h-6z" fill="#bfe0f5"/><path d="M33 16L43 3l4 2-7 15z" fill="#f2c319"/><path d="M1 20h7v7H1z" fill="#f2c319"/><rect x="9" y="22" width="24" height="8" rx="4" fill="#27344b"/><circle cx="14" cy="26" r="2" fill="#9fb0c6"/><circle cx="21" cy="26" r="2" fill="#9fb0c6"/><circle cx="28" cy="26" r="2" fill="#9fb0c6"/></svg>',
  Transbordo:'<svg viewBox="0 0 48 32"><path d="M18 6h26l-3 16H21z" fill="#f2c319"/><path d="M24 6v16M30 6v16M36 6v16" stroke="#b98b00" stroke-width="1.5"/><path d="M1 21v-7h7V6h8v16z" fill="#1c8f4b"/><path d="M9.5 8h5v6h-5z" fill="#bfe0f5"/><circle cx="5" cy="25" r="4" fill="#27344b"/><circle cx="14" cy="23.5" r="6" fill="#27344b"/><circle cx="14" cy="23.5" r="2.2" fill="#f2c319"/><circle cx="29" cy="26" r="4.5" fill="#27344b"/><circle cx="38" cy="26" r="4.5" fill="#27344b"/></svg>'};
const TV_ST={MAN:["Corretiva","#d5333f"],PREV:["Preventiva","#2f7fd6"],REF:["Reforma","#1b2230"],OPE:["Operacional","#f08a1c"]},tvCor=p=>p>=.8?"vd":p>=.75?"amr":"al",tvHex=p=>p>=.8?"#1c8f4b":p>=.75?"#f0a010":"#d5333f";
function tvDesenha(){if(!TV.el)return;const c=tvCana(),o=tvRank("oc"),r=tvRank("exc"),p=tvMaquinas();
  TV.el.querySelector(".tc").innerHTML=`<div class="mt2"><div class="co">${p.h}</div><div class="co">${c.h}</div></div><div class="rks">${o.h}${r.h}</div>`;
  TV.el.querySelector(".tf").innerHTML=(TV.dErro?`<span class="vel">Sem atualizar desde ${TV.dEm?tvHora(TV.dEm):"o início"}: ${esc(TV.dErro)}</span>`:"")+[...p.f,...c.f,...o.f].sort((a,b)=>b[1]-a[1]).map(x=>`<span class="${x[1]?"vel":""}">${esc(x[0])}</span>`).join("");}
function tvCana(){const T="Moagem de cana",c=TV.d&&TV.d.cana,D=c&&c.dados,er=m=>({h:tvCx(T,m,"vd"),f:[]});
  if(!TV.d)return er(TV.dErro?"Sem conexão com o sistema.":"Carregando…");if(!D)return er(TV.canaErro?"Não deu para carregar a entrada de cana: "+TV.canaErro:"A planilha ENTRADA DE CANA ainda não foi lida."+(c&&/^SEM_ACESSO/.test(c.erro||"")?" Falta liberar o arquivo por link no Google Drive.":""));
  const pl=Date.parse(c.planilha_em),vel=Date.now()-pl,outro=mnDiaKey(pl)!==mnDiaKey(Date.now()),hh=h=>String(h).padStart(2,"0"),F=D.frentes.filter(f=>f.f!==4||f.t>0),U=D.ultima>=0?D.horas[D.ultima]:null,z="—",mh=D.meta_hora||0;
  const dc=d=>d==null?"":d>=67?"vd":"al",dn=d=>d==null?z:tvN(d,1),cel=(t,k="")=>`<td class="${k}">${t}</td>`,lin=(n,k,fs,g)=>`<tr class="${k}"><td>${n}</td>${F.map(fs).join("")}${g}</tr>`;
  /* densidade da hora por frente: só quando a frente pesou na hora (viagens por hora não vêm separadas por frente) */
  const ef=D.meta_ac?D.total/D.meta_ac:0,dg=D.viagens?D.total/D.viagens:null,uh=U&&U.v?U.t/U.v:null;
  const tab=`<table><thead><tr><th>${esc(D.moenda_txt||"Moenda")}</th>${F.map(f=>`<th>Frente ${f.f}</th>`).join("")}<th>Geral</th></tr></thead><tbody>${
    lin("Entrada da hora (t)","",f=>cel(U&&U.f[f.f]?tvN(U.f[f.f],1):z),cel(U?tvN(U.t,1):z))}${
    lin("Total por frente (t)","",f=>cel(tvN(f.t,1),f.t>=f.meta_ac?"vd":"al"),cel(tvN(D.total,1),ef>=1?"vd":"al"))}${
    lin("Meta acumulada (t)","az",f=>cel(tvN(f.meta_ac)),cel(tvN(D.meta_ac)))}${
    lin("Meta do dia (t)","az",f=>cel(tvN(f.meta_dia)),cel(tvN(D.meta_dia)))}${
    lin("Eficiência","",f=>{const p=f.meta_ac?f.t/f.meta_ac:null;return cel(p==null?z:tvN(p*100,1)+"%",p>=1?"vd":p>=.7?"amr":"al");},cel(tvN(ef*100,1)+"%",ef>=1?"vd":ef>=.7?"amr":"al"))}${
    lin("Densidade (t)","",f=>cel(dn(f.dens),dc(f.dens)),cel(dn(dg),dc(dg)))}${
    lin("Viagens","",f=>cel(tvN(f.v)),cel(tvN(D.viagens)))}${
    lin("Raio médio (km)","pt",f=>cel(f.km==null?z:tvN(f.km)),cel(D.raio==null?z:tvN(D.raio)))}${
    lin("Fazenda","",f=>cel(f.faz==null?z:esc(String(f.faz))),cel(""))}</tbody></table>`;
  const K=[["Total do dia",tvN(D.total)+" t","#0b4a80"],["Projeção do dia",tvN(D.projecao)+" t",D.projecao>=D.meta_dia?"#1c8f4b":"#c62f3b"],["Média por hora",tvN(D.media,1)+" t","#6b3fa8"],["Densid. hora",uh==null?z:tvN(uh,1)+" t",uh==null?"#5b6b82":uh>=67?"#1c8f4b":"#c62f3b"],["No pátio",D.patio==null?z:tvN(D.patio),"#c25a00"],["No trajeto",D.trajeto==null?z:tvN(D.trajeto),"#0f7d8c"]];
  const graf=(val,cor,mx,txt,meta)=>`<div class="gh">${D.horas.map(x=>{const v=val(x),tem=x.h<=D.ultima;return `<div class="c">${tem?`<b>${txt(v)}</b>`:""}<i style="height:${tem?(Math.min(1,v/mx)*84).toFixed(1):0}%;background:${cor(v)}"></i><span>${hh(x.h)}</span></div>`;}).join("")}${meta||""}</div>`;
  const m1=Math.max(mh,...D.horas.map(x=>x.t))||1;
  return {h:`<div class="cx mo2" style="height:18.6em"><h2 class="vd">Moagem de cana${U?` das ${hh(U.h)}h às ${hh(U.h+1)}h`:""}${outro?" · "+mnDia(pl).slice(0,5):""}</h2>${tab}</div>
    <div class="kp">${K.map(k=>`<div style="background:${k[2]}"><span>${k[0]}</span><b>${k[1]}</b></div>`).join("")}</div>
    <div class="cx gc" style="flex-grow:1.35"><h2>Toneladas por hora</h2>${graf(x=>x.t,v=>v>=mh?"#1c8f4b":v>=mh*.7?"#f0a010":"#2f7fd6",m1,v=>tvN(v),mh?`<div class="mt" style="bottom:${(mh/m1*84).toFixed(1)}%"><b>meta ${tvN(mh,mh%1?1:0)} t/h</b></div>`:"")}</div>
    <div class="cx gc"><h2>Densidade por hora (t/viagem)</h2>${graf(x=>x.v?x.t/x.v:0,v=>v>=67?"#1c8f4b":"#e9730c",80,v=>v?tvN(v):"0")}</div>`,
    f:[["Cana: planilha salva às "+tvHora(pl)+(vel>54e5?" (há "+tvDur(vel)+")":""),vel>54e5||outro],...(c.erro?[["Cana: última leitura falhou às "+tvHora(c.erro_em),true]]:[])]};}
function tvRank(cp){const oc=cp==="oc",T=oc?"Motor ocioso":"RPM acima do limite",K=oc?"lj":"rx",M=TV.mn;if(!M){const m=TV.mnErro?"Não deu para carregar o monit: "+TV.mnErro:TV.d?"Nenhum monit importado.":"Carregando…";return {h:tvCx(T+" · colhedoras",m,K)+tvCx(T+" · transbordos",m,K),f:[]};}
  const vel=Date.now()-M.t1,hm=t=>{const d=new Date(t);return String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0");},lista=(tp,tit)=>{const L=M.L.filter(x=>x.tp===tp),A=L.filter(x=>x[cp]>0).sort((a,b)=>b[cp]/b.lig-a[cp]/a.lig).slice(0,5),mx=A.length?A[0][cp]/A[0].lig:1;
    return `<div class="cx"><h2 class="${K}">${T} · ${tit}</h2>${A.length?`<div class="rk">${A.map((x,i)=>{const p=x[cp]/x.lig,al=p>(oc?.1:x.med);return `<div class="r"><span class="p">${i+1}</span><span class="n"><b>${esc(x.k)}</b><small>F${x.fr??"—"}</small></span><u><i style="width:${Math.max(2,p/mx*100).toFixed(1)}%;background:${al?"#d5333f":"#1c8f4b"}"></i></u><span class="h">${mnHM(x[cp])}</span><span class="v ${al?"al":"vd"}">${mnPct(p)}</span></div>`;}).join("")}</div>`:tvVazio(L.length?"Nenhuma máquina "+(oc?"com motor ocioso.":"acima do limite."):"Sem leituras no monit.")}</div>`;};
  return {h:lista("Colhedora","colhedoras")+lista("Trator","transbordos"),
    f:[[`Monit: ${mnDia(M.t1).slice(0,5)}, das ${hm(M.t0)} às ${hm(M.t1)}`+(vel>72e5?" (há "+tvDur(vel)+")":""),vel>72e5],["% do motor ligado · vermelho: ocioso acima de 10%, RPM acima da média do tipo",false],...(M.baseErro?[["Frotas na BASE e na MAQNELSON podem estar incluídas",true]]:[])]};}
function tvMaquinas(){const T="Acompanhamento manutenção · corte, transbordo e transporte",P=TV.d&&TV.d.man,er=m=>({h:tvCx(T,m),f:[]});if(!P)return er(TV.dErro?"Sem conexão com o sistema: "+TV.dErro:"Carregando…");
  const M=(P.dados&&P.dados.maquinas)||[];if(!M.length)return er("A planilha de disponibilidade ainda não foi lida.");
  const at=Date.parse(P.lido_em),vel=Date.now()-at,frs=[...new Set(M.filter(m=>m.fr!=null).map(m=>m.fr))].sort((a,b)=>a-b),idade=m=>m.d?Date.now()-Date.parse(m.d):null;
  const ha=m=>{const t=idade(m);if(t==null)return "—";const h=Math.floor(Math.max(0,t)/36e5),mi=Math.floor(Math.max(0,t)%36e5/6e4);return h>=24?Math.floor(h/24)+"d "+h%24+"h":h+"h "+String(mi).padStart(2,"0");};
  const ct=(f,tp)=>{const L=M.filter(m=>(f==null||m.fr===f)&&(tp==null||m.t===tp)),ok=L.filter(m=>m.s==="OK").length;return {n:L.length,ok,pa:L.length-ok,p:L.length?ok/L.length:0};};
  const g=(n,tp)=>{const x=ct(null,tp);return `<div><div class="gw"><svg class="g" viewBox="0 0 100 57"><path d="M8 50A42 42 0 0 1 92 50" fill="none" stroke="#dfe5ee" stroke-width="15"/>${x.p?`<path d="M8 50A42 42 0 0 1 92 50" fill="none" stroke="${tvHex(x.p)}" stroke-width="15" pathLength="100" stroke-dasharray="${(x.p*100).toFixed(1)} 200"/>`:""}<path d="M77.5 30L89 21.6" stroke="#1b2a41" stroke-width="2.5"/></svg><b class="${tvCor(x.p)}">${tvN(x.p*100,1)}%</b></div><p>${n}<small>${x.ok} de ${x.n}</small><small>meta 80%</small></p></div>`;};
  const bl=(f,tp,n,ic)=>{const x=ct(f,tp);return `<div class="tp">${n}<i>${x.n}</i></div><div class="nn">${TV_IC[ic||tp]}<span><b class="vd">${x.n?x.ok:"—"}</b><small>rodando</small></span><span><b class="al">${x.n?x.pa:"—"}</b><small>parado</small></span></div><div class="br"><u style="${x.n?"":"background:#e3e8f0"}"><i style="width:${(x.p*100).toFixed(1)}%"></i></u><span class="${x.n?tvCor(x.p):""}">${x.n?tvN(x.p*100,1)+"%":"—"}</span></div>`;};
  const pdas=tp=>M.filter(m=>m.t===tp&&m.s!=="OK").sort((a,b)=>(a.fr||0)-(b.fr||0)||a.f-b.f),C=pdas("Colhedora"),B=pdas("Transbordo"),K=pdas("Canavieiro"),N=13;
  const tab=(L,fr)=>`<table><thead><tr><th>Frota</th>${fr?"<th>Frente</th>":""}<th></th><th>Tempo</th></tr></thead><tbody>${L.map(m=>`<tr><td><b>${m.f}</b></td>${fr?`<td>F-${m.fr}</td>`:""}<td><i class="bl" style="background:${(TV_ST[m.s]||TV_ST.MAN)[1]}"></i></td><td class="${idade(m)>432e5?"al":""}">${ha(m)}</td></tr>`).join("")}</tbody></table>`;
  const cx=(tp,n,L,max,fr)=>`<div class="cx"><h2 class="es">${TV_IC[tp]}${n}<em>${L.length>max?max+" de "+L.length:L.length}</em></h2>${L.length?`<div class="ls">${max>N&&L.length>8?(h=>tab(L.slice(0,h),fr)+tab(L.slice(h,max),fr))(Math.ceil(Math.min(L.length,max)/2)):tab(L.slice(0,N),fr)}</div>`:tvVazio("Nenhuma parada.")}</div>`;
  const ros=(L,n)=>{let a=0;const q=Object.keys(TV_ST).map(k=>[TV_ST[k][1],L.filter(m=>m.s===k).length]).filter(x=>x[1]),v=q.map(x=>{const i=a;a+=x[1]/L.length*100;return `${x[0]} ${i.toFixed(1)}% ${a.toFixed(1)}%`;});return `<div><span>${n}</span><div class="dn" style="background:${L.length?`conic-gradient(${v.join(",")})`:"#1c8f4b"}"><i><b>${L.length}</b></i></div></div>`;};
  const usados=Object.keys(TV_ST).filter(k=>[...C,...B,...K].some(m=>m.s===k)),os=M.filter(m=>m.os),cr=os.filter(m=>m.t!=="Reboque"&&idade(m)>432e5);
  return {h:`<div class="cx" style="flex:none"><h2>${T}</h2><div class="gz"><div><span class="os"><b>${os.length}</b>O.S.<br>abertas</span><span class="os al" title="sem reboques"><b>${cr.length}</b>críticas<br>+12 h</span></div>${g("Geral",null)}${g("Colhedoras","Colhedora")}${g("Transbordos","Transbordo")}${g("Canavieiros","Canavieiro")}</div></div>
    <div class="fr2"><div class="cx"><h2>Equipamentos por frente</h2><div class="fs" style="grid-template-columns:repeat(${frs.length},minmax(0,1fr))">${frs.map(f=>`<div><h3>FRENTE - ${f}</h3>${bl(f,"Colhedora","COLHEDORAS")}${bl(f,"Transbordo","TRANSBORDOS")}</div>`).join("")}</div></div>
    <div class="cx"><h2 class="am">Transporte</h2><div class="tr">${bl(null,"Canavieiro","CANAVIEIROS")}${bl(null,"Dedicado","DEDICADO - PÁTIO","Canavieiro")}${bl(null,"Reboque","REBOQUES")}</div></div></div>
    <div class="pr">${cx("Colhedora","Colhedoras",C,N,true)}${cx("Transbordo","Transbordos",B,N*2,true)}${cx("Canavieiro","Canavieiros",K,N,false)}<div class="cx"><h2 class="vm">Parados</h2><div class="ds">${ros(C,"Colhedoras")}${ros(B,"Transbordos")}${ros(K,"Canavieiros")}</div><div class="lg">${usados.map(k=>`<span><i class="bl" style="background:${TV_ST[k][1]}"></i> ${TV_ST[k][0]}</span>`).join("")}</div></div></div>`,
    f:[["Disponibilidade: lida às "+tvHora(at)+(vel>12e5?" (há "+tvDur(vel)+")":""),vel>12e5],...(P.erro?[["Disponibilidade: última leitura falhou às "+tvHora(P.erro_em),true]]:[]),...((P.dados.avisos||[]).map(a=>["Conferir a planilha: "+a,true]))]};}

/* ---------- início ---------- */'''
R('/* ---------- início ---------- */',JS)
open(p,'w').write(s)
