#!/usr/bin/env python3
"""Evolução semanal do consumo — Central COA, Relatórios › Consumo › Evolução semanal (por frota; layout aprovado em 08/12/2026).
Lê as páginas semana-*.html de consumo/colhedoras, consumo/transbordos e consumo/caminhoes (dados em `const D=`)
e grava consumo/evolucao/index.html a partir de modelo.html (dados em __DADOS__).
Roda sozinho no fim do consumo/sincronizar.py; à mão (da raiz do repositório): python3 consumo/evolucao/gerar.py"""
import re, json, glob, os, datetime
AQUI = os.path.dirname(os.path.abspath(__file__))
CONSUMO = os.path.dirname(AQUI)  # pasta consumo/
TIPOS = {
    "colhedoras": dict(nome="Colhedoras", un="L/h", base="horas", cons="lh", meta_k="meta_lh", maior_melhor=False, rpm_lim="2.000", grupo="Frente"),
    "transbordos": dict(nome="Transbordos", un="L/h", base="horas", cons="lh", meta_k="meta_lh", maior_melhor=False, rpm_lim="1.650", grupo="Frente"),
    "caminhoes": dict(nome="Caminhões", un="km/L", base="km", cons="kml", meta_k="meta_kml", maior_melhor=True, rpm_lim="2.000", grupo="Modelo"),
}

def dados(arq):
    s = open(arq, encoding="utf-8").read()
    m = re.search(r"const D\s*=\s*(\{.*?\});\s*\n", s, re.S)
    return json.loads(m.group(1)) if m else None

def r(v, n=4):
    return None if v is None else round(v, n)

def semana(tipo, cfg, arq):
    D = dados(arq)
    ini, fim = re.search(r"semana-(\d{4}-\d{2}-\d{2})_(\d{4}-\d{2}-\d{2})\.html", arq).groups()
    K = D["K"]
    exc_i = D.get("exc_i", len(D["rpm"]) - 1)
    # frota -> grupo (frente ou modelo), pela tabela da página
    grupo_de, frotas = {}, []
    for g in D["tabela"]:
        nome = g["grupo"].title().replace("Fh", "FH").replace("Fmx", "FMX") if tipo == "caminhoes" else g["grupo"].title()
        for l in g["linhas"]:
            grupo_de[str(l["frota"])] = nome
            frotas.append(dict(f=str(l["frota"]), g=nome, cons=l.get(cfg["cons"]), meta=l.get("meta", K.get(cfg["meta_k"])),
                               lt=l.get("lt"), litros=l.get("litros"), base=l.get(cfg["base"]), oc=None, rpm=None))
    # ocioso e RPM por frota e por grupo, a partir do detalhe por operador (motor ligado, ocioso, acima do limite)
    lig, oc, x = {}, {}, {}
    for eq, ops in D["det"].items():
        lig[eq] = sum(o["lig"] for o in ops); oc[eq] = sum(o["oc"] for o in ops); x[eq] = sum(o.get("x", 0) for o in ops)
    for fr in frotas:
        if lig.get(fr["f"]):
            fr["oc"] = oc[fr["f"]] / lig[fr["f"]]; fr["rpm"] = x[fr["f"]] / lig[fr["f"]]
    for fr in frotas:
        for k in ("cons", "lt", "oc", "rpm"): fr[k] = r(fr[k])
    gl = {}
    for eq in lig:
        g = grupo_de.get(eq)
        if g:
            a = gl.setdefault(g, [0, 0, 0]); a[0] += lig[eq]; a[1] += oc[eq]; a[2] += x[eq]
    rpm_g = {}
    for b in D["rpm_frente"]:
        nome = b["l"]
        rpm_g[nome] = sum(v for k, v in b.items() if k.startswith("b") and int(k[1:]) >= exc_i)
    grupos = []
    for f in D["frentes"]:
        nome = f["l"]
        a = gl.get(nome)
        grupos.append(dict(g=nome, cons=r(f.get(cfg["cons"])), meta=r(f.get("meta", K.get(cfg["meta_k"]))), lt=r(f.get("lt")),
                           litros=f.get("litros"), oc=r(a[1] / a[0]) if a and a[0] else None,
                           rpm=r(rpm_g.get(nome)) if nome in rpm_g else (r(a[2] / a[0]) if a and a[0] else None)))
    d0 = datetime.date.fromisoformat(ini); d1 = datetime.date.fromisoformat(fim)
    return dict(ini=ini, fim=fim, rot=f"{d0:%d/%m}–{d1:%d/%m}", litros=K["litros"], base=K.get(cfg["base"]), ton=K.get("ton"),
                cons=r(K.get(cfg["cons"])), meta=K.get(cfg["meta_k"]), lt=r(K.get("lt")), oc=r(K.get("pct_oc")),
                oc_h=r(K.get("horas_oc"), 2), rpm=r(sum(b["v"] for b in D["rpm"][exc_i:])), frotas_n=K.get("frotas"),
                grupos=grupos, frotas=frotas)

def main():
    out = dict(gerado=datetime.date.today().strftime("%d/%m/%Y"), tipos={})
    for tipo, cfg in TIPOS.items():
        arqs = sorted(glob.glob(os.path.join(CONSUMO, tipo, "semana-*.html")))
        sem = [semana(tipo, cfg, a) for a in arqs]
        out["tipos"][tipo] = dict(cfg, semanas=sem)
        print(f"{tipo}: {len(sem)} semanas ({sem[0]['rot']} a {sem[-1]['rot']})" if sem else f"{tipo}: nenhuma semana")
    modelo = open(os.path.join(AQUI, "modelo.html"), encoding="utf-8").read()
    js = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(AQUI, "index.html"), "w", encoding="utf-8").write(modelo.replace("__DADOS__", js))
    print("index.html gerado,", len(js) // 1024, "KB de dados")

if __name__ == "__main__":
    main()
