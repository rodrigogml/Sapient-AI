# Contracts and Integrations Analysis Checklist

## Sumario

1. Contrato
2. Classificacao operacional
3. Checklist de execucao
4. Regras dinamicas

## Contrato

Este é um protocolo curado de análise transversal, não uma cópia item a item de um único agente. Ele consolida preocupações de contratos e integrações presentes nas instruções gerais e nos agentes de linguagem, Spring Boot e banco de dados. O validador calcula o SHA-256 das linhas ordenadas abaixo; regras vigentes mais específicas entram como overlays dinâmicos.

- **Versão do protocolo**: `1.0.0`
- **Quantidade**: 20 regras
- **Fontes-base**: `AGENTS.md`, `AGENTS-JAVA-CODING.md`, `AGENTS-JAVA-SPRING-BOOT.md`, `AGENTS-DATABASE.md`

## Classificacao operacional

- `analyze`: verificar por rastreamento estático e validações read-only; toda divergência gera tarefa.
- `conditional`: aplicar somente quando o tipo de fronteira correspondente existir.

Não há correção direta nesta etapa.

## Checklist de execucao

- [ ] CIR-001 [analyze] Verificar: Todas as fronteiras de dados, controle, identidade, estado e falha intersectadas pelo escopo devem estar inventariadas com produtor, consumidor e direção.
- [ ] CIR-002 [analyze] Verificar: Cada fronteira deve possuir fonte de verdade e responsabilidade de evolução identificáveis, sem contratos paralelos contraditórios.
- [ ] CIR-003 [analyze] Verificar: Entradas devem concordar em obrigatoriedade, nulidade, defaults, formatos, limites e validação estrutural ou de negócio.
- [ ] CIR-004 [analyze] Verificar: Saídas devem concordar em tipo, forma, ordenação, paginação, ausência, precisão, unidade, locale, data e timezone quando aplicáveis.
- [ ] CIR-005 [conditional] Verificar: Serialização, desserialização e mapeamentos devem preservar nomes, tipos, enums, identidade e compatibilidade esperada.
- [ ] CIR-006 [analyze] Verificar: Transformações entre DTO, VO, domínio, Entity, schema e apresentação devem ser explícitas e não vazar modelos internos.
- [ ] CIR-007 [analyze] Verificar: Erros e exceções devem atravessar a fronteira com contrato consistente, códigos/status corretos e sem exposição indevida de detalhes internos.
- [ ] CIR-008 [conditional] Verificar: Autenticação, autorização, tenant, escopo e contexto de identidade devem ser propagados e validados na fronteira correta.
- [ ] CIR-009 [analyze] Verificar: Dados sensíveis, credenciais, tokens, URLs privadas e informações protegidas não devem ser expostos, persistidos ou registrados fora do contrato permitido.
- [ ] CIR-010 [conditional] Verificar: Fronteiras transacionais devem abranger a operação completa e manter consistência entre persistência, eventos e efeitos externos.
- [ ] CIR-011 [conditional] Verificar: Operações repetíveis ou sujeitas a retry devem possuir semântica clara de idempotência, duplicidade e ordem.
- [ ] CIR-012 [conditional] Verificar: Integrações remotas devem definir timeouts, cancelamento, limites, backpressure ou controle equivalente quando aplicável.
- [ ] CIR-013 [conditional] Verificar: Falhas externas devem possuir comportamento explícito de retry, fallback, compensação, degradação e propagação.
- [ ] CIR-014 [conditional] Verificar: Configuração de integrações deve usar chaves/modelos coerentes, defaults seguros e separação de valores sensíveis por ambiente.
- [ ] CIR-015 [conditional] Verificar: Entidades, annotations/mapeamentos e schema devem concordar em nomes, tipos, nulidade, defaults, constraints, chaves e relacionamentos.
- [ ] CIR-016 [analyze] Verificar: Dependências entre camadas e módulos devem respeitar a direção arquitetural e consumir somente contratos públicos apropriados.
- [ ] CIR-017 [conditional] Verificar: Contratos públicos, eventos e schemas evolutivos devem declarar compatibilidade, versão, depreciação e estratégia de migração quando necessárias.
- [ ] CIR-018 [conditional] Verificar: Logs, métricas, traces e correlation IDs devem permitir diagnosticar a integração sem revelar dados protegidos.
- [ ] CIR-019 [analyze] Verificar: Documentação e exemplos devem concordar com produtores, consumidores, configuração, erros e comportamento efetivamente implementados.
- [ ] CIR-020 [analyze] Verificar: Testes existentes devem cobrir o contrato observável, transformações e falhas críticas da fronteira sem depender de detalhes internos frágeis.

## Regras dinamicas

Depois de aplicar CIR-001 a CIR-020, comparar as instruções do usuário, `AGENTS.md` aplicáveis, agentes especializados, documentação e contratos autoritativos com a baseline.

- Registrar regras adicionais ou alteradas como `CIR-DYN-001`, `CIR-DYN-002` e assim por diante.
- Registrar fonte, precedência, texto e evidência de cada regra dinâmica no relatório.
- Marcar regra estática supersedida ou integralmente coberta por tarefa anterior como `not-applicable` e explicar.
- Resolver conflitos pela precedência vigente; nunca combinar contratos incompatíveis silenciosamente.
