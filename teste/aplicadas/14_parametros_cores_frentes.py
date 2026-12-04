"""Mudança (04/12/2026): Parâmetros — na imagem única do turno, cada célula "Frente N" tem uma cor
(sempre a mesma para a mesma frente; cores neutras, sem vermelho nem laranja, a pedido do usuário) e as linhas verticais que separam as frentes ficam mais grossas.
Na imagem de uma frente só, a célula "Frente" usa a mesma cor."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
# cores fixas por número da frente
R('/* imagem única: todas as frentes do turno lado a lado */',
  '/* cor fixa de cada frente (célula "Frente N" das imagens) */\n'
  'const PAR_COR_FRENTE={1:"#35618f",2:"#2f7a6d",3:"#5b5a8f",4:"#7a6650",5:"#5f6b78",6:"#6b7a3f"};\n'
  'function parCorFrente(f){return PAR_COR_FRENTE[f]||"#595959";}\n'
  '/* imagem única: todas as frentes do turno lado a lado */')
# imagem única: pinta cada célula do cabeçalho "Frente N" com a cor da frente, texto branco
R('''    recs.forEach((r,i)=>{const v=fn(r);c.textAlign="center";let f=15;''',
  '''    if(lb==="Frente")recs.forEach((r,i)=>{c.fillStyle=parCorFrente(+r.frente);c.fillRect(xm+cw*i,y,cw,rh);});
    recs.forEach((r,i)=>{const v=fn(r);c.fillStyle=lb==="Frente"?"#fff":"#111";c.textAlign="center";let f=15;''')
# linhas verticais entre as frentes (e entre os rótulos e a 1ª frente) mais grossas
R('''c.moveTo(xm,y0);c.lineTo(xm,y);
  for(let i=1;i<n;i++){c.moveTo(xm+cw*i,y0);c.lineTo(xm+cw*i,y0+rh*10);}c.stroke();''',
  '''c.moveTo(xm,y0+rh*10);c.lineTo(xm,y);c.stroke();
  c.lineWidth=3.2;c.beginPath();for(let i=0;i<n;i++){c.moveTo(xm+cw*i,y0);c.lineTo(xm+cw*i,y0+rh*10);}c.stroke();''')
# imagem de uma frente: célula "Frente" com a cor da frente
R('''  const y0=y;linhas.forEach(([lb,v,bg])=>{c.fillStyle=bg;c.fillRect(x0,y,x1-x0,rh);c.fillStyle="#111";c.textAlign="left";c.font=F(500,16);c.fillText(lb,x0+6,y+rh/2+1);
    c.textAlign="center";''',
  '''  const y0=y;linhas.forEach(([lb,v,bg])=>{c.fillStyle=bg;c.fillRect(x0,y,x1-x0,rh);const fr=lb==="Frente";if(fr){c.fillStyle=parCorFrente(+d.frente);c.fillRect(xm,y,x1-xm,rh);}
    c.fillStyle="#111";c.textAlign="left";c.font=F(500,16);c.fillText(lb,x0+6,y+rh/2+1);
    c.fillStyle=fr?"#fff":"#111";c.textAlign="center";''')
open(p,'w').write(s)
