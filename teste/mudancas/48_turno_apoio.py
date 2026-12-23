"""Em avaliação (23/12/2026, pedido do usuário): "acrescente o apoio (esse do apoio não terá uma frota pois estão de stand by)".
- Turno: nova área **Apoio** (depois do Preparo de solo), para operadores em stand-by: a grade de lançamento só tem matrícula e nome (sem frota); na lista e no relatório a frota aparece como "Stand-by".
- Almoço, intervalo, aviso de 1 hora, relatório e planilha valem para o Apoio como para as outras áreas.
Banco: área 'apoio' em manob_turno (supabase/manobras_turno_lote.sql, aplicado)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
R('const TN_A={pipa:"Pipa",prancha:"Prancha",comboio:"Comboio",cacamba:"Caçamba",preparo:"Preparo de solo"}','const TN_A={pipa:"Pipa",prancha:"Prancha",comboio:"Comboio",cacamba:"Caçamba",preparo:"Preparo de solo",apoio:"Apoio"},TN_SF=a=>a==="apoio"')
R('tnFrotasDe(a);const fl=a==="preparo"?"Trator":"Frota";','tnFrotasDe(a);const fl=a==="preparo"?"Trator":"Frota",sf=TN_SF(a);')
R('<div class="tn-gd"><div class="tn-gh"><span>#</span><span>Matrícula</span><span>Operador</span><span>${fl} (opcional)</span></div>','<div class="tn-gd${sf?" tn-gd-sf":""}"><div class="tn-gh"><span>#</span><span>Matrícula</span><span>Operador</span>${sf?"":`<span>${fl} (opcional)</span>`}</div>')
R('<span class="tn-gn" id="tnGn${i}">${tnGNome(l)}</span><input data-tng="frota" data-i="${i}" list="tnFrotas" autocomplete="off" value="${esc(l.frota)}" aria-label="${fl} da linha ${i+1}"></div>','<span class="tn-gn" id="tnGn${i}">${tnGNome(l)}</span>${sf?"":`<input data-tng="frota" data-i="${i}" list="tnFrotas" autocomplete="off" value="${esc(l.frota)}" aria-label="${fl} da linha ${i+1}">`}</div>')
R('<th>${a==="preparo"?"Trator":"Frota"}</th>','<th>${a==="preparo"?"Trator":TN_SF(a)?"":"Frota"}</th>')
R('<td>${esc(r.frota||"—")}</td><td>${cel(r,"alm_ini")}</td>','<td>${TN_SF(r.area)?\'<span class="note">Stand-by</span>\':esc(r.frota||"—")}</td><td>${cel(r,"alm_ini")}</td>')
R('const L=a==="preparo"?[]:','const L=a==="preparo"||TN_SF(a)?[]:')
# Enter na matrícula do apoio pula para a próxima linha (não há frota)
R('''const i=+e.target.dataset.i,nx=g==="mat"?`[data-tng="frota"][data-i="${i}"]`:`[data-tng="mat"][data-i="${i+1}"]`''','''const i=+e.target.dataset.i,nx=g==="mat"&&!TN_SF(TN.grade)?`[data-tng="frota"][data-i="${i}"]`:`[data-tng="mat"][data-i="${i+1}"]`''')
# relatório: frota do apoio = Stand-by
R('''<td>${esc(r.frota||"—")}</td>${cel(r.alm_ini,r.alm_fim)}''','''<td>${TN_SF(r.area)?'<span class="note">Stand-by</span>':esc(r.frota||"—")}</td>${cel(r.alm_ini,r.alm_fim)}''')
R("#mbAlertas{position:fixed;","#v-manobras .tn-gd-sf .tn-gh,#v-manobras .tn-gd-sf .tn-gl{grid-template-columns:28px 150px 1fr}#v-manobras .tn-tb thead tr:first-child th:nth-child(3){width:96px}\n#mbAlertas{position:fixed;")
R('''.join("")||'<span class="note">Trabalhando</span>'}''','''.join("")||(TN_SF(r.area)?'<span class="note">Em stand-by</span>':'<span class="note">Trabalhando</span>')}''')
open(p,"w").write(s)
