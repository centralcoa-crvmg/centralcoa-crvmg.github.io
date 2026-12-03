"""Mudança (03/12/2026): layout, etapa 1 — cara mais profissional sem mexer na lógica das telas.
- Barra superior azul-marinho com a marca (símbolo + "Central COA"), relógio e menu do usuário (iniciais, nome, perfil;
  Trocar senha e Sair dentro do menu).
- Menu lateral agrupado por área, com ícones: Poeira (Painel, Registrar, Histórico), Frota (Monit RPM),
  Segurança (Ocorrências), Configuração (Cadastros, Usuários). Grupo sem nenhuma aba liberada some.
  No celular e em tela estreita (< 1024 px) o menu abre pelo botão ☰ e fecha ao escolher a tela.
- Cabeçalho de página (área + título) no topo de cada tela; o título repetido da seção some, a explicação fica.
- Títulos sem caixa alta (IBM Plex Sans), cartões com sombra leve, botões com estado ao passar o mouse.
- Tela de login com a marca. Ícone da aba do navegador com o símbolo.
- Tema escuro por padrão (pedido do usuário em 03/12/2026); "Tema claro"/"Tema escuro" no menu do usuário, lembrado no navegador (molh_tema).
Os botões do menu continuam sendo #tabs button[data-v] (mesmos ids), então aba(), allowed() e as permissões não mudam."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)

def ic(d,w=18):
    return f'<svg width="{w}" height="{w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
IC={
 "painel":'<rect x="4" y="4" width="6" height="8" rx="1.5"/><rect x="4" y="16" width="6" height="4" rx="1.5"/><rect x="14" y="12" width="6" height="8" rx="1.5"/><rect x="14" y="4" width="6" height="4" rx="1.5"/>',
 "registrar":'<circle cx="12" cy="12" r="9"/><path d="M9 12h6M12 9v6"/>',
 "historico":'<path d="M12 8v4l2.5 2.5"/><path d="M3.05 11a9 9 0 1 1 .5 4"/><path d="M3 4v5h5"/>',
 "monit":'<path d="M5.6 18.4a9 9 0 1 1 12.8 0"/><path d="M12 13l3.5-3.5"/><circle cx="12" cy="13" r="1.2"/>',
 "ocorrencias":'<rect x="3" y="6" width="12" height="12" rx="2"/><path d="M15 10l5-3v10l-5-3z"/>',
 "cadastros":'<path d="M13 5h8M13 9h5M13 15h8M13 19h5"/><rect x="3" y="4" width="6" height="6" rx="1"/><rect x="3" y="14" width="6" height="6" rx="1"/>',
 "usuarios":'<circle cx="9" cy="8" r="3.5"/><path d="M3 20v-1a5 5 0 0 1 5-5h2a5 5 0 0 1 5 5v1"/><path d="M16 4.2a3.5 3.5 0 0 1 0 6.6M21 20v-1a5 5 0 0 0-3-4.6"/>',
 "menu":'<path d="M4 7h16M4 12h16M4 17h16"/>',
 "seta":'<path d="M6 9l6 6 6-6"/>',
 "sol":'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
 "lua":'<path d="M12 3a7.5 7.5 0 1 0 9 9 7 7 0 0 1-9-9z"/>',
 "senha":'<circle cx="8" cy="15" r="4"/><path d="M10.8 12.2 19 4M16 7l3 3"/>',
 "sair":'<path d="M14 8V6a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h7a2 2 0 0 0 2-2v-2"/><path d="M9 12h12M18 9l3 3-3 3"/>',
}
def MARCA(w):
    return (f'<svg width="{w}" height="{w}" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#1f6fd1"/>'
            '<circle cx="16" cy="16" r="8.5" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-dasharray="40 13.4" transform="rotate(35 16 16)"/>'
            '<circle cx="16" cy="16" r="3" fill="#9fd0ff"/></svg>')
FAV=MARCA(32).replace(' aria-hidden="true"','').replace(' width="32" height="32"',' xmlns="http://www.w3.org/2000/svg"').replace('#','%23').replace('"',"'")

# ---------- ícone da aba do navegador ----------
R('<link rel="preconnect" href="https://fonts.googleapis.com">',f'''<link rel="icon" href="data:image/svg+xml,{FAV}">
<meta name="theme-color" content="#061a2e">
<script>/* tema escuro por padrão; o claro fica no menu do usuário */try{{document.documentElement.dataset.theme=localStorage.getItem("molh_tema")||"dark";}}catch(e){{document.documentElement.dataset.theme="dark";}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">''')

# ---------- barra superior + menu lateral ----------
i=s.index('<header>\n'); j=s.index('</header>\n')+len('</header>\n')
s=s[:i]+f'''<header class="topbar">
  <div class="tb">
    <button class="navbtn" id="navBtn" type="button" aria-label="Abrir menu" aria-controls="side" aria-expanded="false">{ic(IC["menu"],22)}</button>
    <div class="brand"><span class="mark">{MARCA(30)}</span><h1>Central COA</h1></div>
    <span class="clock" id="clock"></span>
    <span class="who" id="who" hidden>
      <button class="ubtn" id="uMenuBtn" type="button" aria-haspopup="true" aria-expanded="false" aria-controls="uMenu"><span class="av" id="whoAv"></span><span class="uinfo"><span id="whoName"></span><span class="role acc" id="whoRole"></span></span>{ic(IC["seta"],16)}</button>
      <div class="umenu" id="uMenu" hidden><div class="uhead" id="whoHead"></div>
        <button class="mi" id="bTema" type="button"><span class="ic-sol">{ic(IC["sol"])}</span><span class="ic-lua">{ic(IC["lua"])}</span><span id="bTemaTx">Tema claro</span></button>
        <button class="mi" id="bSenha" type="button">{ic(IC["senha"])}Trocar senha</button><button class="mi" id="bSair" type="button">{ic(IC["sair"])}Sair</button></div>
    </span>
  </div>
</header>
<aside class="side" id="side">
  <nav id="tabs" hidden aria-label="Menu">
    <div class="navgrp"><div class="navlbl">Poeira</div>
      <button data-v="painel" aria-current="true">{ic(IC["painel"])}<span>Painel</span></button>
      <button data-v="registrar" id="tabReg" hidden>{ic(IC["registrar"])}<span>Registrar</span></button>
      <button data-v="historico">{ic(IC["historico"])}<span>Histórico</span></button>
    </div>
    <div class="navgrp"><div class="navlbl">Frota</div>
      <button data-v="monit" id="tabMonit">{ic(IC["monit"])}<span>Monit RPM</span></button>
    </div>
    <div class="navgrp"><div class="navlbl">Segurança</div>
      <button data-v="ocorrencias" id="tabOc" hidden>{ic(IC["ocorrencias"])}<span>Ocorrências</span></button>
    </div>
    <div class="navgrp"><div class="navlbl">Configuração</div>
      <button data-v="cadastros" id="tabCad" hidden>{ic(IC["cadastros"])}<span>Cadastros</span></button>
      <button data-v="usuarios" id="tabUsr" hidden>{ic(IC["usuarios"])}<span>Usuários</span></button>
    </div>
  </nav>
</aside>
<div class="sidebg" id="sideBg"></div>
'''+s[j:]

# ---------- cabeçalho de página ----------
R('''  <div id="vApp" hidden style="display:contents">''','''  <div id="vApp" hidden style="display:contents">
  <div class="pghead" id="pgHead"><div><div class="pg-area" id="pgGrupo"></div><h1 id="pgTit"></h1></div></div>''')

# ---------- login com a marca ----------
R('''  <section id="vLogin" class="sec login" hidden>
    <h2>Entrar</h2>''',f'''  <section id="vLogin" class="sec login" hidden>
    <div class="loginbrand">{MARCA(48)}<div><div class="lb-t">Central COA</div><div class="lb-s">Controle de poeira, frota e ocorrências</div></div></div>
    <h2>Entrar</h2>''')

# ---------- estilos ----------
CSS='''<style>
/* ===== Layout etapa 1 (03/12/2026): barra superior, menu lateral, cabeçalho de página, login ===== */
:root{--sidew:244px;--toph:58px;--sombra:0 1px 2px rgba(13,34,56,.06),0 1px 3px rgba(13,34,56,.05)}
@media (prefers-color-scheme: light){:root:not([data-theme="dark"]){--bg:#f2f6fa;--line:#d5e1ed;--surface-2:#e8f0f8}}
:root[data-theme="light"]{--bg:#f2f6fa;--line:#d5e1ed;--surface-2:#e8f0f8}
h2{font-family:var(--body);font-weight:600;font-size:17px;letter-spacing:0;text-transform:none}
.ovbox h2{font-size:19px}
.kpi,.card,.tablebox,.form,.trip,.fcol,.mini,.tl,.chbox,.empty{box-shadow:var(--sombra)}
.kpi{padding:14px 16px}.kpi .lbl{font-size:11.5px;font-weight:600}.kpi .val{font-size:32px}
.btn{transition:background-color .15s,border-color .15s,filter .15s}
.btn:not(.ghost):not(.danger):not(:disabled):hover{filter:brightness(.92)}
.btn.ghost:not(:disabled):hover{background:var(--water-soft)}
.btn.danger:not(.armed):not(:disabled):hover{background:var(--late-soft)}
/* barra superior */
header.topbar{background:var(--navy);color:var(--navy-fg);position:sticky;top:env(safe-area-inset-top,0px);z-index:15;box-shadow:0 2px 10px rgba(5,15,30,.18)}
.tb{height:var(--toph);display:flex;align-items:center;gap:12px;padding:0 max(16px,env(safe-area-inset-right,0px)) 0 max(16px,env(safe-area-inset-left,0px))}
.tb .brand{display:flex;align-items:center;gap:10px;flex-wrap:nowrap;min-width:0}
.tb .brand h1{font:600 18px/1 var(--body);letter-spacing:.01em;text-transform:none;margin:0;white-space:nowrap}
.mark{display:inline-flex;flex:none}.mark svg,.loginbrand svg{display:block;flex:none}
.tb .clock{font-family:var(--mono);font-size:12.5px;opacity:.7;margin-left:auto;white-space:nowrap}
.navbtn{display:none;background:none;border:0;color:var(--navy-fg);padding:6px;border-radius:8px;cursor:pointer;margin-left:-6px}
.navbtn:hover{background:rgba(255,255,255,.1)}
.who{position:relative;margin-left:0;display:flex;flex-wrap:nowrap}
.ubtn{display:flex;align-items:center;gap:10px;background:none;border:0;color:var(--navy-fg);padding:4px 8px 4px 4px;border-radius:10px;cursor:pointer;font:inherit}
.ubtn:hover,.ubtn[aria-expanded="true"]{background:rgba(255,255,255,.1)}
.av{width:32px;height:32px;border-radius:50%;background:var(--sky);color:#0b2a4a;display:flex;align-items:center;justify-content:center;font:600 13px var(--body);flex:none}
.uinfo{display:flex;flex-direction:column;align-items:flex-start;line-height:1.2;text-align:left}
.uinfo #whoName{font-size:13.5px;font-weight:600;max-width:190px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.who .uinfo .role{font-size:10.5px;letter-spacing:.07em;text-transform:uppercase;opacity:.75;background:none;color:inherit;padding:0;border-radius:0}
.umenu{position:absolute;right:0;top:calc(100% + 8px);background:var(--surface);color:var(--fg);border:1px solid var(--line);border-radius:12px;box-shadow:0 12px 32px rgba(5,15,30,.2);padding:6px;min-width:220px;z-index:40;display:flex;flex-direction:column}
.uhead{padding:8px 10px 10px;border-bottom:1px solid var(--line);margin-bottom:4px;font-size:13px;color:var(--muted);line-height:1.35}
.uhead b{display:block;color:var(--fg);font-size:14px}
.mi{display:flex;align-items:center;gap:10px;background:none;border:0;color:var(--fg);font:500 14px var(--body);padding:9px 10px;border-radius:8px;cursor:pointer;text-align:left}
.mi:hover{background:var(--surface-2)}.mi svg{color:var(--muted)}.mi>span[class^="ic-"]{display:inline-flex}
:root[data-theme="dark"] .ic-lua,:root:not([data-theme="dark"]) .ic-sol{display:none!important}
/* menu lateral */
.side{display:none}
body.app .side{display:block;position:fixed;left:0;top:calc(var(--toph) + env(safe-area-inset-top,0px));bottom:0;width:var(--sidew);background:var(--surface);border-right:1px solid var(--line);overflow-y:auto;z-index:14;padding:16px 12px calc(16px + env(safe-area-inset-bottom,0px)) max(12px,env(safe-area-inset-left,0px))}
.side nav{display:flex;flex-direction:column;gap:16px;overflow:visible}
.navgrp{display:flex;flex-direction:column;gap:2px}
.navlbl{font-size:11px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);padding:0 10px 4px}
.side nav button{display:flex;align-items:center;gap:11px;width:100%;background:none;border:0;border-radius:8px;color:var(--fg);opacity:1;font:500 14.5px var(--body);padding:9px 10px;cursor:pointer;text-align:left;position:relative;white-space:nowrap}
.side nav button svg{flex:none;color:var(--muted)}
.side nav button:hover{background:var(--surface-2)}
.side nav button[aria-current="true"]{background:var(--water-soft);color:var(--water);font-weight:600}
.side nav button[aria-current="true"] svg{color:var(--water)}
.side nav button[aria-current="true"]::before{content:"";position:absolute;left:-12px;top:8px;bottom:8px;width:3px;border-radius:0 3px 3px 0;background:var(--water)}
body.app main,body.app .assinatura-jv{margin-left:var(--sidew)}
.sidebg{display:none}
/* cabeçalho de página */
.pghead{display:flex;align-items:flex-end;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:-8px}
.pg-area{font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--water)}
.pghead h1{margin:2px 0 0;font:600 26px/1.2 var(--body);letter-spacing:-.01em;color:var(--fg)}
#v-registrar>.sec-head:first-child>h2,#v-historico>.sec-head:first-child>h2,#v-monit>.sec-head:first-child>h2,#v-ocorrencias>.sec-head:first-child>h2,#v-usuarios>.sec-head:first-child>h2{display:none}
/* login */
.login{margin-top:56px}
.loginbrand{display:flex;align-items:center;gap:14px;margin-bottom:8px}
.loginbrand .lb-t{font:700 24px/1.15 var(--body);color:var(--fg)}
.loginbrand .lb-s{color:var(--muted);font-size:14px}
.login .form{box-shadow:0 12px 32px rgba(13,34,56,.09);padding:20px}
#fLogin .actions{flex-direction:column;align-items:stretch}#lBtn{padding:11px}
/* tela estreita: menu abre pelo botão */
@media (max-width:1023px){
  body.app .navbtn{display:inline-flex}
  body.app main,body.app .assinatura-jv{margin-left:0}
  body.app .side{width:min(280px,86vw);z-index:18;transform:translateX(-105%);visibility:hidden;transition:transform .2s ease,visibility 0s linear .2s}
  body.app.navaberta .side{transform:none;visibility:visible;transition:transform .2s ease;box-shadow:10px 0 30px rgba(5,15,30,.25)}
  body.app.navaberta .sidebg{display:block;position:fixed;left:0;right:0;bottom:0;top:calc(var(--toph) + env(safe-area-inset-top,0px));background:rgba(5,15,30,.45);z-index:17}
  .uinfo{display:none}
}
@media (max-width:600px){.tb .clock{display:none}.tb{gap:8px}.who{margin-left:auto}.pghead h1{font-size:22px}}
@media (prefers-reduced-motion:reduce){body.app .side{transition:none!important}}
/* tabela de usuários: com o menu lateral a área ficou mais estreita; campos com largura mínima e rolagem lateral */
#uTable td:first-child{white-space:nowrap}#uTable td:first-child input{width:150px;min-width:0;vertical-align:middle}#uTable td{padding:9px 8px}#uTable input[data-f="senha"]{min-width:0!important;width:150px}
#uTable select{width:128px;min-width:0;padding-right:4px}#uTable td{padding:9px 6px}#uTable th{padding:9px 6px}
</style>
</head>'''
R('</style>\n</head>','</style>\n'+CSS)

# ---------- comportamento ----------
R('function tela(v){VIEWS.forEach(x=>$("#"+x).hidden=x!==v);','function tela(v){VIEWS.forEach(x=>$("#"+x).hidden=x!==v);document.body.classList.toggle("app",v==="vApp");if(v!=="vApp")lyNavFechar();')
R('$("#whoName").textContent=perfil.nome;$("#whoRole").textContent=PAPEL[perfil.papel]||perfil.papel;',
  '$("#whoName").textContent=perfil.nome;$("#whoRole").textContent=PAPEL[perfil.papel]||perfil.papel;lyQuem();')
R('document.querySelectorAll("#tabs button").forEach(b=>b.setAttribute("aria-current",b.dataset.v===v?"true":"false"));',
  'document.querySelectorAll("#tabs button").forEach(b=>b.setAttribute("aria-current",b.dataset.v===v?"true":"false"));lyPagina(v);')
R('tela("vApp");aba(location.hash.slice(1));','lyGrupos();tela("vApp");aba(location.hash.slice(1));')
JS=r'''
/* ===== layout (etapa 1): menu lateral, cabeçalho da página e menu do usuário ===== */
const LY_PAG={painel:["Poeira","Painel de molhagem"],registrar:["Poeira","Registrar saída de frota"],historico:["Poeira","Histórico de molhagens"],
  monit:["Frota","Monit: RPM e motor ocioso"],ocorrencias:["Segurança","Ocorrências de vídeo"],cadastros:["Configuração","Cadastros"],usuarios:["Configuração","Usuários"]};
const LY_TIT=document.title;
function lyPagina(v){const p=LY_PAG[v]||["",""];$("#pgGrupo").textContent=p[0];$("#pgTit").textContent=p[1];document.title=p[1]?p[1]+" · "+LY_TIT:LY_TIT;}
/* grupo do menu sem nenhuma tela liberada some */
function lyGrupos(){document.querySelectorAll("#tabs .navgrp").forEach(g=>{g.hidden=![...g.querySelectorAll("button[data-v]")].some(b=>!b.hidden);});}
function lyIniciais(n){const p=String(n||"").trim().split(/\s+/).filter(Boolean);return ((p[0]||"?")[0]+(p.length>1?p[p.length-1][0]:"")).toUpperCase();}
function lyQuem(){if(!perfil)return;$("#whoAv").textContent=lyIniciais(perfil.nome);$("#whoHead").innerHTML="<b>"+esc(perfil.nome)+"</b>"+esc(PAPEL[perfil.papel]||perfil.papel);}
function lyMenu(abrir){$("#uMenu").hidden=!abrir;$("#uMenuBtn").setAttribute("aria-expanded",abrir?"true":"false");}
function lyTemaTx(){$("#bTemaTx").textContent=document.documentElement.dataset.theme==="dark"?"Tema claro":"Tema escuro";}
$("#bTema").addEventListener("click",()=>{const t=document.documentElement.dataset.theme==="dark"?"light":"dark";document.documentElement.dataset.theme=t;store.set("molh_tema",t);lyTemaTx();});
lyTemaTx();
function lyNavFechar(){document.body.classList.remove("navaberta");$("#navBtn").setAttribute("aria-expanded","false");}
$("#uMenuBtn").addEventListener("click",e=>{e.stopPropagation();lyMenu($("#uMenu").hidden);});
$("#uMenu").addEventListener("click",e=>{if(e.target.closest(".mi"))lyMenu(false);});
document.addEventListener("click",e=>{if(!$("#uMenu").hidden&&!e.target.closest("#who"))lyMenu(false);});
$("#navBtn").addEventListener("click",()=>{const ab=!document.body.classList.contains("navaberta");document.body.classList.toggle("navaberta",ab);$("#navBtn").setAttribute("aria-expanded",ab?"true":"false");});
$("#sideBg").addEventListener("click",lyNavFechar);
$("#tabs").addEventListener("click",e=>{if(e.target.closest("button[data-v]")){lyNavFechar();window.scrollTo(0,0);}});
document.addEventListener("keydown",e=>{if(e.key!=="Escape")return;if(!$("#uMenu").hidden)lyMenu(false);if(document.body.classList.contains("navaberta"))lyNavFechar();});
'''
R('function allowed(){',JS+'function allowed(){')
open(p,'w').write(s)
