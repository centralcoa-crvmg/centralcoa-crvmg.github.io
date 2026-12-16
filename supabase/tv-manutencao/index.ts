// Lê a planilha de disponibilidade do Google Drive (a mesma da disp-coleta) com caminhões e reboques, para o Modo TV (16/12/2026).
// Se a leitura falhar, o último resumo bom continua guardado e só o erro é anotado.
// deno-lint-ignore-file no-explicit-any
import * as XLSX from 'npm:xlsx@0.18.5';
import { createClient } from 'npm:@supabase/supabase-js@2';
import { lerManutencao } from './ler.ts';

const ARQUIVO = Deno.env.get('DISP_ARQUIVO_ID') ?? ''; // código do arquivo no Drive: nunca pôr aqui, este repositório é público
const ABAS = ['Colhedora', 'Transbordos', 'Caminhões', 'Reboques'];
const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
const resp = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json' } });

Deno.serve(async (req) => {
  const ok = await db.rpc('tv__cana_chave_ok', { p_chave: req.headers.get('x-chave') ?? '' });
  if (ok.error || ok.data !== true) return new Response('forbidden', { status: 403 });
  const agora = new Date().toISOString();
  try {
    const d = await fetch(`https://drive.usercontent.google.com/download?id=${ARQUIVO}&export=download&confirm=t`, { headers: { 'User-Agent': 'Mozilla/5.0' } });
    const buf = new Uint8Array(await d.arrayBuffer());
    if (!(buf[0] === 0x50 && buf[1] === 0x4b)) throw new Error('SEM_ACESSO: o Drive não entregou a planilha (HTTP ' + d.status + ')');
    const wb = XLSX.read(buf, { type: 'array', sheets: ABAS, dense: true, cellFormula: false, cellHTML: false, cellText: false, cellStyles: false });
    const abas: Record<string, any[][]> = {};
    for (const a of ABAS) if (wb.Sheets[a]) abas[a] = XLSX.utils.sheet_to_json<any[]>(wb.Sheets[a], { header: 1, raw: true, defval: null });
    const dados = lerManutencao(abas);
    const m = (wb.Props as any)?.ModifiedDate, planilha_em = m ? new Date(m).toISOString() : null;
    const e = (await db.from('tv_manutencao').upsert({ id: 1, dados, planilha_em, lido_em: agora, erro: null, erro_em: null })).error;
    if (e) throw e;
    return resp({ ok: true, maquinas: dados.maquinas.length, avisos: dados.avisos });
  } catch (err) {
    const erro = String((err as any)?.message ?? err).slice(0, 300);
    await db.from('tv_manutencao').update({ erro, erro_em: agora }).eq('id', 1);
    return resp({ ok: false, erro }, 500);
  }
});
