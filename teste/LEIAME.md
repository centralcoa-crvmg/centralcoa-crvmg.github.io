# Base de teste da Central COA

- Endereço: https://joaovitor-crv.github.io/registro-de-molhagem/teste/
- É o `index.html` oficial com as mudanças em avaliação (`mudancas/*.py`, aplicadas em ordem) e uma faixa vermelha. **Não grava nada no banco**: só login e leitura funcionam; registrar, editar e cadastrar dão "Base de teste".
- Gerar de novo depois de mudar o oficial ou uma mudança:
  `python3 teste/gerar_teste.py index.html teste/index.html teste/mudancas/*.py` (em ordem)
- Aprovada uma mudança: aplicar o mesmo script no `index.html` oficial (`python3 teste/mudancas/NN_x.py index.html`), tirar o script de `mudancas/` e gerar o teste de novo.

## Em avaliação
- `01_monit_por_hora.py` (02/12/2026): na aba Monit (RPM), a janela da frota mostra primeiro o gráfico "Por hora do dia" (% do motor ligado acima do limite de RPM em cada hora, 00h–23h, somando os dias do filtro; vermelho = acima da média do tipo; tabela por hora com motor ocioso).
- `02_monit_comparar_hora_anterior.py` (02/12/2026): com um horário escolhido (ex.: 08:00–08:59), as tabelas de frotas e operadores ganham "Acima do limite antes" (tempo acima do limite de RPM no mesmo intervalo logo antes, ex.: 07:00–07:59, nos mesmos dias) e "Variação" em horas:minutos (▲ vermelho = mais tempo, ▼ verde = menos tempo); o cartão de RPM mostra o tempo geral anterior. Intervalo que começa à meia-noite compara com o fim do dia anterior. Dia todo: sem comparação.
