/**
 * Central COA – Vídeos
 * Ponte entre a Central COA e o Google Drive: recebe o vídeo de uma ocorrência, confere o login
 * na Central COA, salva no Drive (somente leitura; quem tem o link pode assistir e baixar) e devolve o link.
 *
 * Como publicar: Implantar > Nova implantação > App da Web
 *   Executar como: Eu  |  Quem pode acessar: Qualquer pessoa
 * Em "Serviços" (+), adicione "Drive API" (usado para liberar ou bloquear o download).
 */

// Endereço e chave pública da Central COA (as mesmas que já estão na página do sistema).
const SUPABASE_URL = 'https://xafbnwjxypdzizntkboh.supabase.co';
const SUPABASE_KEY = 'sb_publishable_PQhSXGWpCE77hQ32vwUIDg_ThiBaZPw';

// Pasta principal no Drive desta conta. A base de teste usa a subpasta "Teste".
const PASTA_RAIZ = 'Ocorrências COA';

// false: quem tem o link pode baixar o vídeo (escolha do usuário em 03/12/2026).
// true: quem só visualiza não vê os botões de baixar, imprimir e copiar.
const BLOQUEAR_DOWNLOAD = false;

// Google Workspace: coloque o domínio da empresa (ex.: 'empresa.com.br') para só e-mails da empresa assistirem.
// Conta Gmail comum: deixe vazio ('') e o vídeo abre para quem tem o link (o link só aparece dentro da Central COA).
const SO_EMPRESA = '';

const MARCA = 'Central COA';

function doGet() {
  return json_({ ok: true, servico: 'Central COA – Vídeos', pasta: PASTA_RAIZ });
}

function doPost(e) {
  try {
    const req = JSON.parse(e.postData.contents);
    const ambiente = req.ambiente === 'teste' ? 'teste' : 'oficial';
    const quem = conferirLogin_(req.token, ambiente);
    if (req.acao === 'enviar') return json_(enviar_(req, ambiente, quem));
    if (req.acao === 'apagar') return json_(apagar_(req));
    return json_({ ok: false, erro: 'ACAO_INVALIDA' });
  } catch (err) {
    return json_({ ok: false, erro: String((err && err.message) || err) });
  }
}

// Confere na Central COA se o login é válido e tem permissão para ocorrências.
function conferirLogin_(token, ambiente) {
  if (!token) throw new Error('SESSAO_EXPIRADA');
  const headers = { apikey: SUPABASE_KEY };
  if (SUPABASE_KEY.indexOf('eyJ') === 0) headers.Authorization = 'Bearer ' + SUPABASE_KEY;
  const r = UrlFetchApp.fetch(SUPABASE_URL + '/rest/v1/rpc/molh_oc_ponte', {
    method: 'post', contentType: 'application/json', headers: headers, muteHttpExceptions: true,
    payload: JSON.stringify({ p_token: token, p_ambiente: ambiente })
  });
  if (r.getResponseCode() !== 200) {
    let msg = 'SESSAO_EXPIRADA';
    try { msg = JSON.parse(r.getContentText()).message || msg; } catch (_) {}
    throw new Error(msg);
  }
  return JSON.parse(r.getContentText());
}

function enviar_(req, ambiente, quem) {
  if (!req.dados) throw new Error('VIDEO_VAZIO');
  const nome = String(req.nome || 'video.mp4').replace(/[\\/:*?"<>|]/g, '_').slice(0, 150);
  const blob = Utilities.newBlob(Utilities.base64Decode(req.dados), req.mime || 'video/mp4', nome);
  const quando = req.quando ? new Date(req.quando) : new Date();
  const arquivo = pastaDoMes_(ambiente, quando).createFile(blob);
  arquivo.setDescription(MARCA + ' · Ocorrência ' + (req.numero || '') + ' · enviado por ' + (quem.nome || ''));
  if (SO_EMPRESA) arquivo.setSharing(DriveApp.Access.DOMAIN_WITH_LINK, DriveApp.Permission.VIEW);
  else arquivo.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
  ajustarDownload_(arquivo.getId());
  return { ok: true, id: arquivo.getId(), url: 'https://drive.google.com/file/d/' + arquivo.getId() + '/view', nome: nome };
}

// Só apaga (manda para a lixeira) vídeos que esta ponte criou.
function apagar_(req) {
  const arquivo = DriveApp.getFileById(String(req.id || ''));
  if ((arquivo.getDescription() || '').indexOf(MARCA + ' · Ocorrência') !== 0) throw new Error('ARQUIVO_FORA_DA_CENTRAL');
  arquivo.setTrashed(true);
  return { ok: true };
}

function ajustarDownload_(id) {
  const pedido = { copyRequiresWriterPermission: BLOQUEAR_DOWNLOAD };
  try { Drive.Files.update(pedido, id); }        // Drive API v3
  catch (e) { Drive.Files.patch(pedido, id); }   // Drive API v2
}

// Rode uma vez pelo editor (Executar) depois de mudar BLOQUEAR_DOWNLOAD: ajusta os vídeos já enviados.
function ajustarDownloadDeTodos() {
  const raiz = DriveApp.getRootFolder().getFoldersByName(PASTA_RAIZ);
  if (!raiz.hasNext()) return 0;
  let n = 0;
  const percorrer = pasta => {
    const arquivos = pasta.getFiles();
    while (arquivos.hasNext()) {
      const a = arquivos.next();
      if ((a.getDescription() || '').indexOf(MARCA + ' · Ocorrência') === 0) { ajustarDownload_(a.getId()); n++; }
    }
    const subpastas = pasta.getFolders();
    while (subpastas.hasNext()) percorrer(subpastas.next());
  };
  percorrer(raiz.next());
  console.log(n + ' vídeo(s) ajustado(s). Download ' + (BLOQUEAR_DOWNLOAD ? 'bloqueado' : 'liberado') + '.');
  return n;
}

function pastaDoMes_(ambiente, quando) {
  let pasta = subpasta_(DriveApp.getRootFolder(), PASTA_RAIZ);
  if (ambiente === 'teste') pasta = subpasta_(pasta, 'Teste');
  pasta = subpasta_(pasta, Utilities.formatDate(quando, 'America/Sao_Paulo', 'yyyy'));
  return subpasta_(pasta, Utilities.formatDate(quando, 'America/Sao_Paulo', 'MM'));
}

function subpasta_(pai, nome) {
  const it = pai.getFoldersByName(nome);
  return it.hasNext() ? it.next() : pai.createFolder(nome);
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
