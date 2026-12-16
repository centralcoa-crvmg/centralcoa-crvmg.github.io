"""Aplicada no oficial em 16/12/2026 (pedido do usuário: "vamos parar de fazer a contingência, pode excluir da Central COA").
- Sai a tela Frota › Contingência inteira: botão do menu, página, estilos e código (scripts 20 e 21).
- Nada foi apagado no banco: histórico (molh_contingencias), códigos dos operadores e funções molh_cont_* continuam, porque o
  Monit RPM usa a lista de códigos (molh_cont_oper_lista) e o Modo TV usa molh_cont_disp.
- Para voltar: desfazer o commit desta mudança no git."""
import sys,re
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# menu
i=s.index('      <button data-v="contingencia" id="tabCont">');j=s.index('</button>\n',i)+len('</button>\n');s=s[:i]+s[j:]
# página
i=s.index('  <section id="v-contingencia"');j=s.index('</section>\n',i)+len('</section>\n');assert s[i:j].count('<section')==1;s=s[:i]+s[j:]
# código
i=s.index('/* ===== Contingência de cargas: sorteio');j=s.index('function allowed()');s=s[:i]+s[j:]
# estilos
L=s.split('\n');a=next(k for k,l in enumerate(L) if l.startswith('.ct-topo{'));b=next(k for k,l in enumerate(L) if l.startswith('#ctHist td{'))
assert b-a==30 and all(re.match(r'(\.ct-|#ct|@media \(max-width:900px\)\{\.ct-)',l) for l in L[a:b+1]),(a,b);s='\n'.join(L[:a]+L[b+1:])
R('const LY_PAG={contingencia:["Frota","Contingência de cargas"],','const LY_PAG={')
R('const v=["painel","historico","monit","contingencia"];','const v=["painel","historico","monit"];')
R('"parametros","contingencia","relatorio"]','"parametros","relatorio"]')
R('$("#v-contingencia").hidden=v!=="contingencia";','')
R('if(v==="contingencia")ctCarregar();','')
R('não está na lista de operadores da Central (a mesma da Contingência).','não está na lista de operadores da Central.')
R('procura o nome na lista de operadores (a mesma da Contingência)','procura o nome na lista de operadores')
open(p,'w').write(s)
