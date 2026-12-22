"""Em avaliação (22/12/2026, pedido do usuário). Manobras: "a frota ao entrar em manobra vá para Em manobra, e fique também na sua área, especificando que está em manobra e o que é".
- A frota em manobra aparece na área Em manobra (topo) e continua no grupo dela (Prancha, Pipa, Brigada, Comboio, Caçamba), no alto do grupo, com a etiqueta azul "Em manobra" e o que está fazendo (atividade, carga, rota, há quanto tempo).
- O resumo do grupo volta a contar as que estão em manobra. Imagem e texto do WhatsApp seguem igual à tela; a planilha continua com uma linha por frota."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
R('return{k:t,t:MB_S[t],L:A.filter(f=>mbSt(f)!=="man"),tem:A.length};','return{k:t,t:MB_S[t],L:A,tem:A.length};')
R('''${t==="manobra"?`<span class="mb-tp">${MB_S[mbSec(f)]}</span>`:""}<span class="t">''','''${t==="manobra"?`<span class="mb-tp">${MB_S[mbSec(f)]}</span>`:st==="man"?`<span class="mb-tp mb-tpm">Em manobra</span>`:""}<span class="t">''')
R('#v-manobras .mb-r .mb-pt{','#v-manobras .mb-tp.mb-tpm{color:var(--water);background:var(--water-soft);border-color:var(--water)}\n#v-manobras .mb-r .mb-pt{')
# planilha: uma linha por frota (sem a área Em manobra, que repetiria as frotas)
R('  mbGrupos().forEach(g=>g.L.forEach(f=>{','  mbGrupos().filter(g=>g.k!=="manobra").forEach(g=>g.L.forEach(f=>{')
# texto: no grupo, diz que está em manobra
R('''      if(st==="man")l+=` (${MB_S[mbSec(f)]}) ${mbObra(m)}''','''      if(st==="man")l+=` (${g.k==="manobra"?MB_S[mbSec(f)]:"Em manobra"}) ${mbObra(m)}''')
# imagem: no grupo, prefixo "Em manobra"
R('''const txt=f=>{const st=mbSt(f),m=mbAberta(f);if(st==="man")return MB_S[mbSec(f)]+" · "+mbObra(m)''','''const txt=(f,gm)=>{const st=mbSt(f),m=mbAberta(f);if(st==="man")return(gm?MB_S[mbSec(f)]:"Em manobra")+" · "+mbObra(m)''')
R('L=g.L.map(f=>{const st=mbSt(f);ft(st==="man"?600:400,14);let l=quebra(txt(f),TW);','L=g.L.map(f=>{const st=mbSt(f);ft(st==="man"?600:400,14);let l=quebra(txt(f,g.k==="manobra"),TW);')
open(p,"w").write(s)
