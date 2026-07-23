# Behavioral Bugs Analysis Checklist

## Sumario

1. Contrato
2. Classificacao operacional
3. Checklist de execucao
4. Regras dinamicas

## Contrato

Este protocolo curado orienta investigação transversal de defeitos comportamentais. Ele complementa as etapas de regras, documentação, testes e contratos; não substitui os agentes especializados aplicáveis. O validador calcula o SHA-256 das linhas ordenadas abaixo.

- **Versão do protocolo**: `1.0.0`
- **Quantidade**: 24 regras

## Classificacao operacional

- `analyze`: investigar em todo escopo executável.
- `conditional`: investigar quando o mecanismo correspondente existir.

Não há correção direta nesta etapa.

## Checklist de execucao

- [ ] BAR-001 [analyze] Verificar: Entradas nulas, ausentes, vazias, inválidas ou malformadas não devem produzir resultado incorreto, exceção inesperada ou estado parcial.
- [ ] BAR-002 [analyze] Verificar: Limites, coleções vazias, primeiro/último elemento e comparações inclusivas/exclusivas não devem apresentar erros off-by-one.
- [ ] BAR-003 [analyze] Verificar: Transições de estado devem preservar invariantes e rejeitar sequências inválidas ou estados impossíveis.
- [ ] BAR-004 [analyze] Verificar: Falhas após efeitos parciais não devem deixar mutações, dados ou recursos em estado inconsistente sem rollback/compensação adequada.
- [ ] BAR-005 [analyze] Verificar: Exceções não devem ser engolidas, transformadas incorretamente, mascaradas por retorno de sucesso ou substituídas por erro sem contexto útil.
- [ ] BAR-006 [conditional] Verificar: Arquivos, streams, conexões, locks, transações e outros recursos devem ser liberados em sucesso, falha e cancelamento.
- [ ] BAR-007 [conditional] Verificar: Operações concorrentes devem preservar atomicidade e visibilidade, sem race conditions, lost updates ou check-then-act inseguro.
- [ ] BAR-008 [conditional] Verificar: Locks e esperas não devem criar deadlock, livelock, starvation ou bloqueio sem limite.
- [ ] BAR-009 [conditional] Verificar: Fronteiras transacionais, isolamento e modo read-only devem ser compatíveis com as leituras/escritas e falhas do caso de uso.
- [ ] BAR-010 [conditional] Verificar: Retries, reentrega e chamadas repetidas não devem duplicar efeitos nem violar idempotência ou ordenação.
- [ ] BAR-011 [conditional] Verificar: Tempo, timezone, relógio, expiração, duração e mudança de data/horário não devem causar comparações ou estados incorretos.
- [ ] BAR-012 [conditional] Verificar: Cálculos numéricos devem tratar precisão, arredondamento, overflow/underflow, sinal, escala e divisão por zero corretamente.
- [ ] BAR-013 [conditional] Verificar: Coleções, mapas e conjuntos devem preservar ordenação, identidade, igualdade, deduplicação e mutabilidade esperadas.
- [ ] BAR-014 [conditional] Verificar: Caches devem usar chaves completas, política de invalidação coerente e não retornar dados obsoletos ou de outro contexto/tenant.
- [ ] BAR-015 [conditional] Verificar: Paginação, filtros, busca e ordenação devem manter resultados estáveis, completos e coerentes nos limites e combinações.
- [ ] BAR-016 [conditional] Verificar: Autorização, ownership, tenant e escopo de identidade não devem permitir bypass, acesso cruzado ou decisão baseada em dado não confiável.
- [ ] BAR-017 [conditional] Verificar: Dados sensíveis não devem aparecer em logs, erros, respostas, caches ou caminhos alternativos de falha.
- [ ] BAR-018 [conditional] Verificar: Defaults, fallbacks, feature flags e modos de configuração não devem ativar comportamento inseguro ou contraditório silenciosamente.
- [ ] BAR-019 [conditional] Verificar: Falhas, timeouts e respostas parciais de integrações externas não devem ser tratadas como sucesso nem causar efeitos irreconciliáveis.
- [ ] BAR-020 [conditional] Verificar: Serialização, parsing e conversões devem preservar tipos, enums, campos desconhecidos, encoding e compatibilidade sem perda silenciosa.
- [ ] BAR-021 [conditional] Verificar: Persistência e mapeamentos devem evitar perda/truncamento de dados, overwrite indevido, leitura obsoleta e divergência entre memória e banco.
- [ ] BAR-022 [analyze] Verificar: Loops, recursão, polling e máquinas de estado devem possuir condição de término correta e progresso observável.
- [ ] BAR-023 [conditional] Verificar: Caminhos assíncronos devem propagar falha/cancelamento, tratar backpressure e não perder callbacks, futures, eventos ou mensagens.
- [ ] BAR-024 [analyze] Verificar: O fluxo não deve introduzir amplificação acidental de trabalho, consultas N+1, crescimento ilimitado de memória ou complexidade incompatível com entradas válidas.

## Regras dinamicas

Depois de aplicar BAR-001 a BAR-024, comparar instruções, agentes, contratos, documentação, testes e características do runtime com a baseline.

- Registrar regras adicionais ou alteradas como `BAR-DYN-001`, `BAR-DYN-002` e assim por diante.
- Registrar fonte, precedência, hipótese e evidência de cada regra dinâmica.
- Marcar regra estática supersedida ou já integralmente coberta por tarefa anterior como `not-applicable` e explicar.
- Não converter cheiro de código ou preferência de estilo em bug sem trigger e impacto observável.
