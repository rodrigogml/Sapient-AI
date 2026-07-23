# Database MySQL Rules Checklist

## Baseline

- **Source**: `AGENTS-DATABASE.md`
- **SHA-256**: `887fbdac46f03f9b6f2dc75d96587f8af16093b964e7a2c206aed4bbcc26d505`
- **Static rules**: 85

Classification is the maximum autonomy. `direct` still requires every scope, safety, immutability, and validation gate; uncertainty always becomes a task.

## Execution checklist

- [ ] DBR-001 [conditional] Verificar: scripts SQL criados ou alterados são MySQL e tornam a etapa aplicável.
- [ ] DBR-002 [conditional] Verificar: modelagem de schemas, tabelas, colunas, chaves, constraints, índices e objetos de banco torna a etapa aplicável.
- [ ] DBR-003 [conditional] Verificar: entidades persistidas incluídas possuem impacto de banco identificável.
- [ ] DBR-004 [conditional] Verificar: configuração JPA/Hibernate incluída afeta nomes físicos de tabelas ou colunas.
- [ ] DBR-005 [defer] Verificar: schemas, tabelas, colunas, constraints e índices usam inglês.
- [ ] DBR-006 [direct] Verificar: comentários SQL necessários podem estar em português e permanecem claros.
- [ ] DBR-007 [defer] Verificar: tabelas e colunas usam `camelCase` sem underscore fora das exceções.
- [ ] DBR-008 [defer] Verificar: nomes são claros, singulares e sem abreviações obscuras.
- [ ] DBR-009 [defer] Verificar: colunas têm exatamente o nome do atributo correspondente da Entity.
- [ ] DBR-010 [defer] Verificar: underscore aparece somente em N:N ou prefixo de módulo/domínio.
- [ ] DBR-011 [conditional] Verificar: nomes como `user_userGroup` representam relacionamento N:N válido.
- [ ] DBR-012 [conditional] Verificar: nomes como `security_user` representam prefixo de módulo válido.
- [ ] DBR-013 [conditional] Verificar: nomes como `security_user_userGroup` combinam módulo e relacionamento válidos.
- [ ] DBR-014 [defer] Verificar: prefixo de módulo segue `<module>_<entityName>`.
- [ ] DBR-015 [defer] Verificar: constraints usam `snake_case` com prefixo curto `pk`, `fk` ou `uk`.
- [ ] DBR-016 [defer] Verificar: índices têm nome curto, objetivo e orientado à consulta atendida.
- [ ] DBR-017 [defer] Verificar: database/schema usa `CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci`.
- [ ] DBR-018 [defer] Verificar: charset e collation são definidos em `CREATE DATABASE`, não nas tabelas.
- [ ] DBR-019 [defer] Verificar: todo `CREATE TABLE` usa `ENGINE=InnoDB`, salvo exceção explícita.
- [ ] DBR-020 [defer] Verificar: `CREATE TABLE` não declara `CHARSET` ou `COLLATE`.
- [ ] DBR-021 [defer] Verificar: PK padrão é `id BIGINT AUTO_INCREMENT`.
- [ ] DBR-022 [defer] Verificar: relacionamento N:N puro não possui coluna `id`.
- [ ] DBR-023 [defer] Verificar: relacionamento N:N com atributos possui `id` e Entity própria.
- [ ] DBR-024 [defer] Verificar: FK começa com `id` seguido da tabela referenciada, como `idUser`.
- [ ] DBR-025 [defer] Verificar: múltiplas FKs para a mesma tabela usam a função do vínculo, como `idCreatedByUser`.
- [ ] DBR-026 [defer] Verificar: FKs ficam preferencialmente logo após a PK.
- [ ] DBR-027 [defer] Verificar: alterações usam `AFTER` quando posição é relevante à legibilidade.
- [ ] DBR-028 [defer] Verificar: `ON DELETE` e `ON UPDATE` são explícitos quando diferem do padrão do projeto.
- [ ] DBR-029 [defer] Verificar: auditoria temporal usa `createdAt` e `updatedAt`.
- [ ] DBR-030 [defer] Verificar: tipos MySQL são compatíveis com o mapeamento Java/JPA.
- [ ] DBR-031 [defer] Verificar: segredos não são armazenados em texto puro quando exigem proteção.
- [ ] DBR-032 [defer] Verificar: Spring/Hibernate configura `spring.jpa.hibernate.naming.physical-strategy=org.hibernate.boot.model.naming.PhysicalNamingStrategyStandardImpl`.
- [ ] DBR-033 [conditional] Verificar: a estratégia física impede renomeação automática divergente das annotations.
- [ ] DBR-034 [defer] Verificar: Entity, annotations JPA e scripts SQL permanecem sincronizados.
- [ ] DBR-035 [defer] Verificar: alteração de schema atualiza init e update incremental aplicável.
- [ ] DBR-036 [defer] Verificar: scripts de criação ficam em `src/main/resources/db/init/` ou padrão mais específico.
- [ ] DBR-037 [defer] Verificar: scripts init estão separados por responsabilidade.
- [ ] DBR-038 [defer] Verificar: `01-ddl.sql` contém database/schema, charset, collation, usuários, permissões e estrutura.
- [ ] DBR-039 [defer] Verificar: `02-seed.sql` contém somente dados obrigatórios para inicialização.
- [ ] DBR-040 [defer] Verificar: `03-procedures.sql` contém procedures necessárias à base inicial.
- [ ] DBR-041 [defer] Verificar: `04-dev-test-data.sql` contém apenas dados de desenvolvimento, teste ou homologação.
- [ ] DBR-042 [defer] Verificar: `99-database-version.sql` contém somente o versionamento final do init.
- [ ] DBR-043 [direct] Verificar: primeira linha de `01-ddl.sql` é comentário com sugestão de `CREATE DATABASE` e charset/collation obrigatórios.
- [ ] DBR-044 [defer] Verificar: `01-ddl.sql` não contém `CREATE DATABASE` descomentado.
- [ ] DBR-045 [direct] Verificar: comentário inicial esclarece onde charset/collation são definidos.
- [ ] DBR-046 [defer] Verificar: init representa uma base nova já atualizada.
- [ ] DBR-047 [defer] Verificar: toda alteração estrutural aparece no init.
- [ ] DBR-048 [defer] Verificar: init possui arquivo final exclusivo de versão, preferencialmente `99-database-version.sql`.
- [ ] DBR-049 [defer] Verificar: arquivo de versão é o último script obrigatório do init.
- [ ] DBR-050 [defer] Verificar: arquivo final cria ou substitui `databaseVersion` com a versão final da base nova.
- [ ] DBR-051 [defer] Verificar: sem updates incrementais, versão inicial é `00000000000`.
- [ ] DBR-052 [defer] Verificar: com updates, versão do init é a forma compacta do último update.
- [ ] DBR-053 [defer] Verificar: novo update sincroniza init e `99-database-version.sql` para o mesmo estado/versão.
- [ ] DBR-054 [defer] Verificar: versões intermediárias não aparecem nos demais arquivos init sem exigência específica.
- [ ] DBR-055 [defer] Verificar: scripts não usam `USE`.
- [ ] DBR-056 [defer] Verificar: `CREATE TABLE` não usa `IF NOT EXISTS`.
- [ ] DBR-057 [defer] Verificar: objetos SQL não são qualificados com schema.
- [ ] DBR-058 [conditional] Verificar: qualificação entre schemas existe somente quando o projeto exige vínculo tenant-global.
- [ ] DBR-059 [defer] Verificar: versão do banco é exposta pela view `databaseVersion`.
- [ ] DBR-060 [defer] Verificar: `databaseVersion` retorna uma única coluna `version`.
- [ ] DBR-061 [defer] Verificar: arquivo `YYYYMMDD_XXX_update.sql` produz versão compacta `YYYYMMDDXXX`.
- [ ] DBR-062 [defer] Verificar: view de versão não declara `DEFINER`.
- [ ] DBR-063 [defer] Verificar: view de versão usa preferencialmente `SQL SECURITY INVOKER`.
- [ ] DBR-064 [defer] Verificar: view segue `CREATE OR REPLACE`, `SQL SECURITY INVOKER`, `VIEW databaseVersion AS SELECT 'YYYYMMDDXXX' AS version`.
- [ ] DBR-065 [defer] Verificar: updates ficam em `src/main/resources/db/update/` ou padrão mais específico.
- [ ] DBR-066 [defer] Verificar: arquivos de update existentes não são alterados por agente de IA.
- [ ] DBR-067 [defer] Verificar: correção de update existente é representada por novo update incremental.
- [ ] DBR-068 [defer] Verificar: alteração estrutural nova usa `YYYYMMDD_XXX_update.sql` com contador diário incremental.
- [ ] DBR-069 [defer] Verificar: todo update termina atualizando `databaseVersion` para sua própria versão compacta.
- [ ] DBR-070 [defer] Verificar: atualização da view é a última instrução lógica do update.
- [ ] DBR-071 [defer] Verificar: versão nunca é registrada antes das mudanças do update.
- [ ] DBR-072 [defer] Verificar: update criado por IA começa com `-- Arquivo de atualização do banco de dados, não pode ser alterado por agentes de IA.`
- [ ] DBR-073 [defer] Verificar: updates são determinísticos, revisáveis e compatíveis com bancos existentes.
- [ ] DBR-074 [defer] Verificar: migração destrutiva ou irreversível exige autorização explícita.
- [ ] DBR-075 [conditional] Verificar: regras multi-tenant são aplicadas somente quando schemas global/tenant estão declarados.
- [ ] DBR-076 [defer] Verificar: tenant pode referenciar global, mas global nunca referencia tenant.
- [ ] DBR-077 [defer] Verificar: FK tenant-global opcional usa `ON DELETE SET NULL`.
- [ ] DBR-078 [defer] Verificar: FK tenant-global obrigatória usa `ON DELETE CASCADE`.
- [ ] DBR-079 [defer] Verificar: FK tenant-global não usa `RESTRICT` nem `NO ACTION`.
- [ ] DBR-080 [defer] Verificar: scripts global e tenant permanecem separados.
- [ ] DBR-081 [conditional] Verificar: revisão cruza init, updates, entidades JPA e documentação de banco.
- [ ] DBR-082 [defer] Verificar: init e updates produzem o mesmo schema final.
- [ ] DBR-083 [defer] Verificar: nomes, tipos, nulidade, defaults, constraints, índices e FKs atendem ao contrato da aplicação.
- [ ] DBR-084 [conditional] Verificar: testes de schema existentes são preferidos para validação.
- [ ] DBR-085 [defer] Verificar: seed, fixtures e massa histórica não são alterados sem necessidade explícita.

## Evidence rules

- Cite repository-relative paths, SQL objects, Entity fields/annotations, and sanitized key names.
- Never copy values, credentials, connection strings, seed rows, or protected data into review artifacts.
- Mark a rule `not-applicable` only with a concrete scope/dialect reason.
- Group related rules in one RD task only when one coherent correction resolves them.
