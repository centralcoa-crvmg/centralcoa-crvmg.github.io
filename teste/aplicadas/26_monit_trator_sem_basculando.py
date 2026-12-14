"""Aplicada no oficial em 14/12/2026 (pedido do usuário). Monit RPM — trator sempre com o "RPM do motor" dos Parâmetros (1.650), também basculando.
- Pedido do usuário: só a regra de 1.650 para os tratores. O limite próprio do basculamento ("RPM basculhando", 1.250),
  que entrou com a 15 em 04/12/2026, sai do Monit: a leitura em BASCULANDO passa a ser cobrada pelo mesmo RPM do motor do trator.
- Quadro "Limites de RPM dos Parâmetros" perde a coluna "Trator basculando"; o texto explica a regra.
- Nos Parâmetros o campo "RPM basculhando" continua igual (só não é usado no Monit).
- Basculando nunca gera motor ocioso (regra do usuário, 14/12/2026). Já era assim porque o ocioso só conta Estado = PARADA
  (o basculamento vem como Estado BASCULANDO); agora fica explícito: leitura com a Operação "Basculamento" também não conta,
  mesmo se o Estado vier PARADA (mnOcioso, usada nas duas contas de ocioso)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

R('''const mnLimCampo=r=>/colhedora/i.test(r.tipo)?"rpm_colhedora":/transbordo|trator/i.test(r.tipo)?(r.est==="BASCULANDO"?"rpm_basculhando":"rpm_trator"):null;''',
  '''const mnLimCampo=r=>/colhedora/i.test(r.tipo)?"rpm_colhedora":/transbordo|trator/i.test(r.tipo)?"rpm_trator":null;''')
R('''...(temT?[["rpm_trator","Trator","t"],["rpm_basculhando","Trator basculando","t"]]:[])''',
  '''...(temT?[["rpm_trator","Trator","t"]]:[])''')
R('''Trator basculando usa o "RPM basculhando".''',
  '''Trator usa o "RPM do motor" em qualquer situação, também basculando.''')
R('''const mnLimCampo=r=>''',
  '''/* motor ocioso: PARADA com motor ligado; basculando nunca conta (Estado BASCULANDO ou Operação "Basculamento") */
const mnOcioso=x=>x.est==="PARADA"&&x.lig&&!/bascul/i.test(x.motivo||"");
const mnLimCampo=r=>''')
R('''if(L[i].est==="PARADA"&&L[i].lig){let j=i,dur=0;while(j<L.length&&L[j].est==="PARADA"&&L[j].lig){''',
  '''if(mnOcioso(L[i])){let j=i,dur=0;while(j<L.length&&mnOcioso(L[j])){''',2)
open(p,'w').write(s)
