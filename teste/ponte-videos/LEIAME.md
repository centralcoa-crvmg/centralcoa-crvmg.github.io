# Ponte do Google Drive: "Central COA – Vídeos"

Programa do Google (Apps Script) que recebe o vídeo de uma ocorrência da aba **Ocorrências**, confere o login na Central COA (`molh_oc_ponte`), salva no Drive e devolve o link.

- Pasta: `Ocorrências COA/AAAA/MM/` (a base de teste usa `Ocorrências COA/Teste/AAAA/MM/`).
- Nome: `FROTA_AAAAMMDD_HHMM_tipo_OC-AAAA-NNNN.mp4`.
- Compartilhamento: somente leitura para quem tem o link. Download liberado para quem tem o link (`BLOQUEAR_DOWNLOAD = false`, escolha do usuário em 03/12/2026); com `true`, quem só assiste não consegue baixar, imprimir nem copiar. Depois de mudar, rode `ajustarDownloadDeTodos` no editor para os vídeos já enviados. Com Google Workspace, `SO_EMPRESA` limita aos e-mails da empresa.
- Só apaga (lixeira) vídeos que ela mesma criou (descrição começa com "Central COA · Ocorrência").
- Limite: 30 MB por vídeo (o Apps Script lida com no máximo 50 MB por arquivo). Envie só o trecho da ocorrência.

## Publicada (03/12/2026)
- Conta: crv.centralcoa@gmail.com · projeto "Central COA – Vídeos" · versão 2 (03/12/2026 14:56, download liberado).
- Endereço: https://script.google.com/macros/s/AKfycbz-vdm6Kl_FcZEIJWD1iKyY7J1Q5a1DLnehfCC6VmHf_6nYaJNeZ6M0Z1gmibG9ujv1/exec
- A Drive API foi ligada pelo manifesto (`appsscript.json`, mostrado em Configurações do projeto), que também fixa o fuso e o acesso do app da web.

## Como publicar (uma vez)
1. Entre em https://script.google.com com a conta Google do COA → **Novo projeto** → nome "Central COA – Vídeos".
2. Apague o que estiver no editor e cole o conteúdo de `Codigo.gs`. Salve.
3. Menu da esquerda → **Serviços (+)** → **Drive API** → Adicionar.
4. **Implantar → Nova implantação** → engrenagem → **App da Web**. Executar como: **Eu**. Quem pode acessar: **Qualquer pessoa**. **Implantar**.
5. **Autorizar acesso** → escolher a conta → "O Google não verificou este app" → **Avançado** → **Acessar Central COA – Vídeos (não seguro)** → **Permitir**.
6. Copie o endereço do app da web (`https://script.google.com/macros/s/…/exec`) e coloque em `OC_PONTE_URL` na mudança `05_ocorrencias.py` (e no oficial, quando aprovado).

Ao abrir o endereço no navegador, deve aparecer `{"ok":true,"servico":"Central COA – Vídeos",...}`.

Se mudar o código depois: **Implantar → Gerenciar implantações → editar (lápis) → Versão: Nova versão → Implantar**. O endereço continua o mesmo.
