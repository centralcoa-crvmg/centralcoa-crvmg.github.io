"""Mudança (04/12/2026): área **Relatórios** no menu, com Consumo (Colhedoras, Transbordos, Caminhões) e Excessos (velocidade).
Cada item abre, dentro da Central COA, o relatório que já existia (mesmo gerador e visual), copiado para consumo/<tipo>/
por consumo/sincronizar.py (excessos = painel de excessos de velocidade, com a página de evolução).
Acesso por liberação de usuário, separado para Consumo e para Excessos (molh_usuarios.rel_consumo / rel_excessos,
supabase/relatorios_acesso.sql): ninguém tem acesso automático; o administrador marca na tela Usuários, coluna Relatórios."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
def ic(d):return f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
BOMBA='<path d="M4 20V6a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v14"/><path d="M3 20h12"/><path d="M6 9h6"/><path d="M14 11h2a2 2 0 0 1 2 2v3a1.5 1.5 0 0 0 3 0V8l-3-3"/>'
VELOC='<path d="M5.6 18.4a9 9 0 1 1 12.8 0"/><path d="M12 13l4-5"/><circle cx="12" cy="13" r="1.2"/><path d="M7 13h1M16 13h1M12 7v1"/>'
R('''    <div class="navgrp"><div class="navlbl">Fadiga</div>''',f'''    <div class="navgrp"><div class="navlbl">Relatórios</div>
      <div class="navsub" id="navSubCons">Consumo</div>
      <button data-v="consumo-colhedoras" id="tabConsCol" hidden>{ic(BOMBA)}<span>Colhedoras</span></button>
      <button data-v="consumo-transbordos" id="tabConsTra" hidden>{ic(BOMBA)}<span>Transbordos</span></button>
      <button data-v="consumo-caminhoes" id="tabConsCam" hidden>{ic(BOMBA)}<span>Caminhões</span></button>
      <div class="navsub" id="navSubExc">Excessos</div>
      <button data-v="excessos" id="tabExc" hidden>{ic(VELOC)}<span>Velocidade</span></button>
    </div>
    <div class="navgrp"><div class="navlbl">Fadiga</div>''')
R('''  <section id="v-usuarios" class="sec" hidden>''','''  <section id="v-relatorio" class="sec" hidden>
    <div class="sec-head"><span class="note" id="relNota"></span><a class="btn ghost small" id="relAbrir" target="_blank" rel="noopener" style="margin-left:auto">Abrir em tela cheia</a></div>
    <iframe id="relFrame" title="Relatório" loading="lazy"></iframe>
  </section>

  <section id="v-usuarios" class="sec" hidden>''')
R('</style>\n</head>','''#relFrame{display:block;width:100%;height:calc(100vh - 210px);min-height:560px;border:1px solid var(--line);border-radius:var(--r);background:#fff;box-shadow:var(--sombra,none)}
#v-relatorio .sec-head{align-items:center}
.navsub{font-size:12px;font-weight:600;color:var(--muted);padding:6px 10px 2px 12px}
</style>
</head>''')
# permissões e telas
R('''function allowed(){const v=["painel","historico","monit"];''','''function allowed(){const v=["painel","historico","monit"];if(relPode("consumo"))v.push("consumo-colhedoras","consumo-transbordos","consumo-caminhoes");if(relPode("excessos"))v.push("excessos");''')
R('''$("#tabUsr").hidden=!canAdmin();$("#tabOc").hidden=!ocPode();''','''$("#tabUsr").hidden=!canAdmin();$("#tabOc").hidden=!ocPode();["#tabConsCol","#tabConsTra","#tabConsCam","#navSubCons"].forEach(x=>$(x).hidden=!relPode("consumo"));["#tabExc","#navSubExc"].forEach(x=>$(x).hidden=!relPode("excessos"));''')
R('''  if(v==="usuarios")carregarUsuarios();if(v==="ocorrencias")ocCarregar();}''','''  if(v==="usuarios")carregarUsuarios();if(v==="ocorrencias")ocCarregar();
  const rel=v.startsWith("consumo-")?v.slice(8):v==="excessos"?"excessos":null;$("#v-relatorio").hidden=!rel;if(rel)relAbrir(rel);}''')
R('''const LY_PAG={''','''const LY_PAG={"consumo-colhedoras":["Relatórios · Consumo","Consumo das colhedoras"],"consumo-transbordos":["Relatórios · Consumo","Consumo dos transbordos"],"consumo-caminhoes":["Relatórios · Consumo","Consumo dos caminhões"],excessos:["Relatórios · Excessos","Excessos de velocidade"],''')
# tela Usuários: coluna Relatórios
R('<th>Ocorrências</th>','<th>Ocorrências</th><th>Relatórios</th>')
R('''      <td data-l="Nova senha provisória">''','''      <td data-l="Relatórios">${["consumo","excessos"].map(t=>`<label style="display:flex;flex-direction:row;align-items:center;gap:6px;white-space:nowrap;margin:0 0 4px;font-weight:500"><input type="checkbox" data-relac="${u.id}:${t}"${u["rel_"+t]?" checked":""} style="width:auto;min-width:0;margin:0;flex:none"> ${t==="consumo"?"Consumo":"Excessos"}</label>`).join("")}</td>
      <td data-l="Nova senha provisória">''')
JS=r'''/* ===== Relatórios (consumo e excessos de velocidade) dentro da Central COA, por liberação de usuário ===== */
const REL_BASE=(location.pathname.includes("/teste/")?"../":"")+"consumo/";
const REL_NOTA={colhedoras:"Relatório semanal de consumo de combustível. Escolha a semana no topo do relatório.",transbordos:"Relatório semanal de consumo de combustível. Escolha a semana no topo do relatório.",caminhoes:"Relatório semanal de consumo de combustível. Escolha a semana no topo do relatório.",excessos:"Painel de excessos de velocidade, com filtros de período, grupo e turno. A evolução semana a semana abre pelo botão do painel."};
function relPode(t){return !!perfil&&!!perfil["rel_"+t];}
function relAbrir(t){const url=REL_BASE+t+"/",f=$("#relFrame");$("#relAbrir").href=url;$("#relNota").textContent=REL_NOTA[t]||"";
  if(f.dataset.tipo!==t){f.dataset.tipo=t;f.src=url;}}
$("#uTable").addEventListener("change",async e=>{const c=e.target.closest("[data-relac]");if(!c)return;const [id,t]=c.dataset.relac.split(":"),lib=c.checked,u=usuarios.find(x=>String(x.id)===id);c.disabled=true;
  try{await rpc("molh_rel_acesso",{p_token:token,p_usuario_id:+id,p_tipo:t,p_liberar:lib});if(u)u["rel_"+t]=lib;const eu=u&&String(u.id)===String(perfil.id),nome=t==="consumo"?"Consumo":"Excessos";
    if(eu){perfil["rel_"+t]=lib;["#tabConsCol","#tabConsTra","#tabConsCam","#navSubCons"].forEach(x=>$(x).hidden=!relPode("consumo"));["#tabExc","#navSubExc"].forEach(x=>$(x).hidden=!relPode("excessos"));lyGrupos();}
    setMsg("#uMsg",(lib?"Relatório de "+nome+" liberado para ":"Relatório de "+nome+" retirado de ")+(u?u.nome:"usuário")+(lib?(eu?". Já aparece para você.":". Aparece no próximo acesso."):"."));}
  catch(err){c.checked=!lib;setMsg("#uMsg",msgErr(err),true);}finally{c.disabled=false;}});
function allowed(){'''
R('function allowed(){',JS)
open(p,'w').write(s)
