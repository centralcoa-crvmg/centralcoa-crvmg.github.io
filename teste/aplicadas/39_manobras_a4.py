"""Em avaliação (22/12/2026, pedido do usuário). Manobras › Exportar › Imagem: "quero que fique em formato A4".
- A imagem sai em folha A4 em pé (2480 x 3508 px, 300 dpi na impressão), fundo branco e margens, no mesmo estilo compacto: uma linha por frota, grupos em 2 colunas.
- Rodapé com a data e a hora em que a imagem foi gerada. Se as frotas não couberem na folha, a letra diminui até caber (e passa a 3 colunas se preciso)."""
import sys
p=sys.argv[1];s=open(p).read()
i=s.index("async function mbImagem(){");j=s.index('cv.toBlob(b=>{baixarArquivo(b,mbNomeArq(".png"));setMsg("#mbMsg","Imagem baixada.");},"image/png");}',i)
j=s.index("}",s.index('"image/png");',j))+1
assert s.count("async function mbImagem(){")==1
novo=r'''async function mbImagem(){if(!MB.ok)return;try{await document.fonts.ready;}catch(e){}
  /* folha A4 em pé: uma linha por frota, grupos em 2 colunas; a letra diminui se não couber */
  const GR=mbGrupos().filter(g=>g.L.length),T=mbTipos(),PX=2480,PY=3508,cv=document.createElement("canvas"),c=cv.getContext("2d"),ft=(p,t)=>c.font=`${p} ${t}px Arial, sans-serif`;
  const quebra=(t,w)=>{const L=[];let l="";String(t||"").split(/\s+/).forEach(x=>{const n=l?l+" "+x:x;if(l&&c.measureText(n).width>w){L.push(l);l=x;}else l=n;});if(l)L.push(l);return L;};
  const corta=(t,w)=>{t=String(t);if(c.measureText(t).width<=w)return t;while(t&&c.measureText(t+"…").width>w)t=t.slice(0,-1);return t+"…";};
  const COR={man:"#1f6fd1",dis:"#1f8a4c",ofi:"#c23a3a"},NX=88,LH=19,HH=32,M=36,G=18,H0=104,RP=40;
  const txt=(f,gm)=>{const st=mbSt(f),m=mbAberta(f);if(st==="man")return(gm?MB_S[mbSec(f)]:"Em manobra")+" · "+mbObra(m)+" · "+(m.origem?m.origem+" → ":"→ ")+m.destino+(m.motorista?" · "+m.motorista:"")+" · há "+mbHa(m.saida);
    if(st==="ofi")return "Manutenção: "+(f.motivo||"motivo não informado")+" · há "+mbHa(f.desde);return f.posto||f.local||"Disponível";};
  const monta=(W,NC)=>{const CW=(W-2*M-(NC-1)*G)/NC,TW=CW-NX-10;
    const B=GR.map(g=>{const L=g.L.map(f=>{const st=mbSt(f);ft(st==="man"?600:400,14);let l=quebra(txt(f,g.k==="manobra"),TW);if(l.length>3)l=[l[0],l[1],corta(l.slice(2).join(" "),TW)];return{f,st,l,h:l.length*LH+9};});return{t:g.t,L,h:HH+L.reduce((a,x)=>a+x.h,0)+G};});
    const tot=B.reduce((a,b)=>a+b.h,0),alvo=tot/NC,COL=[[]];let hc=0;
    B.forEach(b=>{if(COL[COL.length-1].length&&hc+b.h/2>alvo&&COL.length<NC){COL.push([]);hc=0;}COL[COL.length-1].push(b);hc+=b.h;});
    return{W,NC,CW,COL,alto:H0+Math.max(0,...COL.map(k=>k.reduce((a,b)=>a+b.h,0)))+RP};};
  let L;for(let W=760;;W*=1.04){const nc=W>1500?3:2;L=monta(W,nc);if(L.alto<=W*PY/PX||W>4000)break;}
  const W=L.W,H=W*PY/PX,k=PX/W;
  cv.width=PX;cv.height=PY;c.scale(k,k);c.fillStyle="#fff";c.fillRect(0,0,W,H);c.textBaseline="middle";
  c.fillStyle="#0b2a4a";c.fillRect(0,0,W,62);c.fillStyle="#fff";ft(700,26);c.fillText("Manobras fora da usina"+(MB_S[MB.aba]?": "+MB_S[MB.aba]:""),M,32);ft(400,16);c.textAlign="right";c.fillText("Central COA"+(OC_AMBIENTE==="teste"?" · TESTE":""),W-M,32);c.textAlign="left";
  const todas=MB.frotas.filter(f=>f.em_uso&&T.includes(mbSec(f))),n=mbConta(todas);let x=M;
  [[n.man,"em manobra","man"],[n.dis,n.dis===1?"disponível":"disponíveis","dis"],[n.ofi,"em manutenção","ofi"]].forEach(([v,t,kk])=>{c.fillStyle=COR[kk];c.beginPath();c.arc(x+6,83,6,0,7);c.fill();c.fillStyle="#12283f";ft(700,17);c.fillText(v,x+18,83);const w=c.measureText(v).width;ft(400,15);c.fillStyle="#48607a";c.fillText(t,x+24+w,83);x+=24+w+c.measureText(t).width+28;});
  ft(400,15);c.fillStyle="#48607a";c.textAlign="right";c.fillText(fmtDH(new Date()),W-M,83);c.textAlign="left";
  const CW=L.CW;
  L.COL.forEach((kc,ci)=>{const x0=M+ci*(CW+G);let y=H0;
    kc.forEach(b=>{const gm=b.t==="Em manobra";c.fillStyle=gm?"#dcebfb":"#e7eef6";c.fillRect(x0,y,CW,HH);c.fillStyle=gm?"#1f6fd1":"#0b2a4a";c.fillRect(x0,y,4,HH);c.fillStyle="#0b2a4a";ft(700,17);c.fillText(b.t,x0+14,y+HH/2);const w=c.measureText(b.t).width;ft(400,13.5);c.fillStyle="#48607a";c.fillText(corta(mbResumo(b.L.map(r=>r.f)),CW-w-34),x0+24+w,y+HH/2+1);y+=HH;
      b.L.forEach((r,i)=>{if(i%2){c.fillStyle="#f5f8fb";c.fillRect(x0,y,CW,r.h);}c.fillStyle=COR[r.st];c.beginPath();c.arc(x0+14,y+4.5+LH/2,5.5,0,7);c.fill();
        c.fillStyle="#12283f";ft(700,16);c.fillText(r.f.numero,x0+26,y+4.5+LH/2);
        r.l.forEach((l,j)=>{ft(r.st==="man"&&j===0?600:400,14);c.fillStyle=r.st==="dis"&&!r.f.posto?"#48607a":"#12283f";c.fillText(l,x0+NX,y+4.5+LH/2+j*LH);});y+=r.h;});
      c.strokeStyle="#cfdcea";c.lineWidth=1;c.strokeRect(x0+.5,y-b.h+G+.5,CW-1,b.h-G-1);y+=G;});});
  c.strokeStyle="#cfdcea";c.beginPath();c.moveTo(M,H-30);c.lineTo(W-M,H-30);c.stroke();ft(400,12);c.fillStyle="#7a8ea3";c.fillText("Gerado em "+fmtDH(new Date())+(perfil&&perfil.nome?" por "+perfil.nome:""),M,H-16);c.textAlign="right";c.fillText("Azul: em manobra · Verde: disponível · Vermelho: manutenção",W-M,H-16);c.textAlign="left";
  cv.toBlob(b=>{baixarArquivo(b,mbNomeArq(" A4.png"));setMsg("#mbMsg","Imagem A4 baixada.");},"image/png");}'''
s=s[:i]+novo+s[j:]
a='data-mbexp="img">Imagem do quadro (PNG)</button>';assert s.count(a)==1
s=s.replace(a,'data-mbexp="img">Imagem em folha A4 (PNG)</button>')
open(p,"w").write(s)
