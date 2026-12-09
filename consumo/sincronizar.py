#!/usr/bin/env python3
"""Copia os relatórios de consumo (páginas já geradas) para a Central COA, área Consumo.
Uso (da pasta centralcoa-crvmg.github.io): python3 consumo/sincronizar.py [colhedoras|transbordos|caminhoes ...]
Sem argumento, copia os quatro (colhedoras, transbordos, caminhoes, excessos). Origem: repositórios irmãos ../consumo-de-colhedora, ../consumo-transbordo, ../consumo-de-caminh-es.
Copia as páginas da pasta principal (*.html, *.js, *.png); excessos = painel de excessos de velocidade (index.html e evolucao.html) (a página de cada semana continua igual à do repositório de origem).
Depois de copiar colhedoras, transbordos ou caminhões, refaz a Evolução semanal do consumo (consumo/evolucao/index.html)."""
import sys, shutil, glob, os
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(os.path.dirname(AQUI))
FONTES={"colhedoras":"consumo-de-colhedora","transbordos":"consumo-transbordo","caminhoes":"consumo-de-caminh-es","excessos":"excesso-de-velocidade"}
for nome in (sys.argv[1:] or FONTES):
    src=os.path.join(RAIZ,FONTES[nome]); dst=os.path.join(AQUI,nome)
    if not os.path.isdir(src): sys.exit(f"Não achei {src}")
    os.makedirs(dst,exist_ok=True)
    for f in glob.glob(os.path.join(dst,"semana-*.html")): os.remove(f)
    arqs=sorted(glob.glob(os.path.join(src,"*.html"))+glob.glob(os.path.join(src,"*.js"))+glob.glob(os.path.join(src,"*.png")))
    n=0
    for a in arqs:
        if os.path.exists(a): shutil.copy2(a,dst); n+=1
    print(f"{nome}: {n} arquivos copiados de {FONTES[nome]}")
if set(sys.argv[1:] or FONTES) & {"colhedoras","transbordos","caminhoes"}:
    import runpy
    runpy.run_path(os.path.join(AQUI,"evolucao","gerar.py"),run_name="__main__")
