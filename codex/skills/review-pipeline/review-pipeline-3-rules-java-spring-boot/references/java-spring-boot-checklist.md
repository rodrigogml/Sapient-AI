# Java Spring Boot Rules Checklist

## Baseline

- **Source**: `AGENTS-JAVA-SPRING-BOOT.md`
- **SHA-256**: `785e62d8fd6fd6e540c86bca86cc8465ea4810e410fa7f21268e1bf5f3c6ab57`
- **Static rules**: 85

The classification is the maximum permitted autonomy. `direct` still requires scope and validation gates; `conditional` requires contextual proof; `defer` always produces a task when violated.

## Execution checklist

- [ ] JSR-001 [conditional] Verificar: `src/main/java/` contém o código-fonte principal.
- [ ] JSR-002 [conditional] Verificar: `src/main/resources/` contém os recursos empacotados da aplicação.
- [ ] JSR-003 [conditional] Verificar: `src/test/java/` contém os testes automatizados.
- [ ] JSR-004 [conditional] Verificar: `src/test/resources/` contém os recursos de teste.
- [ ] JSR-005 [conditional] Verificar: `docs/` contém a documentação do projeto.
- [ ] JSR-006 [defer] Verificar: `pom.xml` define dependências, plugins e build Maven.
- [ ] JSR-007 [defer] Verificar: `application.properties` fica na raiz, nunca em `src/main/resources/`.
- [ ] JSR-008 [conditional] Verificar: requisitos formalmente separados ficam em `docs/requirements/`.
- [ ] JSR-009 [conditional] Verificar: decisões técnicas formalmente registradas ficam em `docs/decisions/`.
- [ ] JSR-010 [conditional] Verificar: documentação arquitetural específica fica em `docs/architecture/`.
- [ ] JSR-011 [defer] Verificar: `application.properties` fica na raiz e não é versionado.
- [ ] JSR-012 [direct] Verificar: `application.properties` está ignorado pelo controle de versão.
- [ ] JSR-013 [defer] Verificar: código-fonte não contém segredos, credenciais, URLs sensíveis ou configurações de ambiente.
- [ ] JSR-014 [defer] Verificar: configurações sensíveis e específicas do ambiente ficam em `application.properties`.
- [ ] JSR-015 [defer] Verificar: `application.properties` não usa variáveis de ambiente para redefinir propriedades.
- [ ] JSR-016 [conditional] Verificar: `application.properties.model` fica ao lado de `application.properties`.
- [ ] JSR-017 [conditional] Verificar: o `.model` é versionado, documenta cada atributo e sugere valores ou padrões.
- [ ] JSR-018 [conditional] Verificar: `application.properties` representa valores reais do ambiente sem expô-los na revisão.
- [ ] JSR-019 [conditional] Verificar: properties e `.model` têm as mesmas chaves e comentários na mesma ordem.
- [ ] JSR-020 [conditional] Verificar: ambos os arquivos têm cabeçalho explicando sincronização e papéis distintos.
- [ ] JSR-021 [defer] Verificar: package base usa `<group>.<project>`, lowercase e sem underscores.
- [ ] JSR-022 [defer] Verificar: classe principal Spring Boot fica diretamente no package base.
- [ ] JSR-023 [defer] Verificar: módulos de negócio são agrupados em `module`.
- [ ] JSR-024 [defer] Verificar: `ui` depende somente de `api` e `shared`, nunca de `backend`.
- [ ] JSR-025 [defer] Verificar: `api` depende somente de `shared`, nunca de `backend` ou `ui`.
- [ ] JSR-026 [defer] Verificar: `backend` implementa `api`, pode acessar `shared` e não depende de `ui`.
- [ ] JSR-027 [defer] Verificar: `shared` não depende de `api`, `backend` ou `ui`.
- [ ] JSR-028 [defer] Verificar: `entity` e `repository` permanecem no `backend`.
- [ ] JSR-029 [defer] Verificar: `service` não acessa `ui` e publica comportamento externo por `facade`.
- [ ] JSR-030 [defer] Verificar: `controller` não contém regra de negócio e delega para `facade` ou equivalente.
- [ ] JSR-031 [defer] Verificar: packages `config` representam corretamente o escopo configurado.
- [ ] JSR-032 [defer] Verificar: packages `dto` contêm transportes mutáveis apropriados à camada.
- [ ] JSR-033 [defer] Verificar: packages `vo` contêm valores imutáveis apropriados à camada.
- [ ] JSR-034 [defer] Verificar: enums públicas ficam em `api`/`shared` e internas no módulo backend.
- [ ] JSR-035 [defer] Verificar: exceptions propagáveis ficam exclusivamente em `shared.exception`.
- [ ] JSR-036 [defer] Verificar: contrato de facade fica em `api.facade` e implementação/orquestração no backend modular.
- [ ] JSR-037 [defer] Verificar: `component` e `view` são exclusivos de `ui` e não têm regra de negócio.
- [ ] JSR-038 [defer] Verificar: controller atua como borda HTTP, chama facade e não acessa repository nem regra de negócio.
- [ ] JSR-039 [defer] Verificar: facade publica operações completas, coordena services e concentra casos de uso.
- [ ] JSR-040 [defer] Verificar: service contém regra atômica reutilizável, manipula entity/repository e ignora UI/controller.
- [ ] JSR-041 [defer] Verificar: repository acessa dados, manipula somente entity e não contém regra de negócio.
- [ ] JSR-042 [defer] Verificar: entity permanece no backend e não é exposta para API ou UI.
- [ ] JSR-043 [defer] Verificar: DTO é transporte mutável entre camadas e contratos.
- [ ] JSR-044 [defer] Verificar: VO é imutável e preferencialmente definido como `record`.
- [ ] JSR-045 [defer] Verificar: não existe package `core` genérico e `module.platform` representa apenas base transversal real.
- [ ] JSR-046 [defer] Verificar: `api` contém somente contratos, controllers, facades e modelos expostos.
- [ ] JSR-047 [defer] Verificar: `backend` contém negócio, persistência, integrações internas e implementações de facade.
- [ ] JSR-048 [defer] Verificar: `ui` contém apresentação e não acessa `backend` diretamente.
- [ ] JSR-049 [defer] Verificar: `shared` contém somente contratos realmente transversais.
- [ ] JSR-050 [defer] Verificar: `shared.exception` contém exceptions propagáveis entre camadas/aplicações.
- [ ] JSR-051 [defer] Verificar: entity e repository do backend não são expostos para UI ou API.
- [ ] JSR-052 [defer] Verificar: service contém lógica de negócio atômica.
- [ ] JSR-053 [defer] Verificar: facade publica operações completas e coordena services.
- [ ] JSR-054 [defer] Verificar: testes em `src/test/java` espelham o package da classe testada.
- [ ] JSR-055 [defer] Verificar: controller não controla transação.
- [ ] JSR-056 [defer] Verificar: repository não declara transação de regra de negócio.
- [ ] JSR-057 [defer] Verificar: fronteira transacional está em facade ou service conforme o caso de uso.
- [ ] JSR-058 [defer] Verificar: consultas persistentes usam transação read-only.
- [ ] JSR-059 [defer] Verificar: escritas têm transação explícita na borda coordenadora.
- [ ] JSR-060 [defer] Verificar: Entity nunca é exposta para API, UI ou cliente externo.
- [ ] JSR-061 [defer] Verificar: requests, responses, facades e transportes usam DTO ou VO.
- [ ] JSR-062 [defer] Verificar: conversões entre Entity, DTO e VO ocorrem no backend.
- [ ] JSR-063 [defer] Verificar: DTO, VO e Entity não contêm regra de negócio.
- [ ] JSR-064 [defer] Verificar: Bean Validation estrutural pertence ao DTO.
- [ ] JSR-065 [defer] Verificar: regras de negócio pertencem ao service.
- [ ] JSR-066 [defer] Verificar: unicidade é validada em service/repository e reforçada no banco quando aplicável.
- [ ] JSR-067 [defer] Verificar: controller valida somente o contrato necessário para delegação.
- [ ] JSR-068 [defer] Verificar: repository estende `JpaRepository<Entity, PK>`.
- [ ] JSR-069 [defer] Verificar: repository manipula somente Entity.
- [ ] JSR-070 [defer] Verificar: repository não contém regra de negócio.
- [ ] JSR-071 [defer] Verificar: mudanças persistentes com impacto estrutural dependem das regras do agente de banco.
- [ ] JSR-072 [defer] Verificar: controller é fino e delega para facade.
- [ ] JSR-073 [defer] Verificar: paths REST são estáveis, lowercase e orientados a recurso.
- [ ] JSR-074 [defer] Verificar: requests e responses REST usam DTO/VO, nunca Entity.
- [ ] JSR-075 [defer] Verificar: erros REST têm contrato consistente baseado em `shared.exception`.
- [ ] JSR-076 [defer] Verificar: testes ficam em `src/test/java` no package da classe testada.
- [ ] JSR-077 [conditional] Verificar: testes seguem o agente Java vigente.
- [ ] JSR-078 [defer] Verificar: grupos de configuração tipados usam `@ConfigurationProperties`.
- [ ] JSR-079 [defer] Verificar: classes `Config` ficam no package `config` do escopo.
- [ ] JSR-080 [defer] Verificar: beans são declarados no menor escopo aplicável.
- [ ] JSR-081 [conditional] Verificar: configurações estão refletidas em `application.properties.model`.
- [ ] JSR-082 [defer] Verificar: configuração não é duplicada entre código e properties.
- [ ] JSR-083 [defer] Verificar: textos visíveis ao usuário usam i18n.
- [ ] JSR-084 [defer] Verificar: chaves i18n são estáveis e agrupadas por contexto funcional.
- [ ] JSR-085 [defer] Verificar: código não espalha texto fixo de UI, validação ou erro.

## Evidence rules

- Cite repository-relative paths and symbols or line references.
- Redact values from configuration and security findings.
- Use `not-applicable` only with a concrete scope reason.
- Use one RS task for one coherent correction; a task may cite multiple related JSR rules.
