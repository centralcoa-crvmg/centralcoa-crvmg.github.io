// Lê a aba "ENTRADA DA HORA" da planilha ENTRADA DE CANA (células do SheetJS: ws["F11"].v).
// As linhas de hora são achadas pelo texto "00:00 - 00:59" na coluna B e os totais pelos textos das colunas AG/AH/AJ,
// para continuar funcionando se alguém inserir uma linha. Se a tabela não for reconhecida, dá erro em vez de mostrar número errado.
// deno-lint-ignore-file no-explicit-any
const FRENTES: [number, string, string][] = [[1, 'F', 'G'], [2, 'H', 'I'], [3, 'J', 'K'], [4, 'L', 'M'], [5, 'N', 'O'], [11, 'P', 'Q'], [20, 'R', 'S']];
const COL_F: Record<number, string> = { 1: 'AH', 2: 'AI', 3: 'AJ', 4: 'AK', 5: 'AL', 11: 'AM', 20: 'AN' };
const TIT: Record<number, string> = { 1: 'FRENTE I', 2: 'FRENTE II', 3: 'FRENTE III', 4: 'FRENTE IV', 5: 'FRENTE V', 11: 'FRENTE XI', 20: 'FRENTE XX' };

export function lerEntrada(ws: any) {
  const v = (a: string) => { const c = ws[a]; return c === undefined || c === null ? null : c.v ?? null; };
  const n = (a: string) => { const x = v(a); return typeof x === 'number' && isFinite(x) ? x : 0; };
  const t = (a: string) => String(v(a) ?? '').replace(/\s+/g, ' ').trim().toLowerCase();
  let l0 = 0;
  for (let r = 1; r <= 60; r++) if (t('B' + r) === '00:00 - 00:59') { l0 = r; break; }
  if (!l0) throw new Error('LAYOUT: não achei a linha 00:00 - 00:59 na coluna B');
  for (const [f, c] of FRENTES) {
    let ok = false;
    for (let r = Math.max(1, l0 - 10); r < l0; r++) if (t(c + r) === TIT[f].toLowerCase()) ok = true;
    if (!ok) throw new Error('LAYOUT: a coluna ' + c + ' não é mais a ' + TIT[f]);
  }
  const acha = (col: string, txt: string) => { for (let r = 1; r <= 60; r++) if (t(col + r).startsWith(txt)) return r; return 0; };
  const r2 = (x: number) => Math.round(x * 100) / 100;
  const horas: any[] = []; let ultima = -1;
  for (let h = 0; h < 24; h++) {
    const r = l0 + h;
    if (!t('B' + r).startsWith(String(h).padStart(2, '0') + ':00')) throw new Error('LAYOUT: linha da hora ' + h + ' fora do lugar');
    const tf: Record<string, number> = {}; let tot = 0, vi = 0;
    for (const [f, c, cv] of FRENTES) { const x = n(c + r); tf[f] = r2(x); tot += x; vi += n(cv + r); }
    if (tot > 0) ultima = h;
    horas.push({ h, t: r2(tot), v: vi, f: tf });
  }
  const rTot = acha('AG', 'total geral por frente'), rMa = acha('AG', 'meta frente - acumulada'), rMd = acha('AG', 'meta frente - dia'), rKm = acha('AG', 'raio'), rFz = acha('AG', 'fazenda');
  if (!rTot || !rMa || !rMd) throw new Error('LAYOUT: não achei os totais e metas por frente');
  const frentes = FRENTES.map(([f, c, cv]) => {
    let s = 0, vi = 0; for (let h = 0; h < 24; h++) { s += n(c + (l0 + h)); vi += n(cv + (l0 + h)); }
    const k = COL_F[f];
    return { f, t: r2(s), v: vi, meta_ac: r2(n(k + rMa)), meta_dia: r2(n(k + rMd)), dens: vi ? r2(s / vi) : null, km: rKm ? n(k + rKm) : null, faz: rFz ? v(k + rFz) : null };
  });
  const nn = (a: string) => { const x = v(a); return typeof x === 'number' && isFinite(x) ? x : null; };
  const rMo = acha('AG', 'moenda:');
  const rPat = acha('AG', 'carregados no'), rTra = acha('AG', 'caminhões no trajeto'), rProj = acha('AH', 'projeção'), rMh = acha('AJ', 'meta moagem'), rMed = acha('AJ', 'média ton');
  const total = r2(frentes.reduce((a, x) => a + x.t, 0));
  return { horas, ultima, frentes, total, viagens: frentes.reduce((a, x) => a + x.v, 0), meta_ac: r2(n('AO' + rMa)), meta_dia: r2(n('AO' + rMd)),
    meta_hora: rMh ? n('AK' + rMh) : null, media: rMed ? r2(n('AK' + rMed)) : null, projecao: rProj ? r2(n('AI' + rProj)) : null,
    // célula em branco fica null (a tela mostra "—"), para não parecer que o pátio está vazio
    patio: rPat ? nn('AH' + rPat) : null, trajeto: rTra ? nn('AH' + rTra) : null, moenda_txt: rMo ? String(v('AG' + rMo)).trim() : null,
    difusor: r2(n('AP' + rTot)), moenda: r2(n('AQ' + rTot)), raio: rKm ? nn('AO' + rKm) : null };
}
