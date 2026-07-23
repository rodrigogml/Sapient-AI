# Documentation Rules Checklist

## Sumario

1. Contrato
2. Classificacao operacional
3. Checklist de execucao
4. Regras dinamicas

## Contrato

Este checklist corresponde, item a item, às instruções da seção `Documentação` no `AGENTS.md` pessoal vigente no momento de criação da skill. Regras de Javadoc e comentários pertencem à etapa Java.

- **Fonte**: `AGENTS.md#Documentação`
- **SHA-256 da seção normalizada**: `5c53404677cee54f93787b042ce81206d71957981ba717e2a22dec124aa19936`
- **Quantidade**: 14 regras

Em execução, usar as regras vigentes segundo a precedência aplicável. O texto abaixo é uma baseline verificável, não autorização para ignorar regras novas, alteradas ou mais específicas.

## Classificacao operacional

- `direct`: candidato a correção direta somente quando mecânico, semanticamente neutro e validável.
- `conditional`: corrigir somente após provar que significado, contrato, intenção e escopo não mudam.
- `defer`: criar tarefa por padrão; exige conteúdo, decisão, reorganização ou validação humana.

A classificação é um limite máximo, não uma obrigação de corrigir. Dúvida ou evidência insuficiente sempre resulta em tarefa.

## Checklist de execucao

- [ ] DR-001 [conditional] Verificar: A documentação não é um espelho do código, mas o guia que explica intenções, decisões, contratos e responsabilidades, enquanto o código é responsável por executar o comportamento do sistema.
- [ ] DR-002 [conditional] Verificar: O código deve ser claro o suficiente para dispensar explicações óbvias, e a documentação deve focar no porquê, no como usar e no impacto das mudanças, evitando repetir implementações.
- [ ] DR-003 [defer] Verificar: Documentação redundante gera custo dobrado de manutenção e rapidamente se torna obsoleta, por isso deve complementar o código, nunca competir com ele.
- [ ] DR-004 [defer] Verificar: Toda nova funcionalidade, alteração relevante ou decisão técnica deve ser documentada de forma clara, objetiva e orientada ao próximo desenvolvedor.
- [ ] DR-005 [defer] Verificar: Documentação de projeto (vision, requirements, architecture, decisions, implementation, tickets) deve ficar dentro da pasta do próprio projeto (`/<project-root>/docs/...`), e não em `/docs` na raiz.
- [ ] DR-006 [defer] Verificar: O arquivo `docs/index.md` da raiz é o índice global do monorepo e deve permanecer na raiz.
- [ ] DR-007 [direct] Verificar: Utilizar o padrão GFM - GitHub Flavored Markdown.
- [ ] DR-008 [direct] Verificar: Utilizar os blocos GFM para salientar informações: `[!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]`.
- [ ] DR-009 [defer] Verificar: A documentação deve explicar o que existe, para que serve, como utilizar, integrações, etc., preferencialmente com exemplos objetivos.
- [ ] DR-010 [conditional] Verificar: Evitar tutoriais longos ou explicações redundantes do código.
- [ ] DR-011 [conditional] Verificar: Focar em funcionalidades, requisitos, decisões importantes, integrações, convenções e diretrizes.
- [ ] DR-012 [defer] Verificar: Código e documentação devem evoluir juntos.
- [ ] DR-013 [defer] Verificar: Alterações que impactem comportamento ou uso devem refletir na documentação correspondente.
- [ ] DR-014 [defer] Verificar: Evitar duplicar informações entre código e `docs` para reduzir custo de manutenção e informações obsoletas.

## Regras dinamicas

Depois de aplicar DR-001 a DR-014, comparar a seção-fonte vigente, as instruções do usuário, os `AGENTS.md` aplicáveis e agentes especializados com esta baseline.

- Registrar regras adicionais ou alteradas como `DR-DYN-001`, `DR-DYN-002` e assim por diante.
- Registrar fonte, precedência, texto e evidência de cada regra dinâmica no relatório.
- Marcar regra estática removida ou substituída como `not-applicable` e explicar o drift.
- Resolver conflitos pela precedência vigente; nunca combinar regras incompatíveis silenciosamente.
