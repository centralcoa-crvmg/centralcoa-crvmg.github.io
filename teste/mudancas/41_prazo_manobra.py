"""Em avaliação (23/12/2026, pedido do usuário). Manobras: "que seja estipulado o tempo da manobra e quando der o prazo chegue um alerta".
- Lançar manobra pede o **tempo previsto** (30 min, 1h, 2h, 3h, 4h, 6h ou outro, em minutos); em Alterar dá para mudar.
- Na lista, a manobra mostra "há 1h10 de 2h"; passou do prazo, fica com a etiqueta vermelha "Atrasada 15 min" e vai para o alto da área Em manobra; a contagem do topo mostra as atrasadas.
- Alerta: quando a manobra vence, aparece um aviso no canto da tela (em qualquer aba da Central, com a página aberta), com som, e uma notificação do navegador se ela for permitida (pedida ao lançar a primeira manobra com prazo). Cada manobra avisa uma vez neste navegador; "Ver" abre as Manobras.
- Imagem A4, texto do WhatsApp, planilha do quadro e histórico mostram prazo e atraso.
Banco: coluna prazo_min em manob_manobras (supabase/manobras_apontamentos.sql)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
# utilidades de prazo
R('const mbObra=m=>','''const mbPrz=m=>m&&m.prazo_min&&!m.encerrada_em?(Date.now()-new Date(m.saida))/6e4-m.prazo_min:null,mbAtr=m=>{const x=mbPrz(m);return x!=null&&x>=0;},mbPrzTx=m=>m.prazo_min?fmtDur(m.prazo_min):"";
const mbObra=m=>''')
# lista: atrasadas primeiro na área Em manobra
R('man=T.flatMap(t=>mbDoTipo(t).filter(f=>mbSt(f)==="man")).sort((a,b)=>new Date(mbAberta(a).saida)-new Date(mbAberta(b).saida));',
  'man=T.flatMap(t=>mbDoTipo(t).filter(f=>mbSt(f)==="man")).sort((a,b)=>(mbAtr(mbAberta(b))-mbAtr(mbAberta(a)))||new Date(mbAberta(a).saida)-new Date(mbAberta(b).saida));')
R('''      const tx=st==="man"?`<strong>${esc(x.ob)}</strong> ${x.de?esc(x.de)+" ":""}→ ${esc(x.para)} · há ${mbHa(m.saida)}`''',
  '''      const at=st==="man"&&mbAtr(m),tx=st==="man"?`<strong>${esc(x.ob)}</strong> ${x.de?esc(x.de)+" ":""}→ ${esc(x.para)} · há ${mbHa(m.saida)}${m.prazo_min?` de ${mbPrzTx(m)}`:""}`''')
R('''${t==="manobra"?`<span class="mb-tp">${MB_S[mbSec(f)]}</span>`:st==="man"?`<span class="mb-tp mb-tpm">Em manobra</span>`:""}<span class="t">${tx}</span>''','''${t==="manobra"?`<span class="mb-tp">${MB_S[mbSec(f)]}</span>`:st==="man"&&!at?`<span class="mb-tp mb-tpm">Em manobra</span>`:""}${at?`<span class="mb-tp mb-tpa">Atrasada ${fmtDur(mbPrz(m))}</span>`:""}<span class="t">${tx}</span>''')
R('''return `<div class="mb-r mb-${st}" title="${esc(tip)}">''','''return `<div class="mb-r mb-${st}${at?" mb-atr":""}" title="${esc(tip)}">''')
R('#v-manobras .mb-tp.mb-tpm{','#v-manobras .mb-tp.mb-tpa{color:#fff;background:var(--late);border-color:var(--late)}#v-manobras .mb-atr{box-shadow:inset 3px 0 0 var(--late)}#v-manobras .mb-tp.mb-tpm{')
R('''<span class="mb-kh">${h} ${h===1?"manobra encerrada hoje":"manobras encerradas hoje"}</span>''','''${(()=>{const a=todas.filter(f=>mbSt(f)==="man"&&mbAtr(mbAberta(f))).length;return a?`<span style="color:var(--late);font-weight:700"><i class="mb-pt" style="background:var(--late)"></i><b style="color:var(--late)">${a}</b> ${a===1?"manobra atrasada":"manobras atrasadas"}</span>`:"";})()}<span class="mb-kh">${h} ${h===1?"manobra encerrada hoje":"manobras encerradas hoje"}</span>''')
R('''inf:[m.motorista?"Motorista "+m.motorista:"",(m.motorista?"desde ":"Desde ")+mbQd(m.saida)+", há "+mbHa(m.saida)].filter(Boolean).join(" · ")''','''inf:[m.motorista?"Motorista "+m.motorista:"",(m.motorista?"desde ":"Desde ")+mbQd(m.saida)+", há "+mbHa(m.saida),m.prazo_min?"prazo "+mbPrzTx(m)+(mbAtr(m)?", atrasada "+fmtDur(mbPrz(m)):""):""].filter(Boolean).join(" · ")''')
# formulário
R('''${mbCampo("quando","Saída",v.quando,'type="datetime-local"')}${mbCampo("pedido_por","Quem pediu (opcional)",v.pedido_por)}''','''${mbCampo("quando","Saída",v.quando,'type="datetime-local"')}${mbCampo("prazo_min","Tempo previsto, em minutos",v.prazo_min,'type="number" min="5" max="2880" step="5" inputmode="numeric" placeholder="Ex.: 90"')}${mbCampo("pedido_por","Quem pediu (opcional)",v.pedido_por)}''')
R('''    <div class="mb-cp">${mbCampo("carga",outro?''','''    <div><div class="mb-lb">Tempo previsto da manobra</div>${mbChips("prazo",[[30,"30 min"],[60,"1h"],[120,"2h"],[180,"3h"],[240,"4h"],[360,"6h"]],v.prazo_min)}</div>
    <div class="mb-cp">${mbCampo("carga",outro?''')
R('if(d.mbch==="atividade")F.v.atividade=d.val;','if(d.mbch==="atividade")F.v.atividade=d.val;if(d.mbch==="prazo")F.v.prazo_min=d.val;')
R('''if(!(v.destino||"").trim()){setMsg("#mbMsg","Informe o destino.",true);return;}}''','''if(!(v.destino||"").trim()){setMsg("#mbMsg","Informe o destino.",true);return;}
      const pz=+v.prazo_min;if(F.k==="lancar"&&!pz){setMsg("#mbMsg","Informe o tempo previsto da manobra.",true);return;}if(v.prazo_min&&!(pz>=5&&pz<=2880)){setMsg("#mbMsg","O tempo previsto vai de 5 minutos a 48 horas.",true);return;}
      if(pz&&F.k==="lancar")mbPedeNotif();}''')
R('''pedido_por:m.pedido_por,obs:m.obs,quando:toLocalInput(new Date(m.saida))}};mbForm();mbVai();}''','''pedido_por:m.pedido_por,obs:m.obs,prazo_min:m.prazo_min||"",quando:toLocalInput(new Date(m.saida))}};mbForm();mbVai();}''')
# exportar
R('''${m.motorista?" · "+m.motorista:""} · há ${mbHa(m.saida)}`;''','''${m.motorista?" · "+m.motorista:""} · há ${mbHa(m.saida)}${m.prazo_min?` de ${mbPrzTx(m)}`:""}${mbAtr(m)?` · ⏰ *atrasada ${fmtDur(mbPrz(m))}*`:""}`;''')
R('''+(m.motorista?" · "+m.motorista:"")+" · há "+mbHa(m.saida);''','''+(m.motorista?" · "+m.motorista:"")+" · há "+mbHa(m.saida)+(m.prazo_min?" de "+mbPrzTx(m):"")+(mbAtr(m)?" · ATRASADA "+fmtDur(mbPrz(m)):"");''')
R('''"Quem pediu","Observação"]];''','''"Quem pediu","Observação","Tempo previsto","Atraso"]];''')
R('''st==="man"?m.pedido_por:"",st==="man"?m.obs:f.obs]);''','''st==="man"?m.pedido_por:"",st==="man"?m.obs:f.obs,st==="man"&&m.prazo_min?mbPrzTx(m):"",st==="man"&&mbAtr(m)?fmtDur(mbPrz(m)):""]);''')
# histórico: prazo na duração
R('''<td>${fmtDur((new Date(m.encerrada_em||Date.now())-new Date(m.saida))/6e4)}</td><td style="text-align:right">''','''<td>${(()=>{const d=(new Date(m.encerrada_em||Date.now())-new Date(m.saida))/6e4;return fmtDur(d)+(m.prazo_min?`<br><span class="note"${d>m.prazo_min?' style="color:var(--late)"':""}>prazo ${mbPrzTx(m)}${d>m.prazo_min?", passou "+fmtDur(d-m.prazo_min):""}</span>`:"");})()}</td><td style="text-align:right">''')
R('''"Duração (min)","Pedido por"''','''"Duração (min)","Tempo previsto (min)","Pedido por"''')
R('''m.encerrada_em?Math.round((new Date(m.encerrada_em)-new Date(m.saida))/6e4):"",m.pedido_por''','''m.encerrada_em?Math.round((new Date(m.encerrada_em)-new Date(m.saida))/6e4):"",m.prazo_min||"",m.pedido_por''')
R('''a.fim?Math.round((new Date(a.fim)-new Date(a.inicio))/6e4):"","",a.motivo''','''a.fim?Math.round((new Date(a.fim)-new Date(a.inicio))/6e4):"","","",a.motivo''')
# alerta
R("/* exportar o quadro: imagem, planilha e texto */",r'''/* alerta de prazo vencido: aviso na tela, som e notificação do navegador; cada manobra avisa uma vez neste navegador */
const mbAvisadas=(()=>{try{return new Set(JSON.parse(localStorage.getItem("mbAvisadas_"+OC_AMBIENTE)||"[]"));}catch(e){return new Set();}})();
function mbPedeNotif(){try{if("Notification"in window&&Notification.permission==="default")Notification.requestPermission();}catch(e){}}
function mbSom(){try{const a=new(window.AudioContext||window.webkitAudioContext)();[0,.35,.7].forEach(t=>{const o=a.createOscillator(),g=a.createGain();o.frequency.value=880;o.connect(g);g.connect(a.destination);g.gain.setValueAtTime(.0001,a.currentTime+t);g.gain.exponentialRampToValueAtTime(.3,a.currentTime+t+.02);g.gain.exponentialRampToValueAtTime(.0001,a.currentTime+t+.25);o.start(a.currentTime+t);o.stop(a.currentTime+t+.3);});}catch(e){}}
function mbAlertas(){if(!MB.ok||!perfil)return;const novas=MB.manobras.filter(m=>mbAtr(m)&&!mbAvisadas.has(m.id));if(!novas.length)return;
  novas.forEach(m=>mbAvisadas.add(m.id));try{localStorage.setItem("mbAvisadas_"+OC_AMBIENTE,JSON.stringify([...mbAvisadas].slice(-300)));}catch(e){}
  const box=$("#mbAlertas")||(()=>{const d=document.createElement("div");d.id="mbAlertas";d.setAttribute("role","alert");d.setAttribute("aria-live","assertive");document.body.appendChild(d);return d;})();
  novas.forEach(m=>{const f=byId(MB.frotas,m.frota_id);if(!f)return;const t=`${MB_S[mbSec(f)]} ${f.numero}: prazo da manobra vencido`,c=`${mbObra(m)}${m.destino?" → "+m.destino:""} · prazo ${mbPrzTx(m)}, saiu ${mbQd(m.saida)}`;
    const el=document.createElement("div");el.className="mb-al";el.innerHTML=`<b>⏰ ${esc(t)}</b><span>${esc(c)}</span><div><button class="btn small" type="button" data-mbal="ver">Ver</button><button class="btn small ghost" type="button" data-mbal="ok">Ok</button></div>`;box.appendChild(el);
    try{if("Notification"in window&&Notification.permission==="granted"){const n=new Notification(t,{body:c,tag:"manob-"+m.id,requireInteraction:true});n.onclick=()=>{window.focus();const b=document.querySelector("#tabManob");if(b)b.click();n.close();};}}catch(e){}});
  mbSom();}
document.addEventListener("click",e=>{const b=e.target.closest("[data-mbal]");if(!b)return;const el=b.closest(".mb-al");if(b.dataset.mbal==="ver"){const t=document.querySelector("#tabManob");if(t)t.click();}el.remove();});
setInterval(()=>{if(!perfil||document.hidden&&!("Notification"in window&&Notification.permission==="granted"))return;if($("#v-manobras").hidden&&!MB.salvando)mbCarregar();else mbAlertas();},60000);
/* exportar o quadro: imagem, planilha e texto */''')
R('MB.apontamentos=r.apontamentos||[];','MB.apontamentos=r.apontamentos||[];setTimeout(mbAlertas,0);')
R("</style>\n</head>","#mbAlertas{position:fixed;right:18px;bottom:18px;z-index:9999;display:grid;gap:10px;max-width:min(420px,calc(100vw - 36px))}#mbAlertas .mb-al{background:#fff;color:#12283f;border-left:6px solid #c23a3a;border-radius:10px;padding:12px 14px;box-shadow:0 12px 34px rgba(0,0,0,.4);display:grid;gap:4px;font-size:14px}#mbAlertas .mb-al b{color:#a32020;font-size:15px}#mbAlertas .mb-al div{display:flex;gap:8px;margin-top:6px}\n</style>\n</head>")
open(p,"w").write(s)
