"""Mudança: botões "Gerar imagem" e "Gerar texto" na aba Monit (RPM), com resumo e frotas acima da média/limite."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R('''    <div id="mnRes" hidden>''','''    <div id="mnRes" hidden>
      <div class="actions" style="margin:2px 0 10px"><button class="btn" type="button" id="mnBtnImg">Gerar imagem (WhatsApp)</button><button class="btn ghost" type="button" id="mnBtnTxt">Gerar texto (WhatsApp)</button>
        <label style="flex:0 1 auto;flex-direction:row;align-items:center;gap:6px">Relatório: excesso de RPM acima de<input type="number" id="mnRelExc" min="1" max="100" step="1" value="20" style="width:70px;padding:6px 8px">% do tempo</label></div>
      <div class="actions" id="mnRelFrentes" style="margin:-4px 0 12px;gap:14px"></div>''')
R('''  <div class="ov" id="mnOv" hidden>''','''  <div class="ov" id="mnRelOv" hidden><div class="ovbox" role="dialog" aria-modal="true" aria-labelledby="mnRelTit" style="width:min(760px,100%)">
    <h2 id="mnRelTit">Relatório Monit (RPM)</h2>
    <p class="hint" id="mnRelHint">Por frente, com os filtros escolhidos na tela. Envie no grupo do WhatsApp.</p>
    <span class="msg" id="mnRelMsg" role="status"></span>
    <img id="mnRelImg" alt="Prévia do relatório Monit" hidden style="width:100%;border:1px solid var(--line);border-radius:8px;background:#fff">
    <div class="actions"><button class="btn" type="button" id="mnRelShare" hidden>Compartilhar (WhatsApp)</button><button class="btn" type="button" id="mnRelBaixar">Baixar imagem</button><button class="btn ghost" type="button" id="mnRelFechar">Fechar</button></div>
  </div></div>
  <div class="ov" id="mnTxtOv" hidden><div class="ovbox" role="dialog" aria-modal="true" aria-labelledby="mnTxtTit">
    <h2 id="mnTxtTit">Relatório Monit em texto</h2>
    <p class="hint">Dá para ajustar o texto aqui antes de copiar.</p>
    <textarea id="mnTxt" spellcheck="false" style="font-family:var(--mono);font-size:13px;min-height:340px"></textarea>
    <div class="actions"><button class="btn" type="button" id="mnTxtCopiar">Copiar</button><a class="btn ghost" id="mnTxtWa" target="_blank" rel="noopener" style="text-decoration:none">Abrir no WhatsApp</a><button class="btn ghost" type="button" id="mnTxtFechar">Fechar</button><span class="msg" id="mnTxtMsg" role="status"></span></div>
  </div></div>
  <div class="ov" id="mnOv" hidden>''')
R('''function mnCalc(o){o=o||{};const LIMS=mnLims(),fr=$("#mnFrente").value,''','''function mnCalc(o){o=o||{};const LIMS=mnLims(),fr=o.fr??$("#mnFrente").value,''')
R('''const R=MN.rows.filter(r=>mnEhFrente(r.g)&&(!fr||r.g===fr)&&''','''const R=MN.rows.filter(r=>mnEhFrente(r.g)&&(o.frs&&!o.fr?o.frs.has(r.g):(!fr||r.g===fr))&&''')
R('''if(ds.length){$("#mnDe").value=String(ds[0][0]);$("#mnAte").value=String(ds[ds.length-1][0]);}}''','''if(ds.length){$("#mnDe").value=String(ds[0][0]);$("#mnAte").value=String(ds[ds.length-1][0]);}if(typeof mnRelFrentesUI==="function")mnRelFrentesUI();}''')
JS=r'''
/* ===== Relatório da aba Monit (imagem e texto para o WhatsApp), por frente ===== */
const mnRelExc=()=>{const v=+$("#mnRelExc").value;return (v>0?v:20)/100;};
try{const v=localStorage.getItem("molh_monit_relexc");if(v)$("#mnRelExc").value=v;}catch(e){}
$("#mnRelExc").addEventListener("input",()=>{try{localStorage.setItem("molh_monit_relexc",$("#mnRelExc").value);}catch(e){}});
const MN_REL_FRENTES_PADRAO=[1,2,3];
const mnFrNum=g=>{const m=String(g).match(/(\d+)/);return m?+m[1]:null;};
function mnRelFrentesUI(){const gs=[...new Set(MN.rows.filter(r=>mnEhFrente(r.g)).map(r=>r.g))].sort((x,y)=>x.localeCompare(y,"pt",{numeric:true}));
  let salvo=null;try{salvo=JSON.parse(localStorage.getItem("molh_monit_relfrentes")||"null");}catch(e){}
  const marcado=g=>Array.isArray(salvo)?salvo.includes(mnFrNum(g)):MN_REL_FRENTES_PADRAO.includes(mnFrNum(g));
  $("#mnRelFrentes").innerHTML=`<span class="hint" style="margin:0">Frentes no relatório:</span>`+gs.map(g=>`<label class="chk" style="flex:0 0 auto"><input type="checkbox" data-mnrelfr="${esc(g)}"${marcado(g)?" checked":""}>${esc(g.trim().replace(/^frente/i,"Frente"))}</label>`).join("");
  document.querySelectorAll("[data-mnrelfr]").forEach(i=>i.addEventListener("change",()=>{try{localStorage.setItem("molh_monit_relfrentes",JSON.stringify([...document.querySelectorAll("[data-mnrelfr]:checked")].map(x=>mnFrNum(x.dataset.mnrelfr))));}catch(e){}}));}
const mnRelFrentesSel=()=>[...document.querySelectorAll("[data-mnrelfr]:checked")].map(x=>x.dataset.mnrelfr);
function mnRelDados(){mnCalc();const JA=mnJanelaAnterior?mnJanelaAnterior():null;
  const minAuto=$("#mnMin").value==="",minH=minAuto?mnMinAuto():(+$("#mnMin").value||0)*3600,b=$("#mnBusca").value.trim().toLowerCase();
  const excL=mnRelExc(),ocl=(+$("#mnOc").value||10)/100,frSel=$("#mnFrente").value,tp=$("#mnTipo").value;
  const frentes=frSel?[frSel]:mnRelFrentesSel().sort((x,y)=>x.localeCompare(y,"pt",{numeric:true}));
  if(!frentes.length)throw new Error("Marque pelo menos uma frente em \"Frentes no relatório\".");
  const frs=new Set(frentes),R=mnCalc({frs,so:true});
  const PV=JA?Object.assign(mnCalc({frs,hi:JA.hi,hf:JA.hf,viraDe:JA.viraDe,so:true}),{txt:JA.txt}):null;
  const todos=new Set(),comExc=new Set(),comOc=new Set(),tiposVistos=new Set();
  const F=frentes.map(fr=>{const C=mnCalc({fr,so:true}),P=JA?mnCalc({fr,hi:JA.hi,hf:JA.hf,viraDe:JA.viraDe,so:true}):null;
    const eqs=[...C.EQ.entries()].filter(([k,e])=>e.lig>0&&e.lig>=minH&&(!b||k.toLowerCase().includes(b)||(e.ops||[]).some(o=>o.oper.toLowerCase().includes(b))));
    const it=([k,e])=>{const pv=P?P.EQ.get(k):null;return {eq:k,tipo:mnTipoTxt(e.tipo),lig:e.lig,exc:e.exc,p:e.exc/e.lig,max:e.max,oc:e.oc,po:e.oc/e.lig,par:e.par,ant:P?(pv&&pv.lig?pv.exc:null):undefined};};
    eqs.forEach(([k,e])=>{todos.add(k);tiposVistos.add(e.tipo);});
    const rpm=eqs.filter(([,e])=>e.exc/e.lig>excL).sort((x,y)=>y[1].exc/y[1].lig-x[1].exc/x[1].lig).map(it);
    const oc=eqs.filter(([,e])=>e.oc/e.lig>ocl).sort((x,y)=>y[1].oc/y[1].lig-x[1].oc/x[1].lig).map(it);
    rpm.forEach(x=>comExc.add(x.eq));oc.forEach(x=>comOc.add(x.eq));
    return {fr,nome:fr.trim().toUpperCase(),tot:C.tot,ant:P?P.tot.exc:undefined,rpm,oc,n:eqs.length};}).filter(f=>f.tot.lig>0);
  const de=$("#mnDe").selectedOptions[0]?.textContent,ate=$("#mnAte").selectedOptions[0]?.textContent,hi=$("#mnHi").value||"00:00",hf=$("#mnHf").value||"23:59";
  return {R,PV,F,excL,ocl,varios:tiposVistos.size>1,nTodos:todos.size,nExc:comExc.size,nOc:comOc.size,
    periodo:de===ate?de:de+" a "+ate,horario:(hi==="00:00"&&hf==="23:59")?"dia todo":"das "+hi+" às "+hf,
    filtro:[tp?mnLimTxt(tp):"Todos os equipamentos",(frentes.length>1?"Frentes ":"Frente ")+frentes.map(g=>mnFrNum(g)??g).join(", ").replace(/, ([^,]*)$/," e $1")].join(" · "),
    tipos:R.tipos.map(t=>mnTipoTxt(t)+" "+mnNum(mnLims()[t]||2000)).join(" · ")};}
const mnVar=(a,b)=>{const d=Math.round(a/60)-Math.round(b/60);return (d===0?"= ":d>0?"▲ ":"▼ ")+mnHM(Math.abs(d)*60);};
const mnP=(a,b)=>mnPct(b?a/b:0);
const mnPL=v=>(Math.round(v*1000)/10).toLocaleString("pt-BR")+"%";
function mnRelTexto(){const D=mnRelDados(),T=D.R.tot,L=[];
  L.push("*MONIT · RPM E MOTOR OCIOSO*","Período: "+D.periodo+" · "+D.horario,D.filtro,"Limite de RPM: "+D.tipos,
    "Excesso de RPM: acima de "+mnPL(D.excL)+" do tempo · Motor ocioso: acima de "+mnPL(D.ocl),"");
  L.push("*GERAL*","Motor ligado: "+mnHM(T.lig)+" h","Acima do limite: "+mnHM(T.exc)+" h ("+mnP(T.exc,T.lig)+")");
  if(D.PV)L.push("Antes ("+D.PV.txt+"): "+mnHM(D.PV.tot.exc)+" h · "+mnVar(T.exc,D.PV.tot.exc));
  L.push("Motor ocioso: "+mnHM(T.oc)+" h ("+mnP(T.oc,T.lig)+")","Frotas com excesso de RPM: "+D.nExc+" de "+D.nTodos+" · com motor ocioso alto: "+D.nOc);
  if(!D.F.length)L.push("","Sem motor ligado com esses filtros.");
  const tp=x=>D.varios?" ("+x.tipo+")":"";
  D.F.forEach(f=>{L.push("","*"+f.nome+"*","Motor ligado "+mnHM(f.tot.lig)+" h · ocioso "+mnHM(f.tot.oc)+" h ("+mnP(f.tot.oc,f.tot.lig)+")",
      "Acima do limite "+mnHM(f.tot.exc)+" h ("+mnP(f.tot.exc,f.tot.lig)+")"+(f.ant===undefined?"":" · antes "+mnHM(f.ant)+" "+mnVar(f.tot.exc,f.ant)));
    if(!f.n){L.push("Sem frota com motor ligado suficiente nesse período.");return;}
    L.push("_Excesso de RPM, acima de "+mnPL(D.excL)+" do tempo:_");
    if(!f.rpm.length)L.push("Nenhuma frota.");
    f.rpm.forEach(x=>L.push("• "+x.eq+tp(x)+" — "+mnHM(x.exc)+" acima ("+mnPct(x.p)+")"+(x.ant===undefined?"":x.ant===null?" · antes: sem dados":" · antes "+mnHM(x.ant)+" "+mnVar(x.exc,x.ant))));
    L.push("_Motor ocioso, acima de "+mnPL(D.ocl)+":_");
    if(!f.oc.length)L.push("Nenhuma frota.");
    f.oc.forEach(x=>L.push("• "+x.eq+tp(x)+" — "+mnHM(x.oc)+" ocioso ("+mnPct(x.po)+") de "+mnHM(x.lig)+" ligado"));});
  return L.join("\n");}
async function mnRelImagem(){
  await loadScript("https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js");
  const D=mnRelDados(),T=D.R.tot,now=new Date(),dataHora=pad(now.getDate())+"/"+pad(now.getMonth()+1)+"/"+now.getFullYear()+" "+fmtHM(now);
  const NAVY=[22,38,61],BAR=[34,55,140],INK=[20,32,48],MUTED=[90,106,128],LINE=[214,222,232],RED=[194,58,58],GREEN=[31,138,76],ORANGE=[196,110,20];
  const txt=s=>String(s).replace(/▲/g,"+").replace(/▼/g,"-").replace(/—/g,"-");
  const desenhar=PH=>{const doc=novoDoc(210,PH),PW=doc.internal.pageSize.getWidth(),M=10,LW=PW-2*M;let y=0;
    doc.setFillColor(...NAVY);doc.rect(0,0,PW,20,"F");doc.setTextColor(255);doc.setFont("helvetica","bold");doc.setFontSize(14);doc.text("Central COA · Monit: RPM e motor ocioso por frente",M,9.5);
    doc.setFont("helvetica","normal");doc.setFontSize(8.5);doc.text(txt(D.periodo+" · "+D.horario+" · "+D.filtro),M,15.5);
    doc.setFontSize(7.5);doc.text("Gerado em "+dataHora,PW-M,9.5,{align:"right"});
    y=26;doc.setTextColor(...MUTED);doc.setFontSize(8);doc.text("Limite de RPM: "+D.tipos+" · excesso de RPM: acima de "+mnPL(D.excL)+" do tempo · motor ocioso: acima de "+mnPL(D.ocl),M,y);
    // cartões gerais
    y+=4;const cards=[["Motor ligado",mnHM(T.lig)+" h","",INK],["Acima do limite",mnHM(T.exc)+" h",mnP(T.exc,T.lig)+" do tempo",RED]];
    if(D.PV)cards.push(["Antes ("+D.PV.txt+")",mnHM(D.PV.tot.exc)+" h",txt(mnVar(T.exc,D.PV.tot.exc))+" agora",INK]);
    cards.push(["Motor ocioso",mnHM(T.oc)+" h",mnP(T.oc,T.lig),INK],["Frotas > "+mnPL(D.excL)+" RPM",String(D.nExc),"de "+D.nTodos+" frotas",RED],["Frotas > "+mnPL(D.ocl)+" ocioso",String(D.nOc),"de "+D.nTodos+" frotas",ORANGE]);
    const G=3,cw=(LW-G*(cards.length-1))/cards.length;cards.forEach((c,i)=>{const x=M+i*(cw+G);doc.setDrawColor(...LINE);doc.setFillColor(255,255,255);doc.roundedRect(x,y,cw,19,2,2,"FD");
      doc.setTextColor(...MUTED);doc.setFont("helvetica","normal");doc.setFontSize(6.3);doc.text(c[0].toUpperCase(),x+2.5,y+5);doc.setTextColor(...c[3]);doc.setFont("helvetica","bold");doc.setFontSize(12);doc.text(c[1],x+2.5,y+12);
      doc.setFont("helvetica","normal");doc.setFontSize(7);const v=c[2],ehVar=c[0].startsWith("Antes");doc.setTextColor(...(ehVar&&v.startsWith("+")?RED:ehVar&&v.startsWith("-")?GREEN:MUTED));doc.text(v,x+2.5,y+16.5);});
    y+=25;
    const tabela=(cols,linhas,vazio)=>{const tot=cols.reduce((a,c)=>a+c[1],0),k=LW/tot;let x=M;
      if(!linhas.length){doc.setFont("helvetica","normal");doc.setFontSize(8);doc.setTextColor(...MUTED);doc.text(vazio,M+1.5,y+3.5);y+=7;return;}
      doc.setFillColor(236,241,249);doc.rect(M,y,LW,5.5,"F");doc.setFontSize(6.3);doc.setTextColor(...MUTED);doc.setFont("helvetica","bold");
      cols.forEach(c=>{doc.text(c[0].toUpperCase(),x+1.5,y+3.8);x+=c[1]*k;});y+=5.5;
      linhas.forEach((r,i)=>{if(i%2){doc.setFillColor(247,249,252);doc.rect(M,y,LW,6,"F");}x=M;
        cols.forEach(c=>{const [v,cor,neg]=c[2](r);doc.setFont("helvetica",neg?"bold":"normal");doc.setFontSize(8);doc.setTextColor(...(cor||INK));doc.text(txt(v),x+1.5,y+4.2);x+=c[1]*k;});
        doc.setDrawColor(...LINE);doc.line(M,y+6,PW-M,y+6);y+=6;});
      y+=3;};
    const cTipo=D.varios?[["Tipo",20,r=>[r.tipo]]]:[];
    const colsRpm=[["Frota",18,r=>[r.eq,INK,true]],...cTipo,["Motor ligado",20,r=>[mnHM(r.lig)]],["Acima do limite",22,r=>[mnHM(r.exc)]],["% do tempo",18,r=>[mnPct(r.p),RED,true]],["RPM máx.",16,r=>[mnNum(r.max)]],
      ...(D.PV?[["Antes",16,r=>[r.ant===null?"—":mnHM(r.ant),MUTED]],["Variação",18,r=>{if(r.ant===null)return ["sem dados",MUTED];const v=txt(mnVar(r.exc,r.ant));return [v,v.startsWith("+")?RED:v.startsWith("-")?GREEN:MUTED,true];}]]:[])];
    const colsOc=[["Frota",18,r=>[r.eq,INK,true]],...cTipo,["Motor ligado",20,r=>[mnHM(r.lig)]],["Motor ocioso",22,r=>[mnHM(r.oc)]],["% ocioso",18,r=>[mnPct(r.po),ORANGE,true]],["Paradas",16,r=>[String(r.par||0)]],...(D.PV?[["",34,r=>[""]]]:[])];
    if(!D.F.length){doc.setFontSize(9);doc.setTextColor(...MUTED);doc.text("Sem motor ligado com esses filtros.",M,y+4);y+=10;}
    D.F.forEach(f=>{doc.setFillColor(...BAR);doc.roundedRect(M,y,LW,9,1.5,1.5,"F");doc.setTextColor(255);doc.setFont("helvetica","bold");doc.setFontSize(10.5);doc.text(f.nome,M+3,y+6.1);
      doc.setFont("helvetica","normal");doc.setFontSize(7.3);
      doc.text(txt("Motor ligado "+mnHM(f.tot.lig)+" h · acima do limite "+mnHM(f.tot.exc)+" h ("+mnP(f.tot.exc,f.tot.lig)+")"+(f.ant===undefined?"":" · antes "+mnHM(f.ant)+" "+mnVar(f.tot.exc,f.ant))+" · ocioso "+mnHM(f.tot.oc)+" h ("+mnP(f.tot.oc,f.tot.lig)+")"),PW-M-3,y+6,{align:"right"});
      y+=13;
      if(!f.n){doc.setFont("helvetica","normal");doc.setFontSize(8);doc.setTextColor(...MUTED);doc.text("Sem frota com motor ligado suficiente nesse período.",M+1.5,y+1);y+=9;return;}
      doc.setFont("helvetica","bold");doc.setFontSize(8.3);doc.setTextColor(...RED);doc.text("EXCESSO DE RPM · acima de "+mnPL(D.excL)+" do tempo ("+f.rpm.length+" de "+f.n+")",M,y);y+=2;
      tabela(colsRpm,f.rpm,"Nenhuma frota acima de "+mnPL(D.excL)+".");
      doc.setFont("helvetica","bold");doc.setFontSize(8.3);doc.setTextColor(...ORANGE);doc.text("MOTOR OCIOSO · acima de "+mnPL(D.ocl)+" ("+f.oc.length+" de "+f.n+")",M,y+1);y+=3;
      tabela(colsOc,f.oc,"Nenhuma frota acima de "+mnPL(D.ocl)+".");
      y+=3;});
    const fim=y+8;doc.setFont("helvetica","normal");doc.setFontSize(7);doc.setTextColor(120);doc.text("Desenvolvido por João Vitor - CRV",M,PH-5);doc.text("Central COA · "+dataHora,PW-M,PH-5,{align:"right"});
    return {doc,fim};};
  const {doc}=desenhar(Math.max(120,Math.ceil(desenhar(5000).fim)+4));
  return {blob:await pdfParaPng(doc,1600),nome:"monit-rpm-frentes_"+carimbo(now)+".png"};}
let mnRelImgArq=null;
const mnRelHint=()=>{$("#mnRelHint").textContent="Por frente: frotas com excesso de RPM acima de "+mnPL(mnRelExc())+" do tempo e com motor ocioso acima de "+mnPL((+$("#mnOc").value||10)/100)+", com os filtros da tela. Envie no grupo do WhatsApp.";};
$("#mnBtnImg").addEventListener("click",async()=>{mnRelHint();$("#mnRelOv").hidden=false;setMsg("#mnRelMsg","Gerando imagem…");$("#mnRelImg").hidden=true;["#mnRelBaixar","#mnRelShare"].forEach(id=>$(id).disabled=true);
  try{mnRelImgArq=await mnRelImagem();if($("#mnRelImg").src)URL.revokeObjectURL($("#mnRelImg").src);$("#mnRelImg").src=URL.createObjectURL(mnRelImgArq.blob);$("#mnRelImg").hidden=false;setMsg("#mnRelMsg","");
    $("#mnRelBaixar").disabled=false;const arq=new File([mnRelImgArq.blob],mnRelImgArq.nome,{type:"image/png"});const pode=!!(navigator.canShare&&navigator.canShare({files:[arq]}));$("#mnRelShare").hidden=!pode;$("#mnRelShare").disabled=!pode;}
  catch(e){setMsg("#mnRelMsg","Não foi possível gerar a imagem. "+msgErr(e),true);}});
$("#mnRelBaixar").addEventListener("click",()=>{if(mnRelImgArq)baixarArquivo(mnRelImgArq.blob,mnRelImgArq.nome);});
$("#mnRelShare").addEventListener("click",async()=>{if(!mnRelImgArq)return;try{await navigator.share({files:[new File([mnRelImgArq.blob],mnRelImgArq.nome,{type:"image/png"})],title:"Monit RPM"});}catch(e){}});
$("#mnRelFechar").addEventListener("click",()=>{$("#mnRelOv").hidden=true;});
$("#mnRelOv").addEventListener("click",e=>{if(e.target.id==="mnRelOv")$("#mnRelOv").hidden=true;});
$("#mnBtnTxt").addEventListener("click",()=>{let t="",erro="";try{t=mnRelTexto();}catch(e){erro=msgErr(e);}$("#mnTxt").value=t;$("#mnTxtWa").href="https://wa.me/?text="+encodeURIComponent(t);setMsg("#mnTxtMsg",erro,!!erro);$("#mnTxtOv").hidden=false;});
$("#mnTxt").addEventListener("input",()=>{$("#mnTxtWa").href="https://wa.me/?text="+encodeURIComponent($("#mnTxt").value);});
$("#mnTxtCopiar").addEventListener("click",async()=>{const t=$("#mnTxt").value;try{await navigator.clipboard.writeText(t);setMsg("#mnTxtMsg","Texto copiado.");}
  catch(e){$("#mnTxt").select();try{document.execCommand("copy");setMsg("#mnTxtMsg","Texto copiado.");}catch(x){setMsg("#mnTxtMsg","Não foi possível copiar.",true);}}});
$("#mnTxtFechar").addEventListener("click",()=>{$("#mnTxtOv").hidden=true;});
$("#mnTxtOv").addEventListener("click",e=>{if(e.target.id==="mnTxtOv")$("#mnTxtOv").hidden=true;});
'''
R('''function allowed(){''',JS+'''function allowed(){''')
R('''if(e.key==="Escape"){if(!$("#mnOv").hidden){$("#mnOv").hidden=true;return;}''','''if(e.key==="Escape"){if(!$("#mnRelOv").hidden){$("#mnRelOv").hidden=true;return;}if(!$("#mnTxtOv").hidden){$("#mnTxtOv").hidden=true;return;}if(!$("#mnOv").hidden){$("#mnOv").hidden=true;return;}''')
open(p,'w').write(s)
