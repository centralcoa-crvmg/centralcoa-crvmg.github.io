// Lê a planilha ENTRADA DE CANA do Google Drive e guarda o resumo do dia para o Modo TV (16/12/2026).
// Precisa que a planilha esteja como "Qualquer pessoa com o link: leitor", igual à de disponibilidade.
// Se a leitura falhar, o último resumo bom continua guardado e só o erro é anotado.
// deno-lint-ignore-file no-explicit-any
import * as XLSX from 'npm:xlsx@0.18.5';
import { createClient } from 'npm:@supabase/supabase-js@2';
import { lerEntrada } from './ler.ts';

const ARQUIVO = Deno.env.get('CANA_ARQUIVO_ID') ?? ''; // código do arquivo no Drive: nunca pôr aqui, este repositório é público
const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
const resp = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json' } });

Deno.serve(async (req) => {
  const ok = await db.rpc('tv__cana_chave_ok', { p_chave: req.headers.get('x-chave') ?? '' });
  if (ok.error || ok.data !== true) return new Response('forbidden', { status: 403 });
  const agora = new Date().toISOString();
  try {
    const d = await fetch(`https://drive.usercontent.google.com/download?id=${ARQUIVO}&export=download&confirm=t`, { headers: { 'User-Agent': 'Mozilla/5.0' } });
    const buf = new Uint8Array(await d.arrayBuffer());
    if (!(buf[0] === 0x50 && buf[1] === 0x4b)) throw new Error('SEM_ACESSO: o Drive não entregou a planilha (HTTP ' + d.status + '). Ela precisa estar liberada por link.');
    const wb = XLSX.read(buf, { type: 'array', sheets: ['ENTRADA DA HORA'], cellFormula: false, cellHTML: false, cellText: false, cellStyles: false });
    const ws = wb.Sheets['ENTRADA DA HORA'];
    if (!ws) throw new Error('LAYOUT: aba ENTRADA DA HORA não encontrada');
    const dados = lerEntrada(ws);
    const m = (wb.Props as any)?.ModifiedDate, planilha_em = m ? new Date(m).toISOString() : null;
    const e = (await db.from('tv_entrada_cana').upsert({ id: 1, dados, planilha_em, lido_em: agora, erro: null, erro_em: null })).error;
    if (e) throw e;
    return resp({ ok: true, total: dados.total, planilha_em });
  } catch (err) {
    const erro = String((err as any)?.message ?? err).slice(0, 300);
    await db.from('tv_entrada_cana').update({ erro, erro_em: agora }).eq('id', 1);
    return resp({ ok: false, erro }, 500);
  }
});
