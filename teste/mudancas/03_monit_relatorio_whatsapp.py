"""Mudança: botões "Gerar imagem" e "Gerar texto" na aba Monit (RPM), com resumo e frotas acima da média/limite."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R('''    <div id="mnRes" hidden>''','''    <div id="mnRes" hidden>
      <div class="actions" style="margin:2px 0 10px"><button class="btn" type="button" id="mnBtnImg">Gerar imagem (WhatsApp)</button><button class="btn ghost" type="button" id="mnBtnTxt">Gerar texto (WhatsApp)</button></div>''')
R('''  <div class="ov" id="mnOv" hidden>''','''  <div class="ov" id="mnRelOv" hidden><div class="ovbox" role="dialog" aria-modal="true" aria-labelledby="mnRelTit" style="width:min(760px,100%)">
    <h2 id="mnRelTit">Relatório Monit (RPM)</h2>
    <p class="hint">Resumo e frotas acima da média, com os filtros escolhidos na tela. Envie no grupo do WhatsApp.</p>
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
JS=r'''
/* ===== Relatório da aba Monit: imagem e texto para o WhatsApp ===== */
function mnRelDados(){mnCalc();const JA=mnJanelaAnterior?mnJanelaAnterior():null;const PV=JA?Object.assign(mnCalc({hi:JA.hi,hf:JA.hf,viraDe:JA.viraDe,so:true}),{txt:JA.txt}):null;
  const R=MN.res,minAuto=$("#mnMin").value==="",minH=minAuto?mnMinAuto():(+$("#mnMin").value||0)*3600,b=$("#mnBusca").value.trim().toLowerCase();
  const eqs=[...R.EQ.entries()].filter(([k,e])=>e.lig>=minH&&(!b||k.toLowerCase().includes(b)||e.ops.some(o=>o.oper.toLowerCase().includes(b))));
  const lista=eqs.filter(([,e])=>e.exc/e.lig>mnTol(e.tipo)).sort((a,c)=>c[1].exc/c[1].lig-a[1].exc/a[1].lig).map(([k,e])=>{const pv=PV?PV.EQ.get(k):null;
    return {eq:k,g:e.g.replace(/^frente\s*/i,"F"),tipo:mnTipoTxt(e.tipo),lim:e.lim,lig:e.lig,exc:e.exc,p:e.exc/e.lig,max:e.max,oc:e.oc,po:e.lig?e.oc/e.lig:0,ant:PV?(pv&&pv.lig?pv.exc:null):undefined};});
  const de=$("#mnDe").selectedOptions[0]?.textContent,ate=$("#mnAte").selectedOptions[0]?.textContent,hi=$("#mnHi").value||"00:00",hf=$("#mnHf").value||"23:59";
  const tipos=R.tipos.map(t=>mnTipoTxt(t)+" "+mnNum(mnLims()[t]||2000)).join(" · ");
  const fr=$("#mnFrente").value,tp=$("#mnTipo").value;
  return {R,PV,lista,total:eqs.length,periodo:de===ate?de:de+" a "+ate,horario:(hi==="00:00"&&hf==="23:59")?"dia todo":"das "+hi+" às "+hf,
    filtro:[tp?mnLimTxt(tp):"Todos os equipamentos",fr?fr.replace(/^frente/i,"Frente"):"todas as frentes"].join(" · "),tipos,ocl:(+$("#mnOc").value||10)/100,
    regraTxt:$("#mnTol").value===""?(R.tipos.length>1?"acima da média do tipo":"acima da média ("+mnPct(R.media)+")"):"acima de "+mnPct((+$("#mnTol").value)/100)+" do tempo"};}
const mnVar=(a,b)=>{const d=Math.round(a/60)-Math.round(b/60);return (d===0?"= ":d>0?"▲ ":"▼ ")+mnHM(Math.abs(d)*60);};
function mnRelTexto(){const D=mnRelDados(),T=D.R.tot,L=[];
  L.push("*MONIT · RPM E MOTOR OCIOSO*","Período: "+D.periodo+" · "+D.horario,D.filtro,"Limite de RPM: "+D.tipos,"");
  L.push("Motor ligado: "+mnHM(T.lig)+" h","Acima do limite: "+mnHM(T.exc)+" h ("+mnPct(T.lig?T.exc/T.lig:0)+")");
  if(D.PV)L.push("Antes ("+D.PV.txt+"): "+mnHM(D.PV.tot.exc)+" h · "+mnVar(T.exc,D.PV.tot.exc));
  L.push("Motor ocioso: "+mnHM(T.oc)+" h ("+mnPct(T.lig?T.oc/T.lig:0)+") · limite "+mnPct(D.ocl),"");
  L.push("*Frotas "+D.regraTxt+" ("+D.lista.length+" de "+D.total+")*");
  if(!D.lista.length)L.push("Nenhuma frota acima.");
  const varios=new Set(D.lista.map(x=>x.tipo)).size>1;
  D.lista.forEach((x,i)=>L.push((i+1)+". "+x.eq+" ("+x.g+(varios?" · "+x.tipo:"")+") — "+mnHM(x.exc)+" acima ("+mnPct(x.p)+")"+(x.ant===undefined?"":x.ant===null?" · antes: sem dados":" · antes "+mnHM(x.ant)+" "+mnVar(x.exc,x.ant))));
  return L.join("\n");}
async function mnRelImagem(){
  await loadScript("https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js");
  const D=mnRelDados(),T=D.R.tot,now=new Date(),dataHora=pad(now.getDate())+"/"+pad(now.getMonth()+1)+"/"+now.getFullYear()+" "+fmtHM(now);
  const NAVY=[22,38,61],INK=[20,32,48],MUTED=[90,106,128],LINE=[214,222,232],RED=[194,58,58],GREEN=[31,138,76],SOFTR=[248,221,221];
  const txt=s=>String(s).replace(/▲/g,"+").replace(/▼/g,"-").replace(/—/g,"-");
  const desenhar=PH=>{const doc=novoDoc(210,PH),PW=doc.internal.pageSize.getWidth(),M=10;let y=0;
    doc.setFillColor(...NAVY);doc.rect(0,0,PW,20,"F");doc.setTextColor(255);doc.setFont("helvetica","bold");doc.setFontSize(14);doc.text("Central COA · Monit: RPM e motor ocioso",M,9.5);
    doc.setFont("helvetica","normal");doc.setFontSize(8.5);doc.text(txt(D.periodo+" · "+D.horario+" · "+D.filtro),M,15.5);
    doc.setFontSize(7.5);doc.text("Gerado em "+dataHora,PW-M,9.5,{align:"right"});
    y=26;doc.setTextColor(...MUTED);doc.setFontSize(8);doc.text("Limite de RPM: "+D.tipos+" · motor ocioso: limite "+mnPct(D.ocl),M,y);
    // cartões
    y+=4;const cards=[["Motor ligado",mnHM(T.lig)+" h",""],["Acima do limite",mnHM(T.exc)+" h",mnPct(T.lig?T.exc/T.lig:0)+" do tempo"],
      D.PV?["Antes ("+D.PV.txt+")",mnHM(D.PV.tot.exc)+" h",txt(mnVar(T.exc,D.PV.tot.exc))+" agora"]:["Frotas "+(D.R.tipos.length>1&&$("#mnTol").value===""?"acima da média":D.regraTxt),String(D.lista.length),"de "+D.total+" frotas"],["Motor ocioso",mnHM(T.oc)+" h",mnPct(T.lig?T.oc/T.lig:0)]];
    const cw=(PW-2*M-3*4)/4;cards.forEach((c,i)=>{const x=M+i*(cw+4);doc.setDrawColor(...LINE);doc.setFillColor(255,255,255);doc.roundedRect(x,y,cw,20,2,2,"FD");
      doc.setTextColor(...MUTED);doc.setFontSize(7);doc.text(c[0].toUpperCase(),x+3,y+5);doc.setTextColor(...(i===1?RED:INK));doc.setFont("helvetica","bold");doc.setFontSize(13);doc.text(c[1],x+3,y+12.5);
      doc.setFont("helvetica","normal");doc.setFontSize(7.5);const v=c[2];doc.setTextColor(...(i===2&&D.PV&&v.startsWith("+")?RED:i===2&&D.PV&&v.startsWith("-")?GREEN:MUTED));doc.text(v,x+3,y+17.5);});
    y+=28;doc.setTextColor(...INK);doc.setFont("helvetica","bold");doc.setFontSize(11);doc.text(txt("Frotas "+D.regraTxt+" ("+D.lista.length+" de "+D.total+")"),M,y);
    y+=4;const comp=!!D.PV;const cols=comp?[["Frota",22],["Frente",14],["Tipo",22],["Motor ligado",22],["Acima do limite",24],["% do tempo",18],["RPM máx.",16],["Antes",16],["Variação",16]]:
      [["Frota",24],["Frente",16],["Tipo",26],["Motor ligado",26],["Acima do limite",28],["% do tempo",22],["RPM máx.",20],["% ocioso",18]];
    const tot=cols.reduce((a,c)=>a+c[1],0),k=(PW-2*M)/tot;let x=M;
    doc.setFillColor(219,233,250);doc.rect(M,y,PW-2*M,7,"F");doc.setFontSize(7);doc.setTextColor(...MUTED);doc.setFont("helvetica","bold");
    cols.forEach(([h,w])=>{doc.text(h.toUpperCase(),x+1.5,y+4.6);x+=w*k;});y+=7;doc.setFont("helvetica","normal");
    if(!D.lista.length){doc.setFontSize(9);doc.setTextColor(...MUTED);doc.text("Nenhuma frota acima com esses filtros.",M+2,y+6);y+=10;}
    D.lista.forEach((r,i)=>{if(i%2){doc.setFillColor(246,248,251);doc.rect(M,y,PW-2*M,7,"F");}x=M;doc.setFontSize(8.5);
      const vals=comp?[r.eq,r.g,r.tipo,mnHM(r.lig),mnHM(r.exc),mnPct(r.p),mnNum(r.max),r.ant===null?"—":mnHM(r.ant),r.ant===null?"sem dados":txt(mnVar(r.exc,r.ant))]:[r.eq,r.g,r.tipo,mnHM(r.lig),mnHM(r.exc),mnPct(r.p),mnNum(r.max),mnPct(r.po)];
      vals.forEach((v,j)=>{const lbl=cols[j][0];doc.setFont("helvetica",j===0||lbl==="% do tempo"||lbl==="Variação"?"bold":"normal");
        doc.setTextColor(...(lbl==="% do tempo"?RED:lbl==="Variação"?(String(v).startsWith("+")?RED:String(v).startsWith("-")?GREEN:MUTED):lbl==="% ocioso"&&r.po>D.ocl?RED:INK));
        doc.text(String(v),x+1.5,y+4.8);x+=cols[j][1]*k;});
      doc.setDrawColor(...LINE);doc.line(M,y+7,PW-M,y+7);y+=7;});
    y+=6;const fim=y+8;doc.setFontSize(7);doc.setTextColor(120);doc.text("Desenvolvido por João Vitor - CRV",M,PH-5);doc.text("Central COA · "+dataHora,PW-M,PH-5,{align:"right"});
    return {doc,fim};};
  const {doc}=desenhar(Math.max(120,Math.ceil(desenhar(5000).fim)+4));
  return {blob:await pdfParaPng(doc,1600),nome:"monit-rpm_"+carimbo(now)+".png"};}
let mnRelImgArq=null;
$("#mnBtnImg").addEventListener("click",async()=>{$("#mnRelOv").hidden=false;setMsg("#mnRelMsg","Gerando imagem…");$("#mnRelImg").hidden=true;["#mnRelBaixar","#mnRelShare"].forEach(id=>$(id).disabled=true);
  try{mnRelImgArq=await mnRelImagem();if($("#mnRelImg").src)URL.revokeObjectURL($("#mnRelImg").src);$("#mnRelImg").src=URL.createObjectURL(mnRelImgArq.blob);$("#mnRelImg").hidden=false;setMsg("#mnRelMsg","");
    $("#mnRelBaixar").disabled=false;const arq=new File([mnRelImgArq.blob],mnRelImgArq.nome,{type:"image/png"});const pode=!!(navigator.canShare&&navigator.canShare({files:[arq]}));$("#mnRelShare").hidden=!pode;$("#mnRelShare").disabled=!pode;}
  catch(e){setMsg("#mnRelMsg","Não foi possível gerar a imagem. "+msgErr(e),true);}});
$("#mnRelBaixar").addEventListener("click",()=>{if(mnRelImgArq)baixarArquivo(mnRelImgArq.blob,mnRelImgArq.nome);});
$("#mnRelShare").addEventListener("click",async()=>{if(!mnRelImgArq)return;try{await navigator.share({files:[new File([mnRelImgArq.blob],mnRelImgArq.nome,{type:"image/png"})],title:"Monit RPM"});}catch(e){}});
$("#mnRelFechar").addEventListener("click",()=>{$("#mnRelOv").hidden=true;});
$("#mnRelOv").addEventListener("click",e=>{if(e.target.id==="mnRelOv")$("#mnRelOv").hidden=true;});
$("#mnBtnTxt").addEventListener("click",()=>{const t=mnRelTexto();$("#mnTxt").value=t;$("#mnTxtWa").href="https://wa.me/?text="+encodeURIComponent(t);setMsg("#mnTxtMsg","");$("#mnTxtOv").hidden=false;});
$("#mnTxt").addEventListener("input",()=>{$("#mnTxtWa").href="https://wa.me/?text="+encodeURIComponent($("#mnTxt").value);});
$("#mnTxtCopiar").addEventListener("click",async()=>{const t=$("#mnTxt").value;try{await navigator.clipboard.writeText(t);setMsg("#mnTxtMsg","Texto copiado.");}
  catch(e){$("#mnTxt").select();try{document.execCommand("copy");setMsg("#mnTxtMsg","Texto copiado.");}catch(x){setMsg("#mnTxtMsg","Não foi possível copiar.",true);}}});
$("#mnTxtFechar").addEventListener("click",()=>{$("#mnTxtOv").hidden=true;});
$("#mnTxtOv").addEventListener("click",e=>{if(e.target.id==="mnTxtOv")$("#mnTxtOv").hidden=true;});
'''
R('''function allowed(){''',JS+'''function allowed(){''')
R('''if(e.key==="Escape"){if(!$("#mnOv").hidden){$("#mnOv").hidden=true;return;}''','''if(e.key==="Escape"){if(!$("#mnRelOv").hidden){$("#mnRelOv").hidden=true;return;}if(!$("#mnTxtOv").hidden){$("#mnTxtOv").hidden=true;return;}if(!$("#mnOv").hidden){$("#mnOv").hidden=true;return;}''')
open(p,'w').write(s)
