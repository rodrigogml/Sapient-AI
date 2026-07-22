# Test Quality Rules Checklist

## Sumario

1. Contrato
2. Classificacao operacional
3. Checklist de execucao
4. Regras dinamicas

## Contrato

Este checklist corresponde, item a item, às instruções da seção `Testes` no `AGENTS.md` pessoal vigente no momento de criação da skill. Convenções específicas de escrita dos testes Java permanecem na etapa de regras Java e entram aqui apenas como evidência ou overlay quando afetarem qualidade comportamental.

- **Fonte**: `AGENTS.md#Testes`
- **SHA-256 da seção normalizada**: `0abdc1e6cbdb7efc47fc5f0c1fe3eedc341a57c85039c549d8a665e612764f6c`
- **Quantidade**: 6 regras

Em execução, usar as regras vigentes segundo a precedência aplicável. O texto abaixo é uma baseline verificável, não autorização para ignorar regras novas, alteradas ou mais específicas.

## Classificacao operacional

- `conditional`: auditar apenas quando a linguagem, tipo de teste ou contrato tornar a regra aplicável.
- `defer`: toda violação gera tarefa; não há correção direta nesta etapa.

## Checklist de execucao

- [ ] QTR-001 [conditional] Verificar: Informações adicionais devem ir para o Javadoc do método.
- [ ] QTR-002 [defer] Verificar: Os testes devem cobrir os fluxos relevantes: entradas nulas, valores válidos, casos extremos e variações importantes do contrato.
- [ ] QTR-003 [defer] Verificar: A cobertura dos testes deve ser de 100% em classes utilitárias e testes unitários.
- [ ] QTR-004 [defer] Verificar: Em testes de integração, a meta de cobertura deve ser realista, cobrindo comportamentos críticos e evitando regressões.
- [ ] QTR-005 [conditional] Verificar: Não testar implementações internas bem conhecidas da JDK, como `Math` e `BigDecimal`.
- [ ] QTR-006 [defer] Verificar: Priorizar clareza do teste em vez de otimizações de reutilização que escondam o que está sendo verificado; testes não precisam de performance, mas de clareza.

## Regras dinamicas

Depois de aplicar QTR-001 a QTR-006, comparar a seção-fonte vigente, as instruções do usuário, os `AGENTS.md` aplicáveis e os agentes de linguagem/framework com esta baseline.

- Registrar regras adicionais ou alteradas como `QTR-DYN-001`, `QTR-DYN-002` e assim por diante.
- Registrar fonte, precedência, texto e evidência de cada regra dinâmica no relatório.
- Marcar regra estática removida, substituída ou já integralmente coberta por tarefa anterior como `not-applicable` e explicar.
- Resolver conflitos pela precedência vigente; nunca combinar regras incompatíveis silenciosamente.
