"""23/12/2026, pedido do usuário: "dentro da manobra tem o tempo previsto, pode retirar do oficial".
- Lançar e Alterar manobra deixam de pedir o tempo previsto (some a escolha 30 min, 1h, 2h... e o campo em minutos); a manobra é salva sem prazo.
- Sem prazo, não aparece "Atrasada" nem o alerta de prazo vencido. O resto do código fica, sem efeito (nenhuma manobra do oficial tinha prazo gravado)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
R('''    <div><div class="mb-lb">Tempo previsto da manobra</div>${mbChips("prazo",[[30,"30 min"],[60,"1h"],[120,"2h"],[180,"3h"],[240,"4h"],[360,"6h"]],v.prazo_min)}</div>
''','')
R('''${mbCampo("prazo_min","Tempo previsto, em minutos",v.prazo_min,'type="number" min="5" max="2880" step="5" inputmode="numeric" placeholder="Ex.: 90"')}''','')
R('''      const pz=+v.prazo_min;if(F.k==="lancar"&&!pz){setMsg("#mbMsg","Informe o tempo previsto da manobra.",true);return;}if(v.prazo_min&&!(pz>=5&&pz<=2880)){setMsg("#mbMsg","O tempo previsto vai de 5 minutos a 48 horas.",true);return;}
      if(pz&&F.k==="lancar")mbPedeNotif();}''','''}''')
open(p,"w").write(s)
