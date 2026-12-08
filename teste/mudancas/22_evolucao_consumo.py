"""Mudança em avaliação (08/12/2026): Relatórios › Consumo › **Evolução semanal**.
- Página `teste/evolucao-consumo/` (gerada por `teste/evolucao-consumo/gerar.py` a partir das páginas semana-*.html de
  consumo/colhedoras, transbordos e caminhoes). Layout escolhido pelo usuário em 08/12/2026: o esboço C, por frota —
  equipamento e frente (modelo, nos caminhões) no topo; cartões de consumo, L/t, motor ocioso e RPM acima do limite
  (última semana, anterior, média e meta; clicar troca a tabela); quem mais piorou e melhorou na última semana; tabela
  frota × semana com a meta em verde/vermelho, média, semanas fora da meta e variação. Os esboços A e B foram descartados.
- Mesma liberação dos relatórios de consumo (coluna "Consumo" em Usuários).
- Na base de teste abre `evolucao-consumo/` (dentro de /teste/); aprovado, a página vai para consumo/evolucao/."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
ICONE='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-6"/><path d="M16 8h4v4"/></svg>'
# menu: logo depois de Caminhões
R('<span>Caminhões</span></button>','<span>Caminhões</span></button>\n      <button data-v="consumo-evolucao" id="tabConsEvo" hidden>'+ICONE+'<span>Evolução semanal</span></button>')
# título da página
R('"consumo-caminhoes":["Relatórios · Consumo","Consumo dos caminhões"],','"consumo-caminhoes":["Relatórios · Consumo","Consumo dos caminhões"],"consumo-evolucao":["Relatórios · Consumo","Evolução semanal do consumo"],')
# liberação: a mesma do consumo
R('if(relPode("consumo"))v.push("consumo-colhedoras","consumo-transbordos","consumo-caminhoes");','if(relPode("consumo"))v.push("consumo-colhedoras","consumo-transbordos","consumo-caminhoes","consumo-evolucao");')
R('["#tabConsCol","#tabConsTra","#tabConsCam","#navSubCons"]','["#tabConsCol","#tabConsTra","#tabConsCam","#tabConsEvo","#navSubCons"]',2)
# endereço e nota
R('const REL_NOTA={','const REL_NOTA={evolucao:"Consumo semana a semana (colhedoras, transbordos e caminhões), com os dados dos relatórios semanais. Frota a frota, com a meta.",')
R('function relAbrir(t){const url=t==="abastecimento"?"https://juliagusmao-crv.github.io/abastecimento/#geral":REL_BASE+t+"/",',
  'function relAbrir(t){const url=t==="abastecimento"?"https://juliagusmao-crv.github.io/abastecimento/#geral":t==="evolucao"?(location.pathname.includes("/teste/")?"evolucao-consumo/":REL_BASE+"evolucao/"):REL_BASE+t+"/",')
open(p,'w').write(s)
