# Padrão de Integração Sintética F3-05

1. O backend adapta a entrada sem duplicar a regra do núcleo.
2. O núcleo permanece fail-closed.
3. A configuração é versionada e impede execução.
4. A saída preserva direção ausente.
5. Testes não acessam rede, mercado, TRIN_ROOT ou TRIN_HISTORICO.
6. Nenhum código envia ordens ou grava dados externos.
