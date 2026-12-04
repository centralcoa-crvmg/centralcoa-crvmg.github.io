"""Mudança (04/12/2026): Frota › Abastecimento — abre dentro da Central COA o projeto "Abastecimento da Frota"
(https://juliagusmao-crv.github.io/abastecimento/, repositório e Firebase de juliagusmao-crv, que continuam dela).
O projeto tem login próprio (Firebase, usuário e senha). Acesso na Central COA por liberação de usuário
(molh_usuarios.rel_abastecimento; tela Usuários, coluna Relatórios, caixa "Abastecimento")."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
def ic(d):return f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
TANQUE='<path d="M4 20V6a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v14"/><path d="M3 20h12"/><path d="M6 14h6"/><path d="M9 7v4"/>'
R('<button data-v="monit" id="tabMonit">',f'<button data-v="abastecimento" id="tabAbast" hidden>{ic(TANQUE)}<span>Abastecimento</span></button>\n      <button data-v="monit" id="tabMonit">')
R('if(relPode("excessos"))v.push("excessos");','if(relPode("excessos"))v.push("excessos");if(relPode("abastecimento"))v.push("abastecimento");')
R('$("#tabUsr").hidden=!canAdmin();$("#tabOc").hidden=!ocPode();','$("#tabUsr").hidden=!canAdmin();$("#tabOc").hidden=!ocPode();$("#tabAbast").hidden=!relPode("abastecimento");')
R('lyGrupos();}','$("#tabAbast").hidden=!relPode("abastecimento");lyGrupos();}')
R('const rel=v.startsWith("consumo-")?v.slice(8):v==="excessos"?"excessos":null;','const rel=v.startsWith("consumo-")?v.slice(8):v==="excessos"||v==="abastecimento"?v:null;')
R('function relAbrir(t){const url=REL_BASE+t+"/",','function relAbrir(t){const url=t==="abastecimento"?"https://juliagusmao-crv.github.io/abastecimento/#geral":REL_BASE+t+"/",')
R('const REL_NOTA={','const REL_NOTA={abastecimento:"Nível de combustível e autonomia da frota (projeto Abastecimento da Frota). Tem login próprio: entre com o usuário e a senha desse sistema.",')
R('const LY_PAG={','const LY_PAG={abastecimento:["Frota","Abastecimento da frota"],')
R('["consumo","excessos"].map(t=>','["consumo","excessos","abastecimento"].map(t=>')
R('> ${t==="consumo"?"Consumo":"Excessos"}</label>','> ${t==="consumo"?"Consumo":t==="excessos"?"Excessos":"Abastecimento"}</label>')
R('nome=t==="consumo"?"Consumo":"Excessos";','nome=t==="consumo"?"Consumo":t==="excessos"?"Excessos":"Abastecimento";')
open(p,'w').write(s)
