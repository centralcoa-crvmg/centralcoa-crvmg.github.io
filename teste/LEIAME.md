# Base de teste da Central COA

- Endereço: https://joaovitor-crv.github.io/registro-de-molhagem/teste/
- É o `index.html` oficial com as mudanças em avaliação (`mudancas/*.py`, aplicadas em ordem) e uma faixa vermelha. **Não grava nada no banco**: só login e leitura funcionam; registrar, editar e cadastrar dão "Base de teste".
- Gerar de novo depois de mudar o oficial ou uma mudança:
  `python3 teste/gerar_teste.py index.html teste/index.html teste/mudancas/*.py` (em ordem)
- Aprovada uma mudança: aplicar o mesmo script no `index.html` oficial (`python3 teste/mudancas/NN_x.py index.html`), tirar o script de `mudancas/` e gerar o teste de novo.

## Em avaliação
- `05_ocorrencias.py` (03/12/2026): aba **Ocorrências** (só admin), para ocorrências vistas nos vídeos do cartão de memória, fora do sistema de fadiga. Registro (frota, data e hora, frente, tipo — em "Outro" dá para digitar —, operador, data da leitura do cartão, descrição e vídeo; sem turno, nº do sistema de fadiga, motivo de ter ficado fora e local do vídeo, retirados a pedido do usuário) com operador e frente sugeridos pelo monit carregado na aba Monit, etapas com prazos (identificada 2 dias, tratativa 3, RH 5, medida aplicada 3; "Em análise" saiu do fluxo). A tratativa guarda só a medida: orientação / feedback, advertência escrita, suspensão (pede os dias) ou demissão por justa causa (advertência verbal retirada; coluna `suspensao_dias`, `supabase/ocorrencias_suspensao.sql`), atrasadas em vermelho, reincidência do operador nos 12 meses anteriores, resumo para o RH e vídeo no Google Drive pela ponte (`ponte-videos/`), com botões Ver vídeo e Baixar vídeo (quem tem o link pode baixar). Botão **Ficha da ocorrência (PDF)**: mesma organização da ficha do rastreador (detalhes, medida, operador e assinaturas; sem reincidência, vídeo e histórico, que ficam só na tela), com as cores da Central COA. Banco: `molh_ocorrencias`, `molh_ocorrencias_hist` e funções `molh_oc_*` (já criadas); a coluna `ambiente` separa a base de teste (`teste`) do oficial. A base de teste grava só em `ambiente = 'teste'`.

## Já aplicadas no oficial (scripts em `aplicadas/`)
- 02/12/2026: `01_monit_por_hora.py` (gráfico e tabela "Por hora do dia" na janela da frota) e `02_monit_comparar_hora_anterior.py` (comparação do tempo acima do limite com o intervalo anterior).
- 02/12/2026: `03_monit_relatorio_whatsapp.py` (relatório do Monit em imagem e texto para o WhatsApp, por frente).
- 03/12/2026: `04_monit_corta_tempo_na_borda.py` (tempo de cada leitura cortado na borda do intervalo escolhido). Foi direto para o oficial, a pedido do usuário.
