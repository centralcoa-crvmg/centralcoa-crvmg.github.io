"""Gera teste/index.html a partir do index.html oficial + mudanças em teste. Página de teste: só leitura no banco."""
import sys,subprocess
src,dst=sys.argv[1],sys.argv[2];patches=sys.argv[3:]
open(dst,'w').write(open(src).read())
for pt in patches: subprocess.run([sys.executable,pt,dst],check=True)
s=open(dst).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R('<title>Central COA</title>','<title>[TESTE] Central COA</title>\n<meta name="robots" content="noindex">')
R('<div class="banner" id="banner" hidden></div>','<div class="tstbar" style="display:flex;gap:8px 12px;align-items:center;flex-wrap:wrap;background:var(--late-soft);color:var(--fg);border:1px solid var(--late);padding:8px 12px;font:400 13px/1.4 var(--body);border-radius:10px"><b style="background:var(--late);color:#fff;border-radius:6px;padding:2px 8px;font-size:11px;letter-spacing:.07em">BASE DE TESTE</b><span style="flex:1 1 320px">Mudanças em avaliação. Ocorrências, Parâmetros, Monit e Manobras gravam numa área separada do oficial (a liberação em Usuários vale para os dois); o resto fica bloqueado.</span><a href="../" style="color:var(--late);font-weight:600;white-space:nowrap">Ir para o oficial</a></div>\n  <div class="banner" id="banner" hidden></div>')
R('async function rpc(fn,args){','''const RPC_LEITURA=new Set(["molh_login","molh_dados","molh_cam_dados","molh_usuarios_lista","molh_sair","molh_par_limites"]);
async function rpc(fn,args){if(!RPC_LEITURA.has(fn)&&fn!=="molh_rel_acesso"&&!((fn.startsWith("molh_oc_")||fn.startsWith("molh_par_")||fn.startsWith("molh_monit_")||fn.startsWith("molh_cont_"))&&args&&args.p_ambiente==="teste"))throw new Error("BASE_TESTE");return rpcOficial(fn,args);}
async function rpcOficial(fn,args){''')
R('const ERROS={','const ERROS={\n  BASE_TESTE:"Base de teste: nada é gravado aqui. Use o sistema oficial para registrar.",')
# ocorrências: a base de teste grava só na área "teste" do banco
if 'const OC_AMBIENTE="oficial";' in s: s=s.replace('const OC_AMBIENTE="oficial";','const OC_AMBIENTE="teste";')
open(dst,'w').write(s)
