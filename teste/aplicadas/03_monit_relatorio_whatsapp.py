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
const mnPL=v=>(Math.round(v*1000)/10).toLocaleString("pt-BR")+"%";
function mnRelDados(){mnCalc();
  const minAuto=$("#mnMin").value==="",minH=minAuto?mnMinAuto():(+$("#mnMin").value||0)*3600,b=$("#mnBusca").value.trim().toLowerCase();
  const excL=mnRelExc(),ocl=(+$("#mnOc").value||10)/100,frSel=$("#mnFrente").value,tp=$("#mnTipo").value;
  const frentes=frSel?[frSel]:mnRelFrentesSel().sort((x,y)=>x.localeCompare(y,"pt",{numeric:true}));
  if(!frentes.length)throw new Error("Marque pelo menos uma frente em \"Frentes no relatório\".");
  const frs=new Set(frentes),R=mnCalc({frs,so:true});
  const todos=new Set(),comExc=new Set(),comOc=new Set(),tiposVistos=new Set();
  const F=frentes.map(fr=>{const C=mnCalc({fr,so:true});
    const eqs=[...C.EQ.entries()].filter(([k,e])=>e.lig>0&&e.lig>=minH&&(!b||k.toLowerCase().includes(b)||(e.ops||[]).some(o=>o.oper.toLowerCase().includes(b))));
    const it=([k,e])=>({eq:k,tipo:mnTipoTxt(e.tipo),lig:e.lig,exc:e.exc,p:e.exc/e.lig,max:e.max,oc:e.oc,po:e.oc/e.lig,par:e.par});
    eqs.forEach(([k,e])=>{todos.add(k);tiposVistos.add(e.tipo);});
    const rpm=eqs.filter(([,e])=>e.exc/e.lig>excL).sort((x,y)=>y[1].exc/y[1].lig-x[1].exc/x[1].lig).map(it);
    const oc=eqs.filter(([,e])=>e.oc/e.lig>ocl).sort((x,y)=>y[1].oc/y[1].lig-x[1].oc/x[1].lig).map(it);
    rpm.forEach(x=>comExc.add(x.eq));oc.forEach(x=>comOc.add(x.eq));
    return {fr,nome:fr.trim().toUpperCase(),tot:C.tot,rpm,oc,n:eqs.length};}).filter(f=>f.tot.lig>0);
  const de=$("#mnDe").selectedOptions[0]?.textContent,ate=$("#mnAte").selectedOptions[0]?.textContent,hi=$("#mnHi").value||"00:00",hf=$("#mnHf").value||"23:59";
  const diaTodo=hi==="00:00"&&hf==="23:59",umDia=de===ate,periodo=umDia?de:de+" a "+ate,horario=diaTodo?"dia todo":"das "+hi+" às "+hf;
  const nums=frentes.map(g=>mnFrNum(g)??g).join(", ").replace(/, ([^,]*)$/," e $1"),tipos=R.tipos.map(t=>mnTipoTxt(t)+" "+mnNum(mnLims()[t]||2000)).join(" · ");
  const quando=diaTodo?(umDia?"em "+de:"de "+de+" a "+ate):horario+(umDia?" de "+de:", de "+de+" a "+ate);
  return {R,F,excL,ocl,varios:tiposVistos.size>1,nTodos:todos.size,nExc:comExc.size,nOc:comOc.size,periodo,horario,tipos,
    titulo:diaTodo?(umDia?"Relatório do dia "+de:"Relatório de "+de+" a "+ate):"Relatório "+horario,
    filtro:[periodo,tp?mnLimTxt(tp):"Todos os equipamentos",(frentes.length>1?"Frentes ":"Frente ")+nums].join(" · "),
    explica:"Este relatório mostra o que aconteceu "+quando+(frentes.length>1?", nas frentes ":", na frente ")+nums+": as frotas que passaram mais de "+mnPL(excL)+" do tempo com o RPM acima do limite ("+tipos+") e as que ficaram mais de "+mnPL(ocl)+" do tempo com o motor ocioso."};}
const mnVar=(a,b)=>{const d=Math.round(a/60)-Math.round(b/60);return (d===0?"= ":d>0?"▲ ":"▼ ")+mnHM(Math.abs(d)*60);};
const mnP=(a,b)=>mnPct(b?a/b:0);
function mnRelTexto(){const D=mnRelDados(),T=D.R.tot,L=[];
  L.push("*"+D.titulo.replace(/^Relatório/,"Relatório Monit").toUpperCase()+"*",D.filtro,"",D.explica,"");
  L.push("*GERAL*","Motor ligado: "+mnHM(T.lig)+" h","Acima do limite: "+mnHM(T.exc)+" h ("+mnP(T.exc,T.lig)+" do tempo)","Motor ocioso: "+mnHM(T.oc)+" h ("+mnP(T.oc,T.lig)+")",
    "Frotas acima de "+mnPL(D.excL)+" de RPM: "+D.nExc+" de "+D.nTodos,"Frotas acima de "+mnPL(D.ocl)+" de motor ocioso: "+D.nOc+" de "+D.nTodos);
  if(!D.F.length)L.push("","Sem motor ligado com esses filtros.");
  const tp=x=>D.varios?" ("+x.tipo+")":"";
  D.F.forEach(f=>{L.push("","*"+f.nome+"*","Motor ligado "+mnHM(f.tot.lig)+" h · ocioso "+mnHM(f.tot.oc)+" h ("+mnP(f.tot.oc,f.tot.lig)+")",
      "Acima do limite "+mnHM(f.tot.exc)+" h ("+mnP(f.tot.exc,f.tot.lig)+")");
    if(!f.n){L.push("Sem frota com motor ligado suficiente "+(D.horario==="dia todo"?"nesse período.":"nesse horário."));return;}
    L.push("_RPM acima do limite em mais de "+mnPL(D.excL)+" do tempo:_");
    if(!f.rpm.length)L.push("Nenhuma frota.");
    f.rpm.forEach(x=>L.push("• "+x.eq+tp(x)+" — "+mnHM(x.exc)+" acima ("+mnPct(x.p)+") de "+mnHM(x.lig)+" ligado"));
    L.push("_Motor ocioso em mais de "+mnPL(D.ocl)+" do tempo:_");
    if(!f.oc.length)L.push("Nenhuma frota.");
    f.oc.forEach(x=>L.push("• "+x.eq+tp(x)+" — "+mnHM(x.oc)+" ocioso ("+mnPct(x.po)+") de "+mnHM(x.lig)+" ligado"));});
  return L.join("\n");}
async function mnRelImagem(){
  const FONTE='"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif';
  try{await Promise.all(["400","600"].map(w=>document.fonts.load(w+' 16px "IBM Plex Sans"')));}catch(e){}
  const D=mnRelDados(),T=D.R.tot,now=new Date(),dataHora=pad(now.getDate())+"/"+pad(now.getMonth()+1)+"/"+now.getFullYear()+" "+fmtHM(now);
  const NAVY="#16263d",BAR="#22378c",INK="#142030",MUTED="#5a6a80",LINE="#d6dee8",RED="#c23a3a",GREEN="#1f8a4c",ORANGE="#c46e14",HEAD="#e9eff8",ZEBRA="#f6f8fb";
  const W=820,M=24,LW=W-2*M,S=2;
  const desenhar=(ctx)=>{let y=0;
    const fnt=(px,neg)=>(neg?"600 ":"400 ")+px+"px "+FONTE;
    // escreve sem cortar: diminui a letra até 70% e, se ainda não couber, corta com "…"
    const escreve=(t,x,yy,o)=>{o=o||{};t=String(t);let px=o.px||14;const max=o.max||1e9;ctx.font=fnt(px,o.neg);
      while(ctx.measureText(t).width>max&&px>(o.px||14)*0.7){px-=0.5;ctx.font=fnt(px,o.neg);}
      if(ctx.measureText(t).width>max){while(t.length>1&&ctx.measureText(t+"…").width>max)t=t.slice(0,-1);t+="…";}
      ctx.fillStyle=o.cor||INK;ctx.textAlign=o.al||"left";ctx.fillText(t,x,yy);return ctx.measureText(t).width;};
    const largura=(t,px,neg)=>{ctx.font=fnt(px,neg);return ctx.measureText(String(t)).width;};
    const caixa=(x,yy,w,h,r,fill,stroke)=>{ctx.beginPath();ctx.roundRect?ctx.roundRect(x,yy,w,h,r):ctx.rect(x,yy,w,h);if(fill){ctx.fillStyle=fill;ctx.fill();}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=1;ctx.stroke();}};
    const quebra=(t,px,max)=>{ctx.font=fnt(px);const out=[];let cur="";String(t).split(" · ").forEach(p=>{const tt=cur?cur+" · "+p:p;if(ctx.measureText(tt).width>max&&cur){out.push(cur);cur=p;}else cur=tt;});if(cur)out.push(cur);return out;};
    // cabeçalho
    ctx.fillStyle="#fff";ctx.fillRect(0,0,W,100000);
    const palavras=(t,px,max)=>{ctx.font=fnt(px);const out=[];let cur="";String(t).split(" ").forEach(p=>{const tt=cur?cur+" "+p:p;if(ctx.measureText(tt).width>max&&cur){out.push(cur);cur=p;}else cur=tt;});if(cur)out.push(cur);return out;};
    const sub=quebra(D.filtro,14,LW);const HH=94+sub.length*20;
    ctx.fillStyle=NAVY;ctx.fillRect(0,0,W,HH);
    escreve("CENTRAL COA · MONIT: RPM E MOTOR OCIOSO",M,28,{px:12,neg:true,cor:"#9fb3cf",max:LW-200});escreve("Gerado em "+dataHora,W-M,28,{px:12,cor:"#c9d4e4",al:"right"});
    escreve(D.titulo,M,62,{px:26,neg:true,cor:"#fff",max:LW});
    sub.forEach((l,i)=>escreve(l,M,88+i*20,{px:14.5,cor:"#e3e9f2",max:LW}));
    y=HH+18;
    const ex=palavras(D.explica,14.5,LW-34),eh=ex.length*21+22;caixa(M,y,LW,eh,8,"#eef3fb");ctx.fillStyle=BAR;ctx.fillRect(M,y,4,eh);
    ex.forEach((l,i)=>escreve(l,M+20,y+26+i*21,{px:14.5,cor:INK,max:LW-34}));y+=eh+16;
    // cartões (3 por linha)
    const linhasC=[[["Motor ligado",mnHM(T.lig)+" h","no horário",INK],["Acima do limite de RPM",mnHM(T.exc)+" h",mnP(T.exc,T.lig)+" do tempo",RED],["Motor ocioso",mnHM(T.oc)+" h",mnP(T.oc,T.lig)+" do motor ligado",INK]],
      [["Frotas acima de "+mnPL(D.excL)+" de RPM",String(D.nExc),"de "+D.nTodos+" frotas",RED],["Frotas acima de "+mnPL(D.ocl)+" de motor ocioso",String(D.nOc),"de "+D.nTodos+" frotas",ORANGE]]];
    const G=10,ch=78;
    linhasC.forEach(lc=>{const cw=(LW-G*(lc.length-1))/lc.length,hh=lc.length===2?66:ch;lc.forEach((c,i)=>{const x=M+i*(cw+G);caixa(x,y,cw,hh,8,"#fff",LINE);
      escreve(c[0].toUpperCase(),x+14,y+22,{px:11.5,cor:MUTED,max:cw-28});const wv=escreve(c[1],x+14,y+52,{px:25,neg:true,cor:c[3],max:cw-28});
      if(lc.length===2)escreve(c[2],x+14+wv+10,y+52,{px:13,cor:MUTED,max:cw-38-wv});else escreve(c[2],x+14,y+69,{px:12.5,cor:MUTED,max:cw-28});});y+=hh+G;});
    y+=14;
    // tabelas
    const tabela=(cols,linhas,vazio)=>{if(!linhas.length){escreve(vazio,M+4,y+16,{px:13.5,cor:MUTED});y+=30;return;}
      const tot=cols.reduce((a,c)=>a+c[1],0),k=LW/tot;caixa(M,y,LW,28,0,HEAD);let x=M;
      cols.forEach(c=>{escreve(c[0].toUpperCase(),x+10,y+18.5,{px:11,neg:true,cor:MUTED,max:c[1]*k-14});x+=c[1]*k;});y+=28;
      linhas.forEach((r,i)=>{if(i%2)caixa(M,y,LW,32,0,ZEBRA);x=M;
        cols.forEach(c=>{const [v,cor,neg]=c[2](r);escreve(v,x+10,y+21.5,{px:14.5,neg,cor:cor||INK,max:c[1]*k-14});x+=c[1]*k;});
        ctx.fillStyle=LINE;ctx.fillRect(M,y+31,LW,1);y+=32;});
      y+=8;};
    const tipoC=t=>t;
    const cTipo=D.varios?[["Tipo",14,r=>[tipoC(r.tipo),MUTED]]]:[];
    const colsRpm=[["Frota",15,r=>[r.eq,INK,true]],...cTipo,["Motor ligado",17,r=>[mnHM(r.lig)]],["Acima do limite",18,r=>[mnHM(r.exc)]],["% do tempo",16,r=>[mnPct(r.p),RED,true]],["RPM máx.",14,r=>[mnNum(r.max)]]];
    const colsOc=[["Frota",15,r=>[r.eq,INK,true]],...cTipo,["Motor ligado",17,r=>[mnHM(r.lig)]],["Motor ocioso",18,r=>[mnHM(r.oc)]],["% ocioso",16,r=>[mnPct(r.po),ORANGE,true]],["Paradas",14,r=>[String(r.par||0)]]];
    if(!D.F.length){escreve("Sem motor ligado com esses filtros.",M,y+16,{px:14,cor:MUTED});y+=34;}
    D.F.forEach(f=>{
      const resumo="Motor ligado "+mnHM(f.tot.lig)+" h · acima do limite "+mnHM(f.tot.exc)+" h ("+mnP(f.tot.exc,f.tot.lig)+") · ocioso "+mnHM(f.tot.oc)+" h ("+mnP(f.tot.oc,f.tot.lig)+")";
      const wn=largura(f.nome,19,true),cabe=largura(resumo,13)<=LW-28-wn-24,bh=cabe?44:66;
      caixa(M,y,LW,bh,8,BAR);escreve(f.nome,M+14,y+28,{px:19,neg:true,cor:"#fff"});
      if(cabe)escreve(resumo,W-M-14,y+27.5,{px:13,cor:"#fff",al:"right"});else escreve(resumo,M+14,y+52,{px:13,cor:"#fff",max:LW-28});
      y+=bh+24;
      if(!f.n){escreve("Sem frota com motor ligado suficiente "+(D.horario==="dia todo"?"nesse período.":"nesse horário."),M+4,y,{px:13.5,cor:MUTED});y+=26;return;}
      escreve("RPM ACIMA DO LIMITE · em mais de "+mnPL(D.excL)+" do tempo ("+f.rpm.length+" de "+f.n+" frotas)",M,y,{px:14.5,neg:true,cor:RED,max:LW});y+=10;
      tabela(colsRpm,f.rpm,"Nenhuma frota acima de "+mnPL(D.excL)+".");y+=14;
      escreve("MOTOR OCIOSO · em mais de "+mnPL(D.ocl)+" do tempo ("+f.oc.length+" de "+f.n+" frotas)",M,y,{px:14.5,neg:true,cor:ORANGE,max:LW});y+=10;
      tabela(colsOc,f.oc,"Nenhuma frota acima de "+mnPL(D.ocl)+".");y+=22;});
    ctx.fillStyle=LINE;ctx.fillRect(M,y,LW,1);y+=24;
    escreve("Desenvolvido por João Vitor - CRV",M,y,{px:12,cor:MUTED});escreve("Central COA · "+dataHora,W-M,y,{px:12,cor:MUTED,al:"right"});
    return y+18;};
  const prova=document.createElement("canvas");prova.width=W;prova.height=10;const H=Math.ceil(desenhar(prova.getContext("2d")));
  const cv=document.createElement("canvas");cv.width=W*S;cv.height=H*S;const ctx=cv.getContext("2d");ctx.scale(S,S);ctx.textBaseline="alphabetic";desenhar(ctx);
  const blob=await new Promise((ok,erro)=>cv.toBlob(b=>b?ok(b):erro(new Error("O navegador não gerou a imagem.")),"image/png"));
  return {blob,nome:"monit-rpm-frentes_"+carimbo(now)+".png"};}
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
