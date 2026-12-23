"""Em avaliação (23/12/2026, pedido do usuário): "na hora de lançar a saída do almoço quero que abra uma janela com o horário de agora e confirmar".
- Saiu / Voltou (almoço e intervalo) abrem uma janela: quem é, o que está lançando, a hora de agora já preenchida (pode mudar) e os botões Confirmar e Cancelar. Só grava ao confirmar.
- Clicar numa hora já lançada abre a mesma janela, com a hora gravada, e o botão Apagar (no lugar da caixinha de texto).
- Na volta, a janela mostra a hora de saída e quanto tempo vai dar; passou de 1 hora aparece em vermelho."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
R('''  if(d.tnmarca){const r=byId(TN.linhas,+d.id),fim=d.tnmarca.endsWith("_fim"),n=d.tnmarca.startsWith("alm")?"almoço":"intervalo";await tnGravar("marcar",{id:+d.id,campo:d.tnmarca,quando:new Date().toISOString()},`${r.nome.split(" ")[0]}: ${fim?"voltou do "+n:"saiu para o "+n} às ${fmtHM(new Date())}.`);return;}''',
  '''  if(d.tnmarca||d.tnh){const k=d.tnmarca||d.tnh,r=byId(TN.linhas,+d.id),fim=k.endsWith("_fim"),n=k.startsWith("alm")?"almoço":"intervalo",ja=!!r[k];
    const j=await tnJanela(r,k,ja?tnHM(r[k]):fmtHM(new Date()),ja);if(!j)return;
    if(j.acao==="apagar"){await tnGravar("marcar",{id:r.id,campo:k,quando:""},"Horário apagado.");return;}
    const q=tnHora(j.hora);if(!q){setMsg("#mbMsg","Hora inválida. Use HH:MM, por exemplo 11:30.",true);return;}
    await tnGravar("marcar",{id:r.id,campo:k,quando:q.toISOString()},ja?"Horário corrigido.":`${r.nome.split(" ")[0]}: ${fim?"voltou do "+n:"saiu para o "+n} às ${fmtHM(q)}.`);return;}''')
R('''  if(d.tnh){const r=byId(TN.linhas,+d.id),v=prompt(`Hora (HH:MM) para ${r.nome}. Deixe vazio para apagar.`,tnHM(r[d.tnh]));if(v===null)return;if(!v.trim()){await tnGravar("marcar",{id:r.id,campo:d.tnh,quando:""},"Horário apagado.");return;}const q=tnHora(v);if(!q){setMsg("#mbMsg","Hora inválida. Use HH:MM, por exemplo 11:30.",true);return;}await tnGravar("marcar",{id:r.id,campo:d.tnh,quando:q.toISOString()},"Horário corrigido.");return;}
''','')
R("function tnHora(hm){",r'''/* janela para confirmar a hora de saída / volta */
function tnJanela(r,k,hora,ja){return new Promise(ok=>{let dl=$("#tnDlg");if(!dl){dl=document.createElement("dialog");dl.id="tnDlg";dl.className="tn-dlg";document.body.appendChild(dl);}
  const fim=k.endsWith("_fim"),n=k.startsWith("alm")?"Almoço":"Intervalo",ini=fim?r[k.replace("_fim","_ini")]:null;
  dl.innerHTML=`<form method="dialog"><h3>${ja?"Corrigir":fim?"Volta do":"Saída para o"} ${n.toLowerCase()}</h3><p class="tn-dq"><b>${esc(r.nome)}</b><span>${esc(TN_A[r.area])}${r.frota?" · "+esc(r.frota):""} · matrícula ${esc(r.matricula)}</span></p>
    ${ini?`<p class="note" style="margin:0">Saiu às <b>${tnHM(ini)}</b>.</p>`:""}<label class="tn-dl">Hora<input type="time" id="tnDlH" value="${hora}" required></label><p class="tn-dd" id="tnDlD" aria-live="polite"></p>
    <div class="actions"><button class="btn" value="ok" id="tnDlOk">Confirmar</button><button class="btn ghost" value="cancelar" formnovalidate>Cancelar</button>${ja?'<button class="btn ghost danger" value="apagar" formnovalidate>Apagar</button>':""}</div></form>`;
  const h=dl.querySelector("#tnDlH"),dd=dl.querySelector("#tnDlD"),mostra=()=>{if(!ini){dd.textContent="";return;}const q=tnHora(h.value||"");if(!q){dd.textContent="";return;}const m=(q-new Date(ini))/6e4;dd.textContent=m<0?"A volta tem de ser depois da saída.":`${n}: ${fmtDur(m)}${m>TN_MAX?" (passou de 1 hora)":""}`;dd.className="tn-dd"+(m<0||m>TN_MAX?" tn-x-atr":"");};
  h.addEventListener("input",mostra);mostra();
  dl.onclose=()=>{const v=dl.returnValue;ok(v==="ok"&&h.value?{acao:"ok",hora:h.value}:v==="apagar"?(confirm("Apagar este horário?")?{acao:"apagar"}:null):null);};
  dl.returnValue="";dl.showModal();setTimeout(()=>dl.querySelector("#tnDlOk").focus(),0);});}
function tnHora(hm){''')
R("#mbAlertas{position:fixed;","""#tnDlg{border:1px solid var(--line);border-radius:14px;background:var(--surface);color:var(--fg);padding:22px 24px;width:min(420px,calc(100vw - 32px));box-shadow:0 18px 50px rgba(0,0,0,.5)}#tnDlg::backdrop{background:rgba(3,10,20,.6)}#tnDlg h3{margin:0 0 10px;font:700 20px var(--display)}
#tnDlg .tn-dq{display:grid;gap:2px;margin:0 0 10px}#tnDlg .tn-dq span{color:var(--muted);font-size:13.5px}#tnDlg .tn-dl{display:grid;gap:6px;margin:12px 0 4px;font-size:13px;color:var(--muted)}#tnDlg .tn-dl input{font:700 28px var(--display);padding:8px 12px;width:220px}#tnDlg .tn-x-atr{color:var(--late);font-weight:700}#tnDlg .tn-dd{min-height:20px;margin:4px 0 10px;font-size:14px;color:var(--muted)}#tnDlg .actions{display:flex;gap:8px;flex-wrap:wrap}#tnDlg .danger{color:var(--late);border-color:var(--late)}
#mbAlertas{position:fixed;""")
open(p,"w").write(s)
