# Base de teste da Central COA

- Endereço: https://joaovitor-crv.github.io/registro-de-molhagem/teste/
- É o `index.html` oficial com as mudanças em avaliação (`mudancas/*.py`, aplicadas em ordem) e uma faixa vermelha. **Não grava nada no banco**: só login e leitura funcionam; registrar, editar e cadastrar dão "Base de teste".
- Gerar de novo depois de mudar o oficial ou uma mudança:
  `python3 teste/gerar_teste.py index.html teste/index.html teste/mudancas/*.py` (em ordem)
- Aprovada uma mudança: aplicar o mesmo script no `index.html` oficial (`python3 teste/mudancas/NN_x.py index.html`), tirar o script de `mudancas/` e gerar o teste de novo.

## Em avaliação
- (nada no momento)

## Já aplicadas no oficial (scripts em `aplicadas/`)
- 02/12/2026: `01_monit_por_hora.py` (gráfico e tabela "Por hora do dia" na janela da frota) e `02_monit_comparar_hora_anterior.py` (comparação do tempo acima do limite com o intervalo anterior).
- 02/12/2026: `03_monit_relatorio_whatsapp.py` (relatório do Monit em imagem e texto para o WhatsApp, por frente).
- 03/12/2026: `04_monit_corta_tempo_na_borda.py` (tempo de cada leitura cortado na borda do intervalo escolhido). Foi direto para o oficial, a pedido do usuário.
