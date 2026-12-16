// Lê as abas Colhedora, Transbordos, Caminhões e Reboques da planilha de disponibilidade para o Modo TV.
// Recebe cada aba como linhas (sheet_to_json header:1). A coluna do título "FROTA" diz onde a tabela começa.
// Se alguma aba vier vazia ou o total não bater com o "TOTAL GERAL" da própria aba, avisa em vez de calar.
// deno-lint-ignore-file no-explicit-any
const ABAS: [string, string][] = [['Colhedora', 'Colhedora'], ['Transbordos', 'Transbordo'], ['Caminhões', 'Canavieiro'], ['Reboques', 'Reboque']];
const MAPA_FRENTE: Record<number, number> = { 6: 20 }; // F-6 da planilha = Frente 20

function paradaISO(v: any): string | null {
  const m = typeof v === 'string' ? v.trim().match(/^(\d{2})\/(\d{2})\/(\d{2}) (\d{2}):(\d{2})/) : null;
  return m ? `20${m[3]}-${m[2]}-${m[1]}T${m[4]}:${m[5]}:00-03:00` : null;
}

export function lerManutencao(abas: Record<string, any[][]>) {
  const maquinas: any[] = [], avisos: string[] = [];
  for (const [aba, tipoAba] of ABAS) {
    const linhas = abas[aba];
    if (!linhas) throw new Error(`LAYOUT: aba ${aba} não encontrada`);
    let c0 = -1;
    for (const r of linhas.slice(0, 15)) { const i = r.findIndex((v) => typeof v === 'string' && v.trim().toUpperCase() === 'FROTA'); if (i >= 0) { c0 = i; break; } }
    if (c0 < 0) throw new Error(`LAYOUT: não achei o título FROTA na aba ${aba}`);
    const cheio = (v: any) => v !== null && v !== undefined && !['', '-', '0'].includes(String(v).trim());
    let frente: number | null = null, tipo: string | null = tipoAba, totalGeral: number | null = null, semNumero = 0;
    const desta: any[] = [];
    for (const r of linhas) {
      const b = r[c0];
      if (typeof b === 'string') {
        const s = b.trim().toUpperCase(), m = s.match(/^F-(\d+)/);
        if (m) frente = MAPA_FRENTE[+m[1]] ?? +m[1];
        else if (s === 'DEDICADO') tipo = 'Dedicado';
        else if (s === 'MANUTENÇÃO EXTERNA') tipo = null; // acidentados fora da usina: não entram, igual ao SIGA
        else if (s === 'TOTAL GERAL' && typeof r[c0 + 8] === 'number') totalGeral = r[c0 + 8];
        continue;
      }
      // linha de máquina com o número da frota apagado: não dá para contar, mas avisa
      if ((b === null || b === undefined || b === '') && r[c0 + 3] === 'OK' && cheio(r[c0 + 2]) && frente !== 4) { semNumero++; continue; }
      if (typeof b !== 'number' || b < 10000 || b > 99999 || !Number.isInteger(b)) continue;
      const st = r[c0 + 3] === 'OK' ? 'OK' : cheio(r[c0 + 4]) ? 'MAN' : cheio(r[c0 + 5]) ? 'PREV' : cheio(r[c0 + 6]) ? 'REF' : cheio(r[c0 + 7]) ? 'OPE' : 'OK';
      const os = Number(r[c0 + 10]);
      desta.push({ t: tipo, f: b, fr: tipoAba === 'Colhedora' || tipoAba === 'Transbordo' ? frente : null, s: st,
        d: st === 'OK' ? null : paradaISO(r[c0 + 8]), os: st !== 'OK' && os > 0 ? os : null });
    }
    // a Frente 4 fica oculta na aba quando não está rodando (as máquinas dela se repetem em outras frentes e o total da aba não a conta):
    // só entra quando o total da aba bate com ela incluída
    let boas = desta;
    if (desta.length !== totalGeral) boas = desta.filter((m) => m.fr !== 4);
    if (semNumero) avisos.push(`${aba}: ${semNumero} linha(s) sem número de frota na planilha`);
    else if (totalGeral !== null && boas.length !== totalGeral) avisos.push(`${aba}: li ${boas.length} e o total da aba é ${totalGeral}`);
    boas = boas.filter((m) => m.t);
    if (!boas.length) throw new Error(`LAYOUT: nenhuma máquina lida na aba ${aba}`);
    maquinas.push(...boas);
  }
  return { maquinas, avisos };
}
