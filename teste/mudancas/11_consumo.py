"""Mudança (04/12/2026): área **Consumo** no menu, com Colhedoras, Transbordos e Caminhões.
Cada item abre, dentro da Central COA, o relatório semanal que já existia (mesmo gerador, mesmo visual, seletor de semanas e
botão Baixar PDF), copiado para consumo/<tipo>/ por consumo/sincronizar.py. Vale para todo usuário com login."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
def ic(d):return f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
BOMBA='<path d="M4 20V6a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v14"/><path d="M3 20h12"/><path d="M6 9h6"/><path d="M14 11h2a2 2 0 0 1 2 2v3a1.5 1.5 0 0 0 3 0V8l-3-3"/>'
R('''    <div class="navgrp"><div class="navlbl">Fadiga</div>''',f'''    <div class="navgrp"><div class="navlbl">Consumo</div>
      <button data-v="consumo-colhedoras">{ic(BOMBA)}<span>Colhedoras</span></button>
      <button data-v="consumo-transbordos">{ic(BOMBA)}<span>Transbordos</span></button>
      <button data-v="consumo-caminhoes">{ic(BOMBA)}<span>Caminhões</span></button>
    </div>
    <div class="navgrp"><div class="navlbl">Fadiga</div>''')
R('''  <section id="v-usuarios" class="sec" hidden>''','''  <section id="v-consumo" class="sec" hidden>
    <div class="sec-head"><span class="note" id="consNota">Relatório semanal de consumo de combustível. Escolha a semana no topo do relatório.</span><a class="btn ghost small" id="consAbrir" target="_blank" rel="noopener" style="margin-left:auto">Abrir em tela cheia</a></div>
    <iframe id="consFrame" title="Relatório de consumo" loading="lazy"></iframe>
  </section>

  <section id="v-usuarios" class="sec" hidden>''')
R('</style>\n</head>','''#consFrame{display:block;width:100%;height:calc(100vh - 210px);min-height:560px;border:1px solid var(--line);border-radius:var(--r);background:#fff;box-shadow:var(--sombra,none)}
#v-consumo .sec-head{align-items:center}
</style>
</head>''')
R('''function allowed(){const v=["painel","historico","monit"];''','''function allowed(){const v=["painel","historico","monit","consumo-colhedoras","consumo-transbordos","consumo-caminhoes"];''')
R('''  if(v==="usuarios")carregarUsuarios();if(v==="ocorrencias")ocCarregar();}''','''  if(v==="usuarios")carregarUsuarios();if(v==="ocorrencias")ocCarregar();
  $("#v-consumo").hidden=!v.startsWith("consumo-");if(v.startsWith("consumo-"))consAbrir(v.slice(8));}''')
R('''const LY_PAG={''','''const LY_PAG={"consumo-colhedoras":["Consumo","Consumo das colhedoras"],"consumo-transbordos":["Consumo","Consumo dos transbordos"],"consumo-caminhoes":["Consumo","Consumo dos caminhões"],''')
JS=r'''/* ===== Consumo: relatórios semanais (colhedoras, transbordos, caminhões) dentro da Central COA ===== */
const CONS_BASE=(location.pathname.includes("/teste/")?"../":"")+"consumo/";
function consAbrir(t){const url=CONS_BASE+t+"/",f=$("#consFrame");$("#consAbrir").href=url;
  if(f.dataset.tipo!==t){f.dataset.tipo=t;f.src=url;}}
function allowed(){'''
R('function allowed(){',JS)
open(p,'w').write(s)
