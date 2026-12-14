"""Aplicada no oficial em 14/12/2026 (pedido do usuário): todo mundo vê no menu o que a Central tem; o conteúdo só abre
com a liberação.
- Telas de liberação por usuário passam a aparecer no menu para todos, com um cadeado quando o usuário não tem acesso:
  Frota › Abastecimento e Parâmetros; Relatórios › Consumo (Colhedoras, Transbordos, Caminhões, Evolução semanal) e
  Excessos › Velocidade; Fadiga › Ocorrências. (Monit RPM e Contingência já eram para todos.)
- Clicar numa tela sem acesso abre a página "Sem acesso" com o nome da tela, o que ela mostra e o aviso
  "Solicite a liberação ao administrador do sistema." Nada da tela é carregado.
- As telas por papel (Registrar, Cadastros, Usuários) continuam como estavam: só aparecem para quem pode usar.
- A liberação continua a mesma (Usuários › colunas de relatórios, Abastecimento, Parâmetros, Ocorrências); quando o
  administrador libera, o cadeado sai no próximo acesso (ou na hora, se for o próprio usuário)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

# estilo: item com cadeado e página "Sem acesso"
R('.navsub{font-size:12px;font-weight:600;color:var(--muted);padding:6px 10px 2px 12px}',
  '''.navsub{font-size:12px;font-weight:600;color:var(--muted);padding:6px 10px 2px 12px}
.side nav button .trava-ic{display:none;margin-left:auto;opacity:.75;flex:none}.side nav button.trava .trava-ic{display:inline-flex}
.side nav button.trava{color:var(--muted)}.side nav button.trava>svg:first-child{opacity:.6}
.bloq{max-width:560px;margin:48px auto;text-align:center;background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:32px 28px;box-shadow:var(--sombra,none)}
.bloq .bq-ic{display:inline-flex;width:64px;height:64px;border-radius:50%;align-items:center;justify-content:center;background:var(--surface-2);color:var(--muted);margin-bottom:12px}
.bloq h2{margin:0 0 6px;font-size:20px}.bloq p{margin:6px 0;line-height:1.5}.bloq .bq-pede{font-size:16px;font-weight:600;margin-top:14px}.bloq .bq-o{color:var(--muted);font-size:13.5px;margin-top:14px}''')

# página "Sem acesso"
R('''  <section id="v-relatorio" class="sec" hidden>''','''  <section id="v-bloqueado" class="sec" hidden>
    <div class="bloq" role="status">
      <span class="bq-ic"><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="10.5" width="16" height="10" rx="2"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/></svg></span>
      <h2 id="bqTit"></h2>
      <p>Você ainda não tem acesso a esta tela.</p>
      <p class="bq-pede">Solicite a liberação ao administrador do sistema.</p>
      <p class="bq-o" id="bqO" hidden></p>
    </div>
  </section>

  <section id="v-relatorio" class="sec" hidden>''')

# menu: telas de liberação por usuário aparecem para todos, com cadeado quando não há acesso
R('function lyGrupos(){document.querySelectorAll','''/* telas que aparecem no menu para todos; o conteúdo só abre com a liberação do usuário */
const NAV_TRAVA={abastecimento:()=>relPode("abastecimento"),parametros:()=>relPode("parametros"),"consumo-colhedoras":()=>relPode("consumo"),"consumo-transbordos":()=>relPode("consumo"),"consumo-caminhoes":()=>relPode("consumo"),"consumo-evolucao":()=>relPode("consumo"),excessos:()=>relPode("excessos"),ocorrencias:()=>ocPode()};
const NAV_TRAVA_O={abastecimento:"Nível de combustível e autonomia da frota (projeto Abastecimento da Frota).",parametros:"Parâmetros operacionais de cada frente por turno, com as imagens para enviar e o histórico.",ocorrencias:"Ocorrências vistas nos vídeos do cartão de memória das frotas e o tratamento de cada uma."};
const NAV_CADEADO='<span class="trava-ic" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="10.5" width="16" height="10" rx="2"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/></svg></span>';
function navTravas(){if(!perfil)return;document.querySelectorAll("#tabs button[data-v]").forEach(b=>{const f=NAV_TRAVA[b.dataset.v];if(!f)return;const ok=!!f();
    b.hidden=false;b.classList.toggle("trava",!ok);if(!b.querySelector(".trava-ic"))b.insertAdjacentHTML("beforeend",NAV_CADEADO);
    if(ok)b.removeAttribute("title");else b.title="Sem acesso: solicite a liberação ao administrador do sistema";});
  ["#navSubCons","#navSubExc"].forEach(x=>{const e=$(x);if(e)e.hidden=false;});}
function lyGrupos(){navTravas();document.querySelectorAll''')

# roteamento: tela sem acesso mostra a página "Sem acesso" (nada da tela é carregado)
R('function aba(v){const ok=allowed();if(!ok.includes(v))v="painel";','''function aba(v){const ok=allowed();
  if(perfil&&!ok.includes(v)&&NAV_TRAVA[v]){["painel","registrar","historico","caminhoes","trelas","cadastros","usuarios","monit","ocorrencias","parametros","contingencia","relatorio"].forEach(x=>{const e=$("#v-"+x);if(e)e.hidden=true;});
    $("#v-bloqueado").hidden=false;document.querySelectorAll("#tabs button").forEach(b=>b.setAttribute("aria-current",b.dataset.v===v?"true":"false"));lyPagina(v);
    const p=LY_PAG[v]||["",""],rel=v.startsWith("consumo-")?v.slice(8):v,o=NAV_TRAVA_O[v]||(typeof REL_NOTA!=="undefined"&&REL_NOTA[rel])||"";
    $("#bqTit").textContent=p[1]||"Tela";$("#bqO").hidden=!o;$("#bqO").textContent=o?"O que tem nesta tela: "+o:"";return;}
  $("#v-bloqueado").hidden=true;if(!ok.includes(v))v="painel";''')

# liberação de Ocorrências na hora (próprio usuário): refaz o menu
R('if(u&&String(u.id)===String(perfil.id)){perfil.ocorrencias=lib;$("#tabOc").hidden=!lib;}','if(u&&String(u.id)===String(perfil.id)){perfil.ocorrencias=lib;$("#tabOc").hidden=!lib;lyGrupos();}')
open(p,'w').write(s)
