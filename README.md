# Sapient-AI

Repositorio de definicoes, instrucoes, agents, skills e profiles para configurar e melhorar o uso de plataformas de IA, com foco inicial em Codex.

Este repositorio nao e uma aplicacao executavel. Ele funciona como um acervo versionado de arquivos que orientam agentes, ferramentas e fluxos de trabalho baseados em IA.

> [!NOTE]
> O Sapient-AI tem como base as skills e funcionalidades do [Claude Code Toolkit (cstk)](https://github.com/JotJunior/cstk), projeto criado e mantido por [João Zanon (JotJunior)](https://github.com/JotJunior). O projeto de origem é distribuído sob a [licença MIT](https://github.com/JotJunior/cstk/blob/main/LICENSE).

## Proposito

O objetivo do Sapient-AI e centralizar configuracoes e instrucoes reutilizaveis para evitar arquivos dispersos, facilitar evolucao incremental e manter uma organizacao clara por plataforma.

O repositorio deve ser util desde o primeiro artefato publicado. A estrutura pode evoluir conforme surgirem novas necessidades, novos agents, novas skills e novos profiles.

## Escopo

Este repositorio deve conter:

- instrucoes globais de usuario;
- definicoes de agents;
- colecoes de skills;
- profiles e configuracoes por plataforma;
- instrucoes por projeto ou por tipo de projeto;
- documentos auxiliares sobre uso, convencoes e organizacao.

Este repositorio nao tem como objetivo:

- entregar uma aplicacao executavel;
- manter metas de produto, prazo ou escopo fechado;
- cobrir todas as plataformas de IA desde o inicio;
- armazenar credenciais, dados sensiveis ou informacoes privadas.

## Estrutura Atual

A organizacao primaria do repositorio e por plataforma. Dentro de cada plataforma, os artefatos sao agrupados por contexto, funcionalidade ou fluxo de trabalho.

```text
codex/
  agentes/
    README.md
  skills/
    dev-pipeline/
      1-discovery-briefing/
        agents/
        references/
        SKILL.md
      2-discovery-constitution/
        evals/
        templates/
        SKILL.md
    review-pipeline/
      review-pipeline-1-starting-discovery/
        agents/
        references/
        scripts/
        templates/
        SKILL.md
      review-pipeline-2-rules-java-code/
        agents/
        references/
        scripts/
        templates/
        SKILL.md
      review-pipeline-3-rules-java-spring-boot/
        agents/
        references/
        scripts/
        templates/
        SKILL.md
      review-pipeline-4-rules-database-mysql/
        agents/
        references/
        scripts/
        templates/
        SKILL.md
      shared/
        pipeline.json
        references/
        scripts/
        templates/
docs/
  briefing/
```

### `codex/`

Agrupa artefatos especificos para Codex. Esta e a plataforma inicial e principal do repositorio.

### `codex/agentes/`

Agrupa definicoes de agentes customizados para Codex. Use esta pasta para agentes independentes das skills ou para composicoes que coordenem multiplas skills.

### `codex/skills/`

Agrupa colecoes de skills para Codex, separando os fluxos reutilizaveis das definicoes de agentes.

### `codex/skills/dev-pipeline/`

Agrupa skills, agents, referencias, templates e avaliacoes relacionadas ao pipeline de desenvolvimento usado com Codex.

### `codex/skills/review-pipeline/`

Agrupa as skills sequenciais de revisao de codigo. Cada ciclo e iniciado a partir de `main`, executado em branch exclusivo e documentado na pasta `reviews/` do projeto revisado.

## Fluxo Dev Pipeline

O conjunto `codex/skills/dev-pipeline/` documenta um fluxo SDD completo para conduzir trabalho de desenvolvimento com Codex, desde discovery ate execucao, revisao e correcao de bugs. A regra geral e avancar de contexto para governanca, requisitos, planejamento, backlog e implementacao, usando analises read-only como gates antes de alterar codigo.

```mermaid
flowchart TD
    A["1. Discovery - Briefing"] --> B["2. Discovery - Constitution"]
    B --> C["3. Specification - Specify"]
    C --> D["4. Specification - Clarify"]
    D --> E["5. Planning - Plan"]
    E --> F["6. Planning - Interface Design (conditional)"]
    F --> G["7. Planning - Checklist"]
    G --> H["8. Implementation - Create Tasks"]
    H --> I["9. Implementation - Analyze"]
    I --> J["10. Implementation - Execute Task"]
    J --> K["11. Implementation - Review Task"]
    J --> L["12. Implementation - Bugfix"]
    L --> D
    L --> F
    L --> I
```

Resumo das etapas:

- `1-discovery-briefing`: captura visao, usuarios, interfaces/canais, escopo, restricoes, contexto tecnico, qualidade e evolucao esperada.
- `2-discovery-constitution`: transforma o contexto em principios de governanca, qualidade, arquitetura e processo.
- `3-specification-specify`: cria uma spec funcional focada no que a feature deve entregar e por que ela existe.
- `4-specification-clarify`: resolve ambiguidades de uma spec existente e integra as respostas no proprio documento.
- `5-planning-plan`: define o como tecnico, incluindo arquitetura, catalogo tecnologico das superficies humanas, pesquisa, modelo de dados, contratos e quickstart.
- `6-planning-interface-design`: quando aplicavel, detalha telas, comandos, estados, responsividade/adaptacao, acessibilidade, integracoes e rastreabilidade antes do backlog.
- `7-planning-checklist`: valida a qualidade dos requisitos e do contrato de interface escritos, sem testar implementacao.
- `8-implementation-create-tasks`: converte spec, plano, interface spec e gaps de checklist em um backlog executavel.
- `9-implementation-analyze`: cruza spec, plan, interface spec, contracts e tasks em modo read-only para detectar drift, gaps, duplicidades e violacoes de governanca.
- `10-implementation-execute-task`: executa uma tarefa do backlog ponta a ponta, valida e sincroniza o `tasks.md`.
- `11-implementation-review-task`: revisa progresso, bloqueios, inconsistencias e proximas tarefas recomendadas.
- `12-implementation-bugfix`: investiga e corrige bugs rastreando o fluxo completo antes de aplicar patches.

### Migracao da numeracao anterior

A inclusao de Interface Design tornou a numeracao posterior incompativel. Nao ha aliases duplicados; atualize invocacoes e referencias conforme a tabela:

| Etapa anterior | Etapa atual |
|----------------|-------------|
| `6-planning-checklist` | `7-planning-checklist` |
| `7-implementation-create-tasks` | `8-implementation-create-tasks` |
| `8-implementation-analyze` | `9-implementation-analyze` |
| `9-implementation-execute-task` | `10-implementation-execute-task` |
| `10-implementation-review-task` | `11-implementation-review-task` |
| `11-implementation-bugfix` | `12-implementation-bugfix` |

O discovery registra quais canais humanos o produto necessita. `5-planning-plan` consolida tecnologias e linguagens em `docs/architecture/interaction-surfaces.md`; a etapa 6 cria `docs/specs/{feature}/interface-spec.md` apenas para features que afetam uma superficie humana.

Para mudancas pequenas, o pipeline nao precisa ser aplicado integralmente. A triagem da propria etapa `3-specification-specify` deve indicar quando executar direto, usar bugfix, criar ADR ou seguir o fluxo SDD completo.

### `codex/skills/dev-pipeline/[etapa]/`

Agrupa os arquivos de uma etapa especifica do pipeline. Cada etapa pode conter `SKILL.md`, referencias, templates, agents, evals ou outros arquivos exigidos pela propria skill.

## Fluxo Review Pipeline

O conjunto `codex/skills/review-pipeline/` conduz revisoes progressivas desde a escolha do escopo ate a correcao dos problemas encontrados. O pipeline permite apenas um ciclo pendente por repositorio para evitar escopos concorrentes e conflitos posteriores de merge.

```mermaid
flowchart TD
    A["1. Starting Discovery"] --> B["2. Rules Java Code"]
    B --> C["3. Rules Java Spring Boot"]
    C --> D["4. Rules Database MySQL"]
    D --> E["5. Rules Documentation"]
    E --> F["6. Quality Tests"]
    F --> G["7. Contracts and Integrations"]
    G --> H["8. Behavior and Bugs"]
    H --> I["9. Findings Adjudication"]
    I --> J["10. Execution Corrections"]
```

As etapas disponiveis sao:

- `review-pipeline-1-starting-discovery`: sincroniza `main`, bloqueia quando existe outra revisao pendente, estuda o repositorio, escolhe uma funcionalidade coesa, cria `reviews/YYYYMMDD_XXX/discovery.md` e publica `review-YYYYMMDD_XXX`.
- `review-pipeline-2-rules-java-code`: revisa exclusivamente os arquivos Java do escopo contra regras vigentes, corrige violacoes locais de baixo risco e registra trabalho complexo em `reviews/YYYYMMDD_XXX/tasks.md`.
- `review-pipeline-3-rules-java-spring-boot`: revisa projetos Spring Boot intersectados pelo escopo quanto a estrutura Maven, configuracao, arquitetura de packages e camadas, transacoes, persistencia, REST, testes e i18n; correcoes complexas viram tarefas `RS` imutaveis.
- `review-pipeline-4-rules-database-mysql`: revisa scripts, schemas, mapeamentos persistentes, init, updates, versionamento e multi-tenancy MySQL; mudancas semanticas ou historicas viram tarefas `RD` imutaveis.
- `review-pipeline-5-rules-documentation`: verifica localizacao, finalidade, formato, atualidade e consistencia da documentacao relacionada ao escopo; pendencias viram tarefas `DC` imutaveis.
- `review-pipeline-6-quality-tests`: avalia cobertura comportamental, limites, clareza, determinismo e protecao contra regressoes sem alterar testes nesta etapa; lacunas viram tarefas `QT` imutaveis.
- `review-pipeline-7-analysis-contracts-integrations`: rastreia contratos entre camadas, modulos, APIs, persistencia, configuracao, eventos e servicos externos; divergencias viram tarefas `CI` imutaveis.
- `review-pipeline-8-analysis-behavior-bugs`: investiga defeitos comportamentais por hipoteses e evidencias locais seguras; achados viram tarefas `BG` imutaveis.
- `review-pipeline-9-planning-findings-adjudication`: consolida achados, dependencias, conflitos e riscos, separando execucao autonoma das decisoes que exigem o usuario.
- `review-pipeline-10-execution-corrections`: executa as correcoes autorizadas em ondas, registra eventos imutaveis, valida os resultados e conclui ou bloqueia o ciclo.

O diretorio `shared/` define o contrato append-only e o validador de `tasks.md` usado por todas as etapas. O arquivo `shared/pipeline.json` e a fonte unica da ordem, predecessores, relatorios, aplicabilidade e prefixos; cada discovery fixa a versao do pipeline usada no ciclo. As proximas skills serao adicionadas progressivamente, mantendo o mesmo baseline e escopo registrados no discovery.

A versao do pipeline usa SemVer: `patch` para ajustes compativeis, `minor` para inclusao de etapa ao final e `major` para mudanca incompativel de schema, ordem ou contrato. Um ciclo com versao divergente deve parar e exigir decisao explicita; nao migra silenciosamente durante a revisao.

### `docs/`

Agrupa documentacao do proprio repositorio, incluindo briefings, decisoes, convencoes e orientacoes de uso.

## Plataformas

A plataforma inicial e:

1. Codex

Claude e outras plataformas podem ser adicionadas quando houver uso real ou necessidade concreta. Quando isso acontecer, a tendencia e criar uma pasta propria na raiz, por exemplo:

```text
claude/
```

## Formatos

Markdown e o formato principal para instrucoes, documentacao e definicoes legiveis.

Outros formatos, como JSON, YAML, TOML ou scripts de apoio, podem ser usados quando forem exigidos por uma plataforma, agent, skill ou fluxo de trabalho.

## Versionamento e Releases

Este repositorio distribui instrucoes e definicoes versionadas, nao uma aplicacao executavel. Uma release consiste exclusivamente em uma tag Git que identifica um estado fechado do branch `main`.

- O formato da tag e `VMAJOR.MINOR.REVISION`, com `V` maiusculo, por exemplo `V1.0.0`.
- Nao sao gerados ou publicados binarios, pacotes, arquivos compactados ou outros artefatos.
- Nao e necessario criar um objeto GitHub Release; a tag Git e a referencia oficial da versao.
- A versao inicial, quando ainda nao existir nenhuma tag valida, e `V1.0.0`.
- Uma tag publicada e imutavel: nao deve ser movida, recriada ou reutilizada. Qualquer correcao exige uma nova versao.

O incremento segue estas regras:

- `MAJOR`: alteracoes amplas, reorganizacoes relevantes ou mudancas incompativeis; zera `MINOR` e `REVISION`.
- `MINOR`: novas instrucoes, agents, skills ou capacidades compativeis; zera `REVISION`.
- `REVISION`: correcoes e refinamentos compativeis que nao ampliam substancialmente as capacidades.

O procedimento de release e:

1. Integrar as alteracoes ao `main` exclusivamente por pull request.
2. Confirmar que o `main` local esta limpo e sincronizado com `origin/main`.
3. Identificar a maior tag valida e calcular a proxima versao conforme o impacto das alteracoes.
4. Criar uma tag anotada no commit integrado: `git tag -a VMAJOR.MINOR.REVISION -m "Release VMAJOR.MINOR.REVISION"`.
5. Publicar somente a nova tag: `git push origin VMAJOR.MINOR.REVISION`.

> [!NOTE]
> A versao da release do repositorio e independente das versoes internas de contratos ou pipelines. Por exemplo, a versao registrada em `review-pipeline/shared/pipeline.json` controla a compatibilidade daquele fluxo e nao substitui a tag da release.

## Padroes de Qualidade

Os artefatos devem priorizar:

- clareza e utilidade pratica;
- compatibilidade com os contratos da plataforma alvo;
- documentacao suficiente para uso e manutencao;
- seguranca e privacidade no conteudo versionado.

Evite incluir credenciais, tokens, dados pessoais sensiveis, segredos operacionais ou instrucoes que possam induzir comportamento inseguro.

## Evolucao

O repositorio deve crescer de forma natural, conforme o uso real. Nao ha prazo fixo nem obrigatoriedade de completar uma lista fechada de funcionalidades.

Quando uma nova estrutura, convencao ou plataforma for adicionada, prefira documentar a decisao de forma objetiva para facilitar manutencao futura.

## Discovery

Briefings de discovery devem ser salvos em `docs/briefing/YYYYMMDD-briefing.md`, conforme a skill `codex/skills/dev-pipeline/1-discovery-briefing/`.
