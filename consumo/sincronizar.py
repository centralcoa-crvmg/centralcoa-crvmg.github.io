#!/usr/bin/env python3
"""Copia os relatórios de consumo (páginas já geradas) para a Central COA, área Consumo.
Uso (da pasta centralcoa-crvmg.github.io): python3 consumo/sincronizar.py [colhedoras|transbordos|caminhoes ...]
Sem argumento, copia os três. Origem: repositórios irmãos ../consumo-de-colhedora, ../consumo-transbordo, ../consumo-de-caminh-es.
Copia index.html, semana-*.html, semanas.js e logo-crv.png (a página de cada semana continua igual à do repositório de origem)."""
import sys, shutil, glob, os
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(os.path.dirname(AQUI))
FONTES={"colhedoras":"consumo-de-colhedora","transbordos":"consumo-transbordo","caminhoes":"consumo-de-caminh-es"}
for nome in (sys.argv[1:] or FONTES):
    src=os.path.join(RAIZ,FONTES[nome]); dst=os.path.join(AQUI,nome)
    if not os.path.isdir(src): sys.exit(f"Não achei {src}")
    os.makedirs(dst,exist_ok=True)
    for f in glob.glob(os.path.join(dst,"semana-*.html")): os.remove(f)
    arqs=[os.path.join(src,"index.html"),os.path.join(src,"semanas.js"),os.path.join(src,"logo-crv.png")]+sorted(glob.glob(os.path.join(src,"semana-*.html")))
    n=0
    for a in arqs:
        if os.path.exists(a): shutil.copy2(a,dst); n+=1
    print(f"{nome}: {n} arquivos copiados de {FONTES[nome]}")
