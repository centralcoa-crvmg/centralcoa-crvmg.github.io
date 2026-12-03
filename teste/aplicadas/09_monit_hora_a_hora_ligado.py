"""Mudança (03/12/2026): tabela hora a hora do Monit mostra, em cada hora: minutos operando (motor ligado), minutos acima do
limite e RPM máximo. A coluna "No dia" mostra ligado, acima e máximo do dia. Pedido do usuário."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R('''title="${rot} · ${hh(B.__h)}h · ligado ${Math.round(B.lig/60)} min · acima${lim?" de "+mnNum(lim)+" RPM":" do limite"} ${m} min · máx. ${mnNum(B.max)} RPM"><b>${m} min</b><span>máx ${mnNum(B.max)}</span></td>`;};''',
  '''title="${rot} · ${hh(B.__h)}h · operando ${Math.round(B.lig/60)} min · acima${lim?" de "+mnNum(lim)+" RPM":" do limite"} ${m} min · máx. ${mnNum(B.max)} RPM"><span>oper. ${Math.round(B.lig/60)}</span><b>acima ${m}</b><span>máx ${mnNum(B.max)}</span></td>`;};''')
R('''<td class="dia"><b>${mnHM(tf.exc)} h</b><span>máx ${mnNum(tf.max)}</span></td></tr>`;''','''<td class="dia"><span>oper. ${mnHM(tf.lig)} h</span><b>acima ${mnHM(tf.exc)} h</b><span>máx ${mnNum(tf.max)}</span></td></tr>`;''')
R('''<td class="dia"><b>${mnHM(q.exc)} h</b><span>máx ${mnNum(q.max)}</span></td></tr>`;}}''','''<td class="dia"><span>oper. ${mnHM(q.lig)} h</span><b>acima ${mnHM(q.exc)} h</b><span>máx ${mnNum(q.max)}</span></td></tr>`;}}''')
R('''<th>Frota</th>${HS.map(h=>`<th>${hh(h)}h</th>`).join("")}<th>No dia</th>''','''<th>Frota</th>${HS.map(h=>`<th>${hh(h)}h<br><span style="font-weight:400;text-transform:none">min</span></th>`).join("")}<th>No dia</th>''')
R('''<span>Minutos acima do limite em cada hora e o RPM máximo da hora (só motor ligado)</span>''','''<span>Em cada hora: minutos operando (motor ligado), minutos acima do limite e RPM máximo</span>''')
open(p,'w').write(s)
