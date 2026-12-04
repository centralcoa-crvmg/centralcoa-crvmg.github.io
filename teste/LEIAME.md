# Base de teste da Central COA

- Endereço: https://centralcoa-crvmg.github.io/teste/
- É o `index.html` oficial com as mudanças em avaliação (`mudancas/*.py`, aplicadas em ordem) e uma faixa vermelha. **Não grava nada no banco**: só login e leitura funcionam; registrar, editar e cadastrar dão "Base de teste".
- Gerar de novo depois de mudar o oficial ou uma mudança:
  `python3 teste/gerar_teste.py index.html teste/index.html teste/mudancas/*.py` (em ordem)
- Aprovada uma mudança: aplicar o mesmo script no `index.html` oficial (`python3 teste/mudancas/NN_x.py index.html`), tirar o script de `mudancas/` e gerar o teste de novo.

## Em avaliação
- Nenhuma no momento.

## Já aplicadas no oficial (scripts em `aplicadas/`)
- 02/12/2026: `01_monit_por_hora.py` (gráfico e tabela "Por hora do dia" na janela da frota) e `02_monit_comparar_hora_anterior.py` (comparação do tempo acima do limite com o intervalo anterior).
- 02/12/2026: `03_monit_relatorio_whatsapp.py` (relatório do Monit em imagem e texto para o WhatsApp, por frente).
- 03/12/2026: `04_monit_corta_tempo_na_borda.py` (tempo de cada leitura cortado na borda do intervalo escolhido). Foi direto para o oficial, a pedido do usuário.
- 03/12/2026: `05_ocorrencias.py`: aba **Ocorrências** (acesso só para quem tiver a aba liberada na tela Usuários, coluna "Ocorrências", nem o administrador tem acesso automático; quem é liberado registra e trata sem virar administrador; banco: `molh_usuarios.ocorrencias`, `supabase/ocorrencias_acesso.sql`; a liberação feita na base de teste vale também para o oficial), para ocorrências vistas nos vídeos do cartão de memória, fora do sistema de fadiga. Registro (frota, data e hora, frente, tipo — em "Outro" dá para digitar —, operador, data da leitura do cartão, descrição e vídeo; sem turno, nº do sistema de fadiga, motivo de ter ficado fora e local do vídeo, retirados a pedido do usuário) com operador e frente sugeridos pelo monit carregado na aba Monit, sem etapas: a ocorrência fica "Aguardando tratativa" (atrasada depois de 2 dias) até alguém salvar a **tratativa** — orientação / feedback, advertência escrita, suspensão (pede os dias) ou demissão por justa causa (advertência verbal retirada) — e aí fica **Tratada** (finalizada; dá para alterar a tratativa, e fica no histórico). Também dá para descartar com motivo. As etapas antigas (análise, RH...) só aparecem em registros antigos. Banco: coluna `suspensao_dias`, `supabase/ocorrencias_suspensao.sql`, atrasadas em vermelho, reincidência do operador nos 12 meses anteriores, resumo para o RH e vídeo no Google Drive pela ponte (`ponte-videos/`), com botões Ver vídeo e Baixar vídeo (quem tem o link pode baixar). Botão **Ficha da ocorrência (PDF)**: mesma organização da ficha do rastreador (detalhes, tratativa, operador e assinaturas; sem reincidência, vídeo e histórico, que ficam só na tela), com as cores da Central COA. Banco: `molh_ocorrencias`, `molh_ocorrencias_hist` e funções `molh_oc_*` (já criadas); a coluna `ambiente` separa a base de teste (`teste`) do oficial. A base de teste grava só em `ambiente = 'teste'`.
- 03/12/2026: `07_monit_evolucao_dia.py` (quadro "Evolução do RPM no dia" no Monit: geral por intervalo, por frente ou as leituras de uma frota; só na tela, fora do relatório). Foi direto para o oficial, a pedido do usuário.
- 03/12/2026: `08_monit_evolucao_hora_a_hora.py` (tabela por equipamento e frente, hora a hora: minutos acima do limite e RPM máximo de cada hora). Direto para o oficial, a pedido do usuário.
- 03/12/2026: `09_monit_hora_a_hora_ligado.py` (na tabela hora a hora, minutos operando em cada hora, além de acima do limite e máximo). Direto para o oficial.
- 04/12/2026: `10_monit_grafico_por_frente.py` (gráfico hora a hora por frente, com as frotas principais de cada frente). Direto para o oficial.
- 04/12/2026: `06_layout_etapa1.py` (layout novo: barra superior com a marca e menu do usuário, menu lateral por área, cabeçalho de página, login com a marca, tema escuro por padrão com opção de tema claro).
- 04/12/2026: `11_relatorios.py` (área Relatórios: Consumo de colhedoras, transbordos e caminhões e Excessos de velocidade, dentro da Central COA, com liberação por usuário).
- 04/12/2026: `12_abastecimento.py` (Frota › Abastecimento: projeto de juliagusmao-crv aberto dentro da Central COA, com liberação por usuário).
- 04/12/2026: `13_parametros.py` (Frota › Parâmetros: todas as frentes de uma vez, imagens por frente e imagem única do turno, histórico importado da planilha).
- 04/12/2026: `14_parametros_cores_frentes.py` Parâmetros — na imagem única do turno, cada célula "Frente N" com uma cor fixa neutra (1 azul-aço, 2 verde-petróleo, 3 índigo, 4 marrom-acinzentado, 5 cinza-grafite, 6 verde-oliva; sem vermelho nem laranja, que parecem alerta) e linhas verticais mais grossas entre as frentes; na imagem de uma frente só, a célula "Frente" usa a mesma cor.

