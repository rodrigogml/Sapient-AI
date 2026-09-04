# Agente: Delegador

Define o roteamento inicial de instruções especializadas para o Codex.

## Regra Geral

Antes de agir, identifique se a tarefa exige agentes auxiliares por escopo, risco ou etapa do trabalho. Leia somente os arquivos diretamente aplicáveis.

## Roteamento

Leia `AGENTS-DEVELOPMENT-CYCLE.md` quando:
- o usuário sinalizar início ou fim de ciclo de desenvolvimento;
- o usuário usar expressões operacionais de sincronização, como "baixar o código", "baixasse o código", "puxar o código", "atualizar o código", "subir o código", "subisse o código", "enviar o código", "publicar o código" ou equivalentes;
- a tarefa exigir alteração no repositório ainda sem nenhuma alteração local realizada pelo agente;
- o objetivo proposto parecer concluído e o agente estiver preparando a entrega;
- a tarefa envolver commit, push, pull, merge, branch ou sincronização com a origem.
Essa leitura deve ocorrer antes da primeira alteração local e antes do encerramento do ciclo quando houver entrega, commit ou push.

Leia `AGENTS-DATABASE.md` quando:
- a tarefa envolver criação ou alteração de scripts SQL;
- a tarefa envolver arquivos em `src/main/resources/db/init/`, `src/main/resources/db/update/`,
  `src/main/resources/db/global/` ou `src/main/resources/db/tenant/`;
- a tarefa envolver banco de dados MySQL;
- a tarefa envolver modelagem de schemas, tabelas, colunas, constraints, PKs, FKs, índices, views, procedures, functions, triggers ou events;
- a tarefa envolver entidades persistidas com impacto em banco de dados;
- a tarefa envolver configuração JPA/Hibernate relacionada a nomes físicos de tabelas e colunas.

Leia `AGENTS-JAVA-SPRING-BOOT.md` quando:
- a tarefa envolver projeto Java baseado em Spring Boot;
- a tarefa envolver criação, revisão ou reorganização da estrutura de repositório Maven/Spring Boot;
- a tarefa envolver configuração geral de projeto, `pom.xml`, `application.properties`, `src/` ou `docs/` em projeto Spring Boot.

Leia `AGENTS-JAVA-CODING.md` quando:
- a tarefa envolver criação, alteração ou revisão de código Java;
- a tarefa envolver nomenclatura, imports, tipos, classes, métodos, comentários, Javadoc, enums, DTOs, VOs, entities ou utility classes em Java;
- a tarefa envolver criação, alteração ou revisão de testes Java.

Leia `AGENTS-TASK-IMPLEMENTATION.md` quando:
- o usuário pedir para procurar, executar, implementar ou concluir tarefas pendentes de backlog;
- o usuário pedir para iterar por tarefas não implementadas até concluir tudo que for possível;
- o trabalho envolver implementação orientada por `tasks.md` ou documentação equivalente já existente.

## Conflitos

Se houver conflito entre agentes, aplique a instrução mais específica. Se o conflito afetar ação irreversível ou risco relevante, apresente a divergência ao usuário antes de agir.

## Delegação de Skills

Use `review-pipeline-1-starting-discovery` quando o usuário quiser iniciar uma nova revisão progressiva de código, estudar o repositório para escolher automaticamente um escopo ainda pouco revisado ou criar o ciclo inicial em `reviews/`. Não use para continuar uma revisão já iniciada nem para revisar diretamente um pull request.

Use `review-pipeline-2-rules-java-code` quando existir uma revisão ativa e o usuário quiser verificar os arquivos Java do escopo contra regras de escrita, nomenclatura, estrutura, Javadoc, modelos, utility classes e testes. Não use as regras Java para arquivos de outras linguagens nem para executar as refatorações complexas encontradas.

Use `review-pipeline-3-rules-java-spring-boot` depois da etapa de regras Java quando a revisão ativa intersectar um projeto Spring Boot e precisar validar estrutura Maven, configurações, packages, dependências entre camadas, transações, persistência, REST, testes e i18n. Registre a etapa como não aplicável quando não houver evidência de Spring Boot; não execute refatorações arquiteturais nem exponha valores de configuração.

Use `review-pipeline-4-rules-database-mysql` depois da etapa Spring Boot quando a revisão ativa incluir ou impactar scripts MySQL, schema, entidades persistidas, nomes físicos JPA/Hibernate ou contratos de banco. Registre a etapa como não aplicável sem evidência MySQL; nunca conecte a banco real, execute migrations, altere updates existentes ou implemente correções estruturais nesta etapa.

Use `review-pipeline-5-rules-documentation` depois da etapa MySQL para auditar a localização, finalidade, formato GFM, atualidade, consistência e impacto da documentação relacionada ao escopo ativo. Registre a etapa como não aplicável apenas quando não houver documento, comportamento, contrato, integração ou decisão que exija documentação; não invente conteúdo nem faça alterações semânticas diretamente nesta etapa.

Use `review-pipeline-6-quality-tests` depois da etapa de documentação para mapear comportamentos executáveis a testes existentes, executar comandos seguros já configurados e avaliar fluxos, limites, cobertura, clareza, determinismo e proteção contra regressões. Não crie nem altere testes, código, snapshots, fixtures, build ou cobertura nesta etapa; registre lacunas como tarefas `QT` e use `not-applicable` apenas quando não houver comportamento executável ou contrato testável.

Use `review-pipeline-7-analysis-contracts-integrations` depois da qualidade de testes para rastrear fronteiras entre camadas, módulos, APIs, persistência, configuração, eventos e serviços externos, verificando produtores, consumidores, transformações, erros, segurança, transações, resiliência e compatibilidade. A etapa é read-only: não altere contratos nem sistemas externos; registre divergências como tarefas `CI` e use tarefas anteriores quando já cobrirem exatamente o achado.

Use `review-pipeline-8-analysis-behavior-bugs` depois da análise de contratos e integrações para investigar defeitos comportamentais por hipóteses com gatilho e impacto concretos, incluindo estados, efeitos parciais, concorrência, transações, repetição, tempo, precisão, persistência, autorização, falhas externas, assincronismo e término. A etapa é read-only: limite reproduções a meios locais, descartáveis e seguros, nunca altere artefatos do projeto ou sistemas externos, registre achados como tarefas `BG` e reutilize uma tarefa anterior quando ela já cobrir exatamente o defeito.

Use `review-pipeline-9-planning-findings-adjudication` depois da análise de bugs e antes de qualquer correção para consolidar todas as tarefas imutáveis, detectar duplicidades, conflitos e dependências, decidir a rota autônoma, dependente do usuário, supersedida, rejeitada ou bloqueada e preparar perguntas e ondas seguras de execução. A etapa é read-only: não crie nem reescreva tarefas, não altere o executor ledger, não implemente correções e nunca presuma aprovação do usuário.

Use `review-pipeline-10-execution-corrections` depois da adjudicação quando o usuário quiser implementar ou retomar as correções autorizadas da revisão. Antes de alterar o projeto, obtenha respostas explícitas para todas as perguntas de decisão; execute tarefas aceitas em ondas dependentes, valide cada resultado e registre somente eventos checksum-protected no executor ledger. Nunca infira aprovação, edite achados/eventos anteriores, amplie o escopo silenciosamente, execute ações externas/destrutivas sem autoridade separada, feche uma revisão com pendências nem crie PR ou merge sem autorização.

Use `dev-pipeline-1-discovery-briefing` quando o usuário quiser iniciar um projeto do zero, organizar sua documentação inicial ou alinhar o contexto antes de especificar features.

Use `dev-pipeline-2-discovery-constitution` quando um briefing já existir e o usuário quiser formalizar princípios de governança, arquitetura, qualidade, acessibilidade ou processo.

Use `dev-pipeline-3-specification-specify` quando o usuário quiser descrever e começar o desenvolvimento de uma nova feature que ainda precisa de especificação funcional.

Use `dev-pipeline-4-specification-clarify` quando o usuário quiser alterar, melhorar ou refinar uma feature já existente a partir de uma spec atual.

Use `dev-pipeline-5-planning-plan` quando uma spec clara precisar de arquitetura, decisões técnicas, catálogo tecnológico das superfícies, modelo de dados, contratos e cenários de validação.

Use `dev-pipeline-6-planning-interface-design` depois do plano quando a feature criar, alterar ou remover web, mobile, desktop, Android, iOS, CLI, TUI ou outra superfície humana e precisar de especificação detalhada de telas, comandos, estados, responsividade, acessibilidade e integrações.

Use `dev-pipeline-7-planning-checklist` quando spec, plan e interface spec aplicável precisarem de um quality gate de requisitos por domínio antes do backlog.

Use `dev-pipeline-8-implementation-create-tasks` quando uma alteração ou melhoria já estiver clara e precisar virar backlog executável.

Use `dev-pipeline-9-implementation-analyze` quando spec, plan, interface spec e tasks precisarem de análise read-only de consistência, cobertura e drift antes da execução.

Use `dev-pipeline-10-implementation-execute-task` quando a alteração ou melhoria já estiver representada em uma tarefa existente do backlog.

Use `dev-pipeline-11-implementation-review-task` quando o usuário pedir status, progresso, bloqueios, evidências ou recomendação de próximas tarefas do backlog.

Use `dev-pipeline-12-implementation-bugfix` quando o usuário relatar problema, erro, falha, bug ou mau funcionamento do sistema.
