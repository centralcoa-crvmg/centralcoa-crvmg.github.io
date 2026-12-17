"""Em avaliação (17/12/2026, pedido do usuário). Modo TV: "os enunciados estão com uma cor muito leve, precisa melhorar para ter mais destaque".
- Títulos dos quadros em faixa azul-marinho com letra branca (nas duas páginas, para ficarem iguais).
- Rótulos, cabeçalhos de tabela e textos de apoio mais escuros e mais firmes.
- Medidores de disponibilidade: abaixo da meta (80%), arco e número em vermelho; na meta ou acima, arco azul e número verde."""
import sys
p=sys.argv[1];s=open(p).read()
a="</style>\n</head>";assert s.count(a)==1,s.count(a)
assert "#tv .cx>h2{" in s
s=s.replace(a,"""/* Modo TV: títulos e rótulos com mais destaque */
#tv{--tm:#2f4a66}
#tv .cx>h2,#tv .cx>h2.es{background:#0b2a4a;color:#fff;border-bottom:0;font-weight:700}#tv .cx>h2 em{background:#fff;color:#0b2a4a}#tv .cx>h2 .nt{color:#c3d8ee}#tv .cx>h2 svg{filter:brightness(0) invert(1)}
#tv .cx{border-color:#b9cbde}#tv th,#tv .mo2 thead th{color:#0b2a4a;font-weight:700}#tv .mo2 thead th:first-child{color:#1f6fd1}
#tv .mo2 td:first-child{color:#0b2a4a;font-weight:600}#tv .kp div{border-color:#b9cbde}#tv .kp span{color:#0b2a4a;font-weight:600}
#tv .nn small,#tv .gz p small{font-weight:600}#tv .fs h3{font-size:1.2em}#tv .gh .c span{color:#2f4a66;font-weight:600}
"""+a)
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
R('fill="none" stroke="#1f6fd1" stroke-width="15" pathLength="100"','fill="none" stroke="${x.p<.8?"#c23a3a":"#1f6fd1"}" stroke-width="15" pathLength="100"')
R('</svg><b class="${tvCor(x.p)}">${tvN(x.p*100,1)}%</b></div><p>','</svg><b class="${x.p<.8?"al":"vd"}">${tvN(x.p*100,1)}%</b></div><p>')
open(p,"w").write(s)
