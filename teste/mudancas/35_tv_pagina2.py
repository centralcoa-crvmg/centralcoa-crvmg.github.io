"""Em avaliação (16/12/2026, pedido do usuário). **Modo TV, página 2**: densidade por frente e controle de poeira.
- As duas páginas revezam a cada 2 minutos. Setas ou 1/2 trocam na hora; os botões aparecem ao mexer o mouse.
- Página 1 fica como está. Página 2: densidade (exportação do CHB "Entrada de Cana por Hora") e poeira (mesmas contas do Painel, pointInfo).
- Densidade = t líquidas por viagem, pela hora de ENTRADA do caminhão (o CHB põe os sem tara todos na hora 00:00). Sem tara: bruto menos 35 t, com *.
- Frente pela fazenda (molh_monit_pesagem, `supabase/tv_pesagem.sql`): informada à mão, disponibilidade de agora, ENTRADA DE CANA e histórico de local.
  Duas frentes na mesma fazenda (F3 e F11 na 9305) aparecem juntas. Fazenda sem frente vira linha própria e avisa no rodapé.
- 16/12/2026, pedido do usuário: "retire a frente 20, pois já parou". Sai das duas páginas (TV_PARADAS); para voltar, é só tirar o número da lista.
  O total da moagem continua com a cana que ela entregou no dia. Na densidade, se entrar cana dela, a linha volta a aparecer.
- "Importar pesagem (CHB)" nos botões do Modo TV lê o .xlsx e guarda para todos (no teste, separado do oficial)."""
import sys
p=sys.argv[1];s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

CSS="""
/* Modo TV: folga na lista de parados (tempos como 36d 19h) e no rodapé */
#tv .pr .ls td{font-size:.9em;padding:0 .14em}#tv .pr .ls th{padding:.15em .14em}#tv .tf{gap:1.2em;font-size:.84em}
/* Modo TV, página 2 */
#tv .th .pg{display:flex;gap:.4em;align-self:center;margin-left:.4em}#tv .th .pg i{width:.7em;height:.7em;border-radius:50%;background:#2c4c6e}#tv .th .pg i.on{background:#5fa8f0}
#tv .tc.en{animation:tvEn .5s ease-out}@keyframes tvEn{from{opacity:0}to{opacity:1}}@media (prefers-reduced-motion:reduce){#tv .tc.en{animation:none}}
#tv .p2{flex:1;min-height:0;display:grid;grid-template-columns:minmax(0,59fr) minmax(0,41fr);gap:.7em}
#tv .dc{display:grid;gap:.6em;flex:none}#tv .dc>div{background:#fff;border:1px solid var(--tl);border-radius:.6em;padding:.7em .75em .75em;min-width:0}#tv .dc h3{margin:0;font:700 1.25em/1.1 var(--body);text-transform:none;letter-spacing:0;color:inherit;white-space:nowrap}
#tv .dc .g{font:700 2.8em/1.15 var(--display);font-variant-numeric:tabular-nums;white-space:nowrap;margin:.06em 0 .1em}#tv .dc .g small{font-size:.4em;font-weight:600;margin-left:.12em;color:var(--tm)}
#tv .dc .ec{position:relative;height:.6em;border-radius:.3em;background:var(--s2)}#tv .dc .ec i{position:absolute;left:0;top:0;bottom:0;border-radius:.3em;background:var(--az)}#tv .dc .ec i.b{background:var(--vm)}#tv .dc .ec u{position:absolute;top:-.25em;bottom:-.25em;width:.16em;background:var(--nv)}
#tv .dc p{margin:.5em 0 0;font-size:.95em;line-height:1.25;color:var(--tm);white-space:nowrap}#tv .dc p b{color:var(--nv)}
#tv .dc .ge{background:var(--nv);border-color:var(--nv);color:#fff}#tv .dc .ge .g small,#tv .dc .ge p{color:#c3d8ee}#tv .dc .ge p b{color:#fff}#tv .dc .ge .ec{background:#24486d}#tv .dc .ge .ec i{background:#5fa8f0}#tv .dc .ge .ec i.b{background:#ff8d8d}#tv .dc .ge .ec u{background:#fff}
#tv .cx>h2 .nt{margin-left:auto;font-weight:500;font-size:.85em;color:var(--tm)}
#tv .mp{flex:1;min-height:0;display:grid;grid-template-columns:6.4em repeat(10,minmax(0,1fr));gap:.3em;padding:.5em .7em .6em}#tv .mp .lb{display:flex;align-items:center;font-size:1.15em;font-weight:700;white-space:nowrap}#tv .mp .hh{text-align:center;font-size:1.05em;font-weight:600;color:var(--tm);align-self:end}#tv .mp .hh.u{color:var(--az);font-weight:700}
#tv .mp .ln{position:relative;grid-column:2/-1}#tv .mp .ln svg{position:absolute;inset:0;width:100%;height:100%}#tv .mp .ln b{position:absolute;transform:translate(-50%,-135%);font-size:1.2em;font-variant-numeric:tabular-nums;white-space:nowrap}#tv .mp .ln i{position:absolute;width:.75em;height:.75em;border-radius:50%;transform:translate(-50%,-50%);background:var(--az);border:.14em solid #fff}#tv .mp .ln i.b{background:var(--vm)}#tv .mp .ln .rf{position:absolute;left:0;right:0;border-top:.12em dashed #8eaac6}#tv .mp .ln .rf span{position:absolute;right:0;bottom:.05em;font-size:.9em;color:var(--tm)}
#tv .mp .cl{border-radius:.35em;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.05;min-height:0;background:#f5f8fc;color:#b3c5d8}#tv .mp .cl b{font:700 1.65em/1 var(--display);font-variant-numeric:tabular-nums}#tv .mp .cl small{font-size:.82em;margin-top:.15em;opacity:.85;white-space:nowrap}
#tv .mp .a1{background:#dceaf8;color:var(--nv)}#tv .mp .a2{background:#b5d4f3;color:var(--nv)}#tv .mp .a3{background:#1f6fd1;color:#fff}#tv .mp .b1{background:#f8dddd;color:#8f2424}#tv .mp .b2{background:#c23a3a;color:#fff}
#tv .lgd{display:flex;gap:1.1em;padding:0 .8em .55em;font-size:.92em;color:var(--tm);white-space:nowrap}#tv .lgd i{display:inline-block;width:1em;height:.8em;border-radius:.2em;margin-right:.3em;vertical-align:-.05em}
#tv .up{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));flex:none}#tv .up>div{padding:.45em .7em .5em;border-left:1px solid var(--tl);min-width:0;white-space:nowrap}#tv .up>div:first-child{border-left:0}#tv .up span{display:block;font-size:.95em;color:var(--tm)}#tv .up b{font:700 1.7em/1.1 var(--display);font-variant-numeric:tabular-nums}
#tv .pk{display:grid;grid-template-columns:repeat(4,1fr);flex:none;border-bottom:1px solid var(--tl)}#tv .pk>div{padding:.45em .3em .5em;text-align:center;border-left:1px solid var(--tl)}#tv .pk>div:first-child{border-left:0}#tv .pk b{display:block;font:700 2.5em/1 var(--display)}#tv .pk b small{font-size:.5em;font-weight:600;color:var(--tm)}#tv .pk span{font-size:.95em;color:var(--tm)}
#tv .pp{flex:1;min-height:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:minmax(0,1fr);gap:.55em;padding:.6em;background:#f2f6fa}#tv .pz{--ct:var(--ok);--cb:#2fa763;--cs:#dcf2e4;background:#fff;border:1px solid #a9d8bb;border-radius:.6em;padding:.5em .8em;display:flex;flex-direction:column;justify-content:space-evenly;min-width:0;min-height:0}
#tv .pz.late{--ct:var(--vm);--cb:#c23a3a;--cs:#f8dddd;border-color:#e3a3a3}#tv .pz.warn{--ct:var(--am);--cb:#e5a93a;--cs:#fbefd6;border-color:#ecd096}#tv .pz.chuva{--ct:var(--az);--cb:#5fa8f0;--cs:#dceaf8;border-color:#a9cdf0}
#tv .pz .l1{display:flex;align-items:center;gap:.5em;white-space:nowrap}#tv .pz .l1 b{font-size:1.14em;line-height:1.15;overflow:hidden;text-overflow:ellipsis}#tv .pz .l1 small{font-size:.85em;color:var(--tm)}#tv .pz .l1 em{margin-left:auto;font:700 .8em/1 var(--body);background:var(--cs);color:var(--ct);border-radius:1em;padding:.38em .7em}
#tv .pz .l2{white-space:nowrap;color:var(--tm);font-size:.88em;line-height:1.05}#tv .pz .l2 b{font:700 2.3em/1 var(--display);color:var(--ct);margin-right:.2em;font-variant-numeric:tabular-nums}
#tv .pz u{display:block;height:.6em;border-radius:.3em;background:var(--s2);overflow:hidden}#tv .pz u i{display:block;height:100%;border-radius:.3em;background:var(--cb)}
#tv .pz dl{margin:0;display:grid;grid-template-columns:auto minmax(0,1fr);gap:.12em .55em;font-size:.92em;line-height:1.2;white-space:nowrap}#tv .pz dt{color:var(--tm)}#tv .pz dd{margin:0;font-weight:600;overflow:hidden;text-overflow:ellipsis}#tv .pz dd span{font-weight:400;color:var(--tm)}
</style>
</head>"""
i=s.index("#tv{position:fixed");j=s.index("</style>\n</head>",i);s=s[:j].rstrip("\n")+CSS+s[j+len("</style>\n</head>"):]

# cabeçalho, botões e revezamento
R('<div class="th"><h1>Central COA</h1><div class="hr"></div></div>','<div class="th"><h1>Central COA</h1><div class="pg" aria-hidden="true"><i class="on"></i><i></i></div><div class="hr"></div></div>')
R('<div class="ctl"><button data-tv="f">Tela cheia</button>','<div class="ctl"><button data-tv="p">Trocar de página</button><button data-tv="i">Importar pesagem (CHB)</button><button data-tv="f">Tela cheia</button>')
R('if(e.key==="f"||e.key==="F"){e.preventDefault();tvCmd("f");}','if(e.key==="f"||e.key==="F"){e.preventDefault();tvCmd("f");}else if(e.key==="ArrowRight"||e.key==="ArrowLeft")tvPagina(TV.pag===1?2:1);else if(e.key==="1"||e.key==="2")tvPagina(+e.key);')
R('  tvRelogio();tvBuscar().then(tvDesenha);}\nfunction tvSair(){if(!TV.el)return;','''  TV.pag=1;tvReveza();tvRelogio();tvBuscar().then(tvDesenha);}
const TV_PARADAS=[20]; /* frentes que já pararam: não aparecem na TV */
const TV_TROCA=2*60000; /* as páginas revezam a cada 2 minutos */
function tvReveza(){clearInterval(TV.t3);TV.t3=setInterval(()=>tvPagina(TV.pag===1?2:1,true),TV_TROCA);}
function tvPagina(n,auto){if(!TV.el||n===TV.pag)return;TV.pag=n;if(!auto)tvReveza();
  TV.el.querySelectorAll(".pg i").forEach((x,i)=>x.classList.toggle("on",i===n-1));tvDesenha();
  const c=TV.el.querySelector(".tc");c.classList.remove("en");void c.offsetWidth;c.classList.add("en");}
function tvSair(){if(!TV.el)return;clearInterval(TV.t3);''')
R('function tvCmd(c){if(c==="f"){','function tvCmd(c){if(c==="p")return tvPagina(TV.pag===1?2:1);if(c==="i")return tvImportar();if(c==="f"){')
R('function tvDesenha(){if(!TV.el)return;const c=tvCana()','function tvDesenha(){if(!TV.el)return;if(TV.pag===2)return tvPag2();const c=tvCana()')
R('  try{await tvMonit();TV.mnErro=null;}','  try{TV.pes=await rpc("molh_monit_pesagem",{p_token:token,p_ambiente:OC_AMBIENTE});TV.pesErro=null;}catch(e){TV.pesErro=msgErr(e);}\n  try{await tvMonit();TV.mnErro=null;}')

R('F=D.frentes.filter(f=>f.f!==4||f.t>0)','F=D.frentes.filter(f=>(f.f!==4||f.t>0)&&!TV_PARADAS.includes(f.f))')
R('const M=(P.dados&&P.dados.maquinas)||[];','const M=((P.dados&&P.dados.maquinas)||[]).filter(m=>!TV_PARADAS.includes(m.fr));')
R('const L=M.L.filter(x=>x.tp===tp),A=','const L=M.L.filter(x=>x.tp===tp&&!TV_PARADAS.includes(Number(x.fr))),A=')
# as linhas sem número são as da Frente 20, que parou
R('...((P.dados.avisos||[]).map(','...((P.dados.avisos||[]).filter(a=>!(TV_PARADAS.includes(20)&&/^Transbordos: 5 linha/.test(a))).map(')

JS=r"""/* ===== Modo TV, página 2: densidade por frente e controle de poeira ===== */
const TV_TARA=35000,TV_DMIN=67; /* tara usada em quem ainda não saiu (kg) e densidade mínima (t), a mesma cor da página 1 */
function tvDens(){const P=TV.pes;if(!P||!(P.dados||[]).length)return null;const rel=Date.parse(P.relatorio_em),dia=mnDiaKey(rel),mapa=P.frentes||{};
  /* frentes que dividem uma fazenda viram um grupo só (ex.: 3 e 11) */
  const pai={},raiz=x=>pai[x]===x?x:raiz(pai[x]);Object.values(mapa).forEach(a=>{a.forEach(f=>{if(pai[f]==null)pai[f]=f;});a.slice(1).forEach(f=>{pai[raiz(f)]=raiz(a[0]);});});
  const membros={};Object.keys(pai).forEach(f=>{const r=raiz(f);(membros[r]=membros[r]||[]).push(+f);});const nome=faz=>{const a=mapa[faz]||[];return a.length?membros[raiz(a[0])].sort((x,y)=>x-y):null;};
  const G={},semFr=new Set(),L=[];
  P.dados.forEach(x=>{const e=new Date(x.e);if(mnDiaKey(e.getTime())!==dia)return;const a=nome(x.faz),k=a?a.join(" e "):"Faz. "+x.faz;if(!a)semFr.add(x.faz);L.push({h:e.getHours(),e:e.getTime(),k,ord:a?a[0]:900,v:x.v,t:(x.b-(x.t||TV_TARA))/1000,est:!x.t});});
  Object.values(membros).forEach(a=>{a.sort((x,y)=>x-y);G[a.join(" e ")]={k:a.join(" e "),ord:a[0],L:[]};});L.forEach(x=>{(G[x.k]=G[x.k]||{k:x.k,ord:x.ord,L:[]}).L.push(x);});
  const med=A=>A.length?{d:A.reduce((s,x)=>s+x.t,0)/A.length,n:A.length,est:A.some(x=>x.est),ab:A.filter(x=>x.t<TV_DMIN).length}:null;
  const ult=new Date(rel).getHours(),h0=Math.max(0,ult-9),hs=[...Array(10)].map((_,i)=>h0+i);
  Object.keys(G).forEach(k=>{if(!G[k].L.length&&k.split(" e ").every(f=>TV_PARADAS.includes(+f)))delete G[k];});
  return {rel,hoje:dia===mnDiaKey(Date.now()),hs,ult,L:L.sort((a,b)=>b.e-a.e),G:Object.values(G).sort((a,b)=>a.ord-b.ord).map(g=>({k:g.k,d:med(g.L),H:hs.map(h=>med(g.L.filter(x=>x.h===h)))})),T:med(L),TH:hs.map(h=>med(L.filter(x=>x.h===h))),semFr:[...semFr]};}
function tvPag2(){const D=tvDens(),z=tvPoeira(),hh=h=>String(h).padStart(2,"0")+"h",as=d=>d.est?"*":"",f=[];let h;
  if(!D)h=tvCx("Densidade por frente",TV.pesErro?"Não deu para carregar as pesagens: "+TV.pesErro:TV.dEm?"Nenhuma pesagem importada. Mexa o mouse e use “Importar pesagem (CHB)”.":"Carregando…");
  else{const fr=k=>/^Faz/.test(k)?k:k.includes(" e ")?"Frentes "+k:"Frente "+k,pos=t=>Math.max(0,Math.min(100,(t-50)/35*100));
    const cart=(n,d,c)=>`<div class="${c}"><h3>${esc(n)}</h3>${d?`<div class="g${d.d<TV_DMIN&&!c?" al":""}">${tvN(d.d,1)}${as(d)}<small>t</small></div><div class="ec"><i class="${d.d<TV_DMIN?"b":""}" style="width:${pos(d.d).toFixed(1)}%"></i><u style="left:${pos(TV_DMIN).toFixed(1)}%"></u></div><p><b>${d.n}</b> ${d.n===1?"viagem":"viagens"}<br><b>${d.ab}</b> abaixo de ${TV_DMIN} t</p>`:`<div class="g" style="color:#8eaac6">—</div><div class="ec"></div><p>nenhuma entrada<br>no dia</p>`}</div>`;
    const cor=d=>d.d<63?"b2":d.d<TV_DMIN?"b1":d.d<71?"a1":d.d<76?"a2":"a3",cel=d=>d?`<div class="cl ${cor(d)}"><b>${tvN(d.d,1)}${as(d)}</b><small>${d.n} ${d.n===1?"viagem":"viagens"}</small></div>`:'<div class="cl">·</div>';
    const vs=D.TH.filter(Boolean).map(d=>d.d),lo=Math.min(TV_DMIN,...vs)-1.5,hi=Math.max(TV_DMIN,...vs)+3.5,y=t=>100-(t-lo)/(hi-lo)*100,x=i=>(i+.5)/10*100,pts=D.TH.map((d,i)=>d?[x(i),y(d.d),d]:null).filter(Boolean);
    h=`<div class="dc" style="grid-template-columns:repeat(${D.G.length+1},minmax(0,1fr))">${cart("Geral",D.T,"ge")}${D.G.map(g=>cart(fr(g.k),g.d,"")).join("")}</div>
    <div class="cx" style="flex:1"><h2>Densidade por hora de entrada<span class="nt">toneladas por viagem</span></h2>
    <div class="mp" style="grid-template-rows:minmax(0,2.1fr) auto repeat(${D.G.length},minmax(0,1fr))"><div class="lb">Geral</div><div class="ln"><div class="rf" style="top:${y(TV_DMIN).toFixed(1)}%"><span>${TV_DMIN} t</span></div><svg viewBox="0 0 100 100" preserveAspectRatio="none"><polyline points="${pts.map(p=>p[0].toFixed(2)+","+p[1].toFixed(2)).join(" ")}" fill="none" stroke="#1f6fd1" stroke-width="3" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>${pts.map(p=>`<i class="${p[2].d<TV_DMIN?"b":""}" style="left:${p[0].toFixed(2)}%;top:${p[1].toFixed(2)}%"></i><b class="${p[2].d<TV_DMIN?"al":""}" style="left:${p[0].toFixed(2)}%;top:${p[1].toFixed(2)}%">${tvN(p[2].d,1)}${as(p[2])}</b>`).join("")}</div>
    <div></div>${D.hs.map(n=>`<div class="hh${n===D.ult?" u":""}">${hh(n)}</div>`).join("")}${D.G.map(g=>`<div class="lb">${esc(fr(g.k).replace("Frentes","Fr."))}</div>${g.H.map(cel).join("")}`).join("")}</div>
    <div class="lgd"><span><i style="background:#c23a3a"></i>abaixo de 63</span><span><i style="background:#f8dddd"></i>63 a 67</span><span><i style="background:#dceaf8"></i>67 a 71</span><span><i style="background:#b5d4f3"></i>71 a 76</span><span><i style="background:#1f6fd1"></i>76 ou mais</span><span>* tem viagem sem tara, conta com ${TV_TARA/1000} t</span></div></div>
    <div class="cx" style="flex:none"><h2>Últimas pesagens</h2><div class="up">${D.L.slice(0,6).map(p=>`<div><span>${tvHora(p.e)} · ${/^Faz/.test(p.k)?esc(p.k):"F"+esc(p.k)}</span><b class="${p.t<TV_DMIN?"al":""}">${tvN(p.t,1)}${p.est?"*":""} t</b><span>${p.v}</span></div>`).join("")}</div></div>`;
    const vel=Date.now()-D.rel;f.push(["Pesagem: relatório do CHB das "+tvHora(D.rel)+(vel>18e5?" (há "+tvDur(vel)+")":""),vel>18e5]);if(D.semFr.length)f.push(["Fazenda sem frente: "+D.semFr.join(", "),true]);if(TV.pesErro)f.push(["Pesagem: "+TV.pesErro,true]);}
  f.push(["Poeira: mesmos dados do Painel",false]);if(TV.msg)f.push(TV.msg);
  TV.el.querySelector(".tc").innerHTML=`<div class="p2"><div class="co">${h}</div><div class="co">${z}</div></div>`;
  TV.el.querySelector(".tf").innerHTML=f.sort((a,b)=>b[1]-a[1]).map(x=>`<span class="${x[1]?"vel":""}">${esc(x[0])}</span>`).join("");}
function tvPoeira(){const now=new Date(),I=emOperacao().map(p=>pointInfo(p,now)).filter(i=>i.status!=="none").sort(ordemPainel),q=s=>I.filter(i=>i.status===s).length,N=8;
  const d24=S.mol.filter(m=>now-new Date(m.quando)<864e5).length,tr=S.traj.filter(t=>t.status==="em_trajeto");
  /* mesmo cartão do Painel, sem os botões */
  const pt=i=>{const fr=i.last?byId(S.frotas,i.last.frota_id):null,cam=tr.filter(t=>t.destino_id===i.p.id).map(t=>{const f=byId(S.frotas,t.frota_id);return f?f.prefixo:"frota";}),falta=(i.next-now)/6e4;
    return `<div class="pz ${i.status}"><div class="l1"><b>${esc(i.p.nome)}</b><em>${i.status==="chuva"?"Dispensado":ST[i.status]}</em></div><div class="l2"><b>${fmtDur(i.el)}</b>${i.last.chuva?"desde a chuva":"desde a molhagem"}</div><u><i style="width:${Math.min(100,Math.max(1,(i.ratio||0)*100)).toFixed(0)}%"></i></u>
      <dl><dt>Última</dt><dd>${whenLabel(i.lt)} · ${i.last.chuva?"chuva":esc(fr?fr.prefixo:"frota removida")}</dd><dt>${i.status==="chuva"?"Dispensado até":"Próxima"}</dt><dd>${whenLabel(i.next).replace(" às","")} <span${falta<0?' class="al"':""}>(${falta<0?"venceu há "+fmtDur(-falta):"em "+fmtDur(falta)})</span></dd>${cam.length?`<dt>A caminho</dt><dd>${esc(cam.join(", "))}</dd>`:`<dt>Intervalo</dt><dd>${fmtDur(i.interval)}${i.avg?` <span>· real ${fmtDur(i.avg)}</span>`:""}</dd>`}</dl></div>`;};
  return `<div class="cx" style="flex:1"><h2>Controle de poeira<span class="nt">${I.length>N?N+" mais urgentes de "+I.length+" pontos":I.length+" pontos, do mais urgente"}</span></h2>
    <div class="pk"><div><b class="${q("late")?"al":"vd"}">${q("late")}<small> de ${I.length}</small></b><span>atrasados</span></div><div><b class="${q("warn")?"amr":""}">${q("warn")}</b><span>molhar em breve</span></div><div><b>${d24}</b><span>molhagens (24 h)</span></div><div><b>${q("chuva")||tr.length}</b><span>${q("chuva")?"dispensados":"frotas em trajeto"}</span></div></div>
    ${I.length?`<div class="pp">${I.slice(0,N).map(pt).join("")}</div>`:tvVazio("Nenhum ponto com molhagem registrada.")}</div>`;}
/* lê a exportação do CHB "Entrada de Cana por Hora" (RSC0165R, modelo Total) */
function tvLerPesagem(rows){const tx=v=>String(v==null?"":v).trim();if(!rows.slice(0,4).some(r=>r.some(v=>/^Entrada de Cana por Hora/i.test(tx(v)))))throw new Error("esse arquivo não é o relatório “Entrada de Cana por Hora” do CHB.");
  const cb=rows.find(r=>tx(r[0])==="Propriedade");if(!cb)throw new Error("não achei a linha de títulos (Propriedade, Veículo, Bruto, Tara…). Exporte com o modelo Total.");
  const c=n=>{const i=cb.findIndex(v=>tx(v)===n);if(i<0)throw new Error("não achei a coluna "+n+".");return i;},C={v:c("Veículo"),p:c("Pesagem"),b:c("Bruto"),t:c("Tara"),e:c("Entrada")},out=[];let faz=null;
  const iso=(d,h)=>{const m=/(\d\d)\/(\d\d)\/(\d{4})(?:\s+(\d\d):(\d\d))?/.exec(d);return m?`${m[3]}-${m[2]}-${m[1]}T${h||m[4]+":"+m[5]}-03:00`:null;};
  for(const r of rows){const b=r[C.b],p=r[C.p],e=iso(tx(r[C.e]));if(typeof b!=="number"||typeof p!=="number"||!e)continue;if(Number(r[0]))faz=String(r[0]);if(!faz)continue;out.push({faz,v:r[C.v],p,b,t:Number(r[C.t])||0,e});}
  if(!out.length)throw new Error("nenhuma pesagem no arquivo.");
  const l=rows[0],k=l.findIndex(v=>/^Data\/Hora/i.test(tx(v)));let rel=null;if(k>=0){const d=l[k+1],dt=typeof d==="number"?new Date(Math.round((d-25569)*864e5)).toISOString().slice(0,10).split("-").reverse().join("/"):tx(d),hm=/(\d\d):(\d\d)(:\d\d)?/.exec(tx(l[k+2]));if(hm)rel=iso(dt,hm[0].length===5?hm[0]+":00":hm[0]);}
  if(!rel)throw new Error("não achei a data e a hora do relatório.");return {dados:out,rel};}
function tvImportar(){const i=document.createElement("input");i.type="file";i.accept=".xlsx,.xls";i.onchange=async()=>{const a=i.files[0];if(!a)return;const diz=(t,e)=>{TV.msg=[t,!!e];if(TV.pag!==2)tvPagina(2);else tvDesenha();clearTimeout(TV.tm);TV.tm=setTimeout(()=>{TV.msg=null;tvDesenha();},15000);};
  try{diz("Lendo "+a.name+"…");await loadScript(XLSX_URL);const wb=window.XLSX.read(await a.arrayBuffer(),{type:"array"}),x=tvLerPesagem(window.XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]],{header:1,raw:true,defval:null}));
    await rpc("molh_monit_pesagem_salvar",{p_token:token,p_ambiente:OC_AMBIENTE,p_dados:x.dados,p_relatorio_em:x.rel});TV.pes=await rpc("molh_monit_pesagem",{p_token:token,p_ambiente:OC_AMBIENTE});diz(x.dados.length+" pesagens importadas");}
  catch(e){diz("Pesagem não importada: "+(e.message==="REDE"?"sem internet.":/PESAGEM_ANTIGA/.test(e.message)?"já existe um relatório mais novo.":msgErr(e)),true);}};i.click();}

/* ---------- início ---------- */"""
R("/* ---------- início ---------- */",JS)
open(p,"w").write(s)
