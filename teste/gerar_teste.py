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
R('<div class="banner" id="banner" hidden></div>','<div style="background:#b3261e;color:#fff;padding:8px 16px;font:600 14px/1.4 system-ui,sans-serif;border-radius:8px">BASE DE TESTE — mudanças em avaliação. Aqui nada é gravado: registrar, editar e cadastrar ficam bloqueados. Só a aba Ocorrências grava, numa área de teste separada que não aparece no sistema oficial (a liberação da aba na tela Usuários vale para os dois). O sistema oficial é <a href="../" style="color:#fff">este link</a>.</div>\n  <div class="banner" id="banner" hidden></div>')
R('async function rpc(fn,args){','''const RPC_LEITURA=new Set(["molh_login","molh_dados","molh_cam_dados","molh_usuarios_lista","molh_sair"]);
async function rpc(fn,args){if(!RPC_LEITURA.has(fn)&&!(fn.startsWith("molh_oc_")&&args&&args.p_ambiente==="teste"))throw new Error("BASE_TESTE");return rpcOficial(fn,args);}
async function rpcOficial(fn,args){''')
R('const ERROS={','const ERROS={\n  BASE_TESTE:"Base de teste: nada é gravado aqui. Use o sistema oficial para registrar.",')
# ocorrências: a base de teste grava só na área "teste" do banco
if 'const OC_AMBIENTE="oficial";' in s: s=s.replace('const OC_AMBIENTE="oficial";','const OC_AMBIENTE="teste";')
open(dst,'w').write(s)
