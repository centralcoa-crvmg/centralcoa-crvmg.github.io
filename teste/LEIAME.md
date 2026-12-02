# Base de teste da Central COA

- Endereço: https://joaovitor-crv.github.io/registro-de-molhagem/teste/
- É o `index.html` oficial com as mudanças em avaliação (`mudancas/*.py`, aplicadas em ordem) e uma faixa vermelha. **Não grava nada no banco**: só login e leitura funcionam; registrar, editar e cadastrar dão "Base de teste".
- Gerar de novo depois de mudar o oficial ou uma mudança:
  `python3 teste/gerar_teste.py index.html teste/index.html teste/mudancas/*.py` (em ordem)
- Aprovada uma mudança: aplicar o mesmo script no `index.html` oficial (`python3 teste/mudancas/NN_x.py index.html`), tirar o script de `mudancas/` e gerar o teste de novo.

## Em avaliação
- `03_monit_relatorio_whatsapp.py` (02/12/2026): na aba Monit, botões "Gerar imagem (WhatsApp)" e "Gerar texto (WhatsApp)". Resumo geral e, por frente (grupo FRENTE do monit), as frotas com excesso de RPM acima de 20% do tempo (campo ao lado dos botões) e com motor ocioso acima do limite (10%), com comparação com o intervalo anterior quando há horário escolhido. Só entram as frentes marcadas em "Frentes no relatório" (padrão 1, 2 e 3; a escolha fica salva no aparelho), e o geral soma só essas frentes. A imagem é desenhada direto no navegador (canvas, 2× de resolução, letra IBM Plex Sans), sem passar por PDF; texto que não cabe diminui em vez de ser cortado.

## Já aplicadas no oficial (scripts em `aplicadas/`)
- 02/12/2026: `01_monit_por_hora.py` (gráfico e tabela "Por hora do dia" na janela da frota) e `02_monit_comparar_hora_anterior.py` (comparação do tempo acima do limite com o intervalo anterior).
