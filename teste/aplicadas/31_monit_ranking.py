"""Aplicada no oficial em 15/12/2026 (pedido do usuário). Monit RPM — quadro "Ranking de RPM e motor ocioso".
- Pedido do usuário: um ranking de RPM e de motor ocioso dentro do Monit RPM.
- Fica logo acima de "Evolução por hora". Dois cartões lado a lado: "Acima do limite de RPM" e "Motor ocioso",
  cada um com posição, nome (clique abre a janela, como no resto do Monit), barra e valor.
- Ranking de: Equipamentos (tipo, frente e limite embaixo do número) ou Operadores (frota principal e frente;
  "Sem Operador" não entra). Ordenar por: % do motor ligado ou horas. Mostrar: 10, 20 ou todos.
- RPM mostra também as horas e o RPM máximo; motor ocioso, as horas e o número de paradas.
- Valor em vermelho: acima do destaque de RPM (média do tipo, ou o "Destacar acima de") ou acima do limite de motor
  ocioso. Usa os filtros de cima (frente, equipamento, dia, hora) e o "Mínimo de motor ligado", como as tabelas.
- Cores das barras iguais às do gráfico por hora (azul = acima do limite, verde = motor ocioso).
- Só na tela, não entra no relatório. As escolhas ficam guardadas no navegador."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

R('''      <section class="mnhr" id="mnHr">''',
  '''      <section class="mnhr" id="mnRk">
        <div class="mnhr-h"><b>Ranking de RPM e motor ocioso</b><span>com os filtros de cima · só na tela, não entra no relatório</span></div>
        <div class="filters mnf">
          <label>Ranking de<select id="mnRkDe"><option value="eq">Equipamentos</option><option value="op">Operadores</option></select></label>
          <label>Ordenar por<select id="mnRkOrd"><option value="pct">% do motor ligado</option><option value="h">Horas</option></select></label>
          <label>Mostrar<select id="mnRkN"><option value="10">10 primeiros</option><option value="20">20 primeiros</option><option value="0">Todos</option></select></label>
        </div>
        <div class="mnrk-g" id="mnRkGraf"></div>
        <p class="note" id="mnRkNota" style="margin:0;font-size:13px;color:var(--muted)"></p>
      </section>
      <section class="mnhr" id="mnHr">''')
R('''.mnhr-ct>b{font-size:14px}''',
  '''.mnhr-ct>b{font-size:14px}.mnrk-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(400px,1fr));gap:10px}.mnrk-c{border:1px solid var(--line);border-radius:10px;padding:8px 12px 6px;background:var(--bg);min-width:0}.mnrk-c>b{display:block;font-size:14px;margin-bottom:4px}.mnrk-c>b .note{font-weight:400;font-size:12px;color:var(--muted)}.mnrk-r{display:grid;grid-template-columns:24px minmax(0,1.2fr) minmax(50px,1fr) auto;align-items:center;gap:10px;padding:5px 0;border-top:1px solid var(--line);font-size:13px}.mnrk-c>b+.mnrk-r{border-top:0}.mnrk-p{color:var(--muted);text-align:right;font-variant-numeric:tabular-nums}.mnrk-n{min-width:0;display:flex;flex-direction:column;align-items:flex-start}.mnrk-n small,.mnrk-v small{color:var(--muted);font-size:11.5px;white-space:nowrap}.mnrk-n small{overflow:hidden;text-overflow:ellipsis;max-width:100%}.mnrk-b{height:8px;background:color-mix(in srgb,var(--line) 70%,transparent);border-radius:4px;overflow:hidden}.mnrk-b i{display:block;height:100%;border-radius:4px}.mnrk-v{text-align:right;display:flex;flex-direction:column;align-items:flex-end;font-variant-numeric:tabular-nums}.mnrk-c button.lk{background:none;border:0;padding:0;font:inherit;font-weight:700;color:var(--sky,#1f6feb);text-decoration:underline;cursor:pointer;text-align:left;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}@media (max-width:560px){.mnrk-g{grid-template-columns:1fr}.mnrk-r{grid-template-columns:18px minmax(0,1fr) 36px auto;gap:7px}}''')
R('''mnHrRender();if($("#mnMaq").open)mnMaqRender();}''',
  '''mnHrRender();mnRkRender();if($("#mnMaq").open)mnMaqRender();}''')
R('''$("#mnMaq").addEventListener("toggle",()=>{if($("#mnMaq").open)mnMaqRender();});''',
  '''$("#mnMaq").addEventListener("toggle",()=>{if($("#mnMaq").open)mnMaqRender();});
/* ranking de RPM e motor ocioso: equipamentos ou operadores, com os filtros de cima e o mínimo de motor ligado */
function mnRkRender(){const box=$("#mnRk");if(!box||!MN.res)return;const g=$("#mnRkGraf"),de=$("#mnRkDe").value,ord=$("#mnRkOrd").value,N=+$("#mnRkN").value||0;
  const {EQ,OP}=MN.res,minAuto=$("#mnMin").value==="",minH=minAuto?mnMinAuto():(+$("#mnMin").value||0)*3600,ocl=(+$("#mnOc").value||10)/100,eqM=de==="eq";
  const base=eqM?[...EQ.entries()]:[...OP.entries()].filter(([k])=>!/^sem operador$/i.test(String(k).trim()));
  const L=base.filter(([,x])=>x.lig>0&&x.lig>=minH),fora=base.filter(([,x])=>x.lig>0&&x.lig<minH).length,fr=v=>String(v||"").replace(/^frente\\s*/i,"F");
  const sub=x=>eqM?`${esc(mnTipoTxt(x.tipo))} · ${esc(fr(x.g))} · limite ${x.limR}`:(x.eqs&&x.eqs.length?`${esc(x.eqs[0].eq)} · ${esc(fr(x.eqs[0].g))}${x.eqs.length>1?` +${x.eqs.length-1}`:""}`:"");
  const nome=k=>eqM?`<button type="button" class="lk" data-mneq="${esc(k)}">${esc(k)}</button>`:`<button type="button" class="lk" data-mnop="${esc(k)}" title="${esc(k)}">${esc(k)}</button>`;
  const lista=(campo,cor,ref,extra)=>{const val=x=>ord==="h"?x[campo]:x[campo]/x.lig;
    let A=L.filter(([,x])=>x[campo]>0).sort((a,b)=>val(b[1])-val(a[1])||b[1][campo]-a[1][campo]);const tot=A.length;if(N)A=A.slice(0,N);
    if(!A.length)return {tot,html:`<p class="hint" style="margin:4px 0 8px">Nenhum ${eqM?"equipamento":"operador"} com tempo ${campo==="exc"?"acima do limite":"de motor ocioso"} nesses filtros.</p>`};
    const mx=Math.max(...A.map(([,x])=>val(x)))||1;
    return {tot,html:A.map(([k,x],i)=>{const p=x[campo]/x.lig,alto=p>ref(x);
      return `<div class="mnrk-r"><span class="mnrk-p">${i+1}</span><span class="mnrk-n">${nome(k)}<small>${sub(x)}</small></span><span class="mnrk-b" title="${mnPct(p)} · ${mnHM(x[campo])} h"><i style="width:${Math.max(2,val(x)/mx*100).toFixed(1)}%;background:${cor}"></i></span><span class="mnrk-v"><b${alto?' style="color:var(--late)"':""}>${ord==="h"?mnHM(x[campo])+" h":mnPct(p)}</b><small>${ord==="h"?mnPct(p):mnHM(x[campo])+" h"} · ${extra(x)}</small></span></div>`;}).join("")};};
  const R1=lista("exc",MN_HR_AC,x=>eqM?mnTol(x.tipo):mnTol(),x=>"máx. "+mnNum(x.max)),R2=lista("oc",MN_HR_OC,()=>ocl,x=>`${x.par||0} parada${x.par===1?"":"s"}`);
  const qt=r=>r.tot?` <span class="note">· ${N&&r.tot>N?N+" de "+r.tot:r.tot} ${eqM?"equip.":"operadores"}</span>`:"";
  g.innerHTML=!L.length?`<p class="hint" style="padding:8px 2px">Nenhum ${eqM?"equipamento":"operador"} com pelo menos ${mnHM(minH)} h de motor ligado nesses filtros.</p>`
    :`<div class="mnrk-c"><b>Acima do limite de RPM${qt(R1)}</b>${R1.html}</div><div class="mnrk-c"><b>Motor ocioso${qt(R2)}</b>${R2.html}</div>`;
  const tolTxt=$("#mnTol").value!==""?"acima de "+$("#mnTol").value+"% (Destacar acima de)":"acima da média do tipo";
  $("#mnRkNota").textContent=`Ordem: ${ord==="h"?"mais horas":"maior % do motor ligado"} primeiro · só entram ${eqM?"equipamentos":"operadores"} com pelo menos ${mnHM(minH)} h de motor ligado (filtro "Mínimo de motor ligado")${fora?`, ${fora} ${fora===1?"ficou":"ficaram"} de fora por ter menos`:""}${eqM?"":' · "Sem Operador" não entra'} · em vermelho: RPM ${tolTxt} e motor ocioso acima de ${mnPct(ocl)} · clique no ${eqM?"número":"nome"} para ver os detalhes.`;}
["#mnRkDe","#mnRkOrd","#mnRkN"].forEach(id=>$(id).addEventListener("change",()=>{try{localStorage.setItem("molh_monit_rk",JSON.stringify({de:$("#mnRkDe").value,ord:$("#mnRkOrd").value,n:$("#mnRkN").value}));}catch(e){}mnRkRender();}));
try{const v=JSON.parse(localStorage.getItem("molh_monit_rk")||"null");if(v){if(["eq","op"].includes(v.de))$("#mnRkDe").value=v.de;if(["pct","h"].includes(v.ord))$("#mnRkOrd").value=v.ord;if(["10","20","0"].includes(v.n))$("#mnRkN").value=v.n;}}catch(e){}''')
open(p,'w').write(s)
