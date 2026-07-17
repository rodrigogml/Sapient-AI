# Java Code Rules Checklist

## Sumario

1. Contrato
2. Classificacao operacional
3. Checklist de execucao
4. Regras dinamicas

## Contrato

Este checklist corresponde, item a item, às instruções vigentes de `AGENTS-JAVA-CODING.md` no momento de criação da skill.

- **Fonte**: `AGENTS-JAVA-CODING.md`
- **SHA-256**: `28745bf1e90fbf19f9470bdc95a99dfbb822f4c6f47286f8de099fcc3a814fe0`
- **Quantidade**: 83 regras

Em execução, usar a regra vigente segundo o roteamento aplicável. O texto abaixo é uma baseline verificável, não autorização para ignorar regras novas, alteradas ou mais específicas.

## Classificacao operacional

- `direct`: candidato a correção direta quando local, comportamentalmente neutro e validável.
- `conditional`: corrigir somente após confirmar que não há impacto em contratos, reflexão, serialização, persistência, runners ou arquivos fora do escopo.
- `defer`: criar tarefa por padrão; exige refatoração, decisão de design ou alteração potencialmente ampla.

A classificação é um limite máximo, não uma obrigação de corrigir. Dúvida ou validação insuficiente sempre resulta em tarefa.

## Checklist de execucao

### Idioma e Encoding

- [ ] JCR-001 [direct] Verificar: Código, identificadores e APIs devem ser escritos em inglês.
- [ ] JCR-002 [direct] Verificar: Comentários e Javadocs devem ser escritos em português.
- [ ] JCR-003 [direct] Verificar: Preserve o encoding original do arquivo.
- [ ] JCR-004 [direct] Verificar: Novos arquivos devem usar UTF-8 limpo, sem BOM.
### Nomenclatura

- [ ] JCR-005 [direct] Verificar: Classes, interfaces, enums, records e annotations: `PascalCase`.
- [ ] JCR-006 [direct] Verificar: Métodos, variáveis, campos e parâmetros: `camelCase`.
- [ ] JCR-007 [direct] Verificar: Constantes: `UPPER_SNAKE_CASE`.
- [ ] JCR-008 [direct] Verificar: Packages: lowercase, sem underscores.
- [ ] JCR-009 [direct] Verificar: Prefira package no singular.
- [ ] JCR-010 [direct] Verificar: Exceções ao singular: use `enums` e `interfaces`, pois `enum` e `interface` são palavras reservadas do Java.
- [ ] JCR-011 [direct] Verificar: Use `util`, nunca `utils`.
- [ ] JCR-012 [conditional] Verificar: Arquivos Java devem ter o mesmo nome da classe pública.
- [ ] JCR-013 [direct] Verificar: Não use abreviações obscuras.
- [ ] JCR-014 [direct] Verificar: Não use nomes genéricos quando houver conceito de domínio claro.
### Tipos, Imports e Estrutura

- [ ] JCR-015 [direct] Verificar: Não use `var`; declare tipos explicitamente.
- [ ] JCR-016 [direct] Verificar: Não use `canonicalName`; prefira imports.
- [ ] JCR-017 [direct] Verificar: Prefira imports explícitos; evite nomes totalmente qualificados no corpo do código.
- [ ] JCR-018 [defer] Verificar: Classes devem ser pequenas, coesas e com uma única responsabilidade.
- [ ] JCR-019 [defer] Verificar: Não crie helpers pequenos/triviais sem reutilização real.
- [ ] JCR-020 [defer] Verificar: Evite classes grandes, múltiplas responsabilidades e métodos longos.
- [ ] JCR-021 [defer] Verificar: Código não deve depender de detalhes internos de outra camada ou módulo.
### Sufixos e Prefixos

- [ ] JCR-022 [conditional] Verificar: `Config`: configuração.
- [ ] JCR-023 [conditional] Verificar: `Definitions`: constantes de definições globais.
- [ ] JCR-024 [conditional] Verificar: `Enum`: enumeração em classe própria.
- [ ] JCR-025 [conditional] Verificar: `DTO`: objeto mutável de transporte.
- [ ] JCR-026 [conditional] Verificar: `QueryDTO`: parâmetros de consulta, pesquisa, relatório, lazy load ou query avançada.
- [ ] JCR-027 [conditional] Verificar: `VO`: valor imutável, preferencialmente `record`.
- [ ] JCR-028 [conditional] Verificar: `Entity`: modelo persistido.
- [ ] JCR-029 [conditional] Verificar: `Repository`: acesso a dados.
- [ ] JCR-030 [conditional] Verificar: `Service`: regra de negócio atômica.
- [ ] JCR-031 [conditional] Verificar: `Facade`: contrato público de operação completa.
- [ ] JCR-032 [conditional] Verificar: `FacadeImpl`: implementação de facade.
- [ ] JCR-033 [conditional] Verificar: `View`: rota ou tela.
- [ ] JCR-034 [conditional] Verificar: `Component`: componente visual reutilizável.
- [ ] JCR-035 [conditional] Verificar: `Interface`: uso restrito para interfaces que não representem API exposta.
- [ ] JCR-036 [conditional] Verificar: `Util`: prefixo para utility class estática.
### Javadoc e Comentários

- [ ] JCR-037 [direct] Verificar: Preserve Javadocs existentes, `@author`, `@since` e comentários úteis.
- [ ] JCR-038 [direct] Verificar: Não remova Javadoc de método.
- [ ] JCR-039 [direct] Verificar: Javadoc de classe deve declarar objetivo, escopo e responsabilidade.
- [ ] JCR-040 [direct] Verificar: Se `@author` estiver ausente, use o autor definido nas instruções aplicáveis do usuário ou do projeto.
- [ ] JCR-041 [direct] Verificar: Se nenhum autor estiver definido, não invente um valor, questione e solicite que o usuário defina no aquivo de AGENTS.md pessoal.
- [ ] JCR-042 [direct] Verificar: Se `@since` estiver ausente, inclua `@since YYYY-MM-DD`.
- [ ] JCR-043 [direct] Verificar: Todo tipo público deve possuir Javadoc: classe, interface, enum, record ou annotation.
- [ ] JCR-044 [direct] Verificar: Todo método não `private` deve possuir Javadoc completo.
- [ ] JCR-045 [direct] Verificar: Todo método com mais de 5 linhas deve possuir Javadoc completo.
- [ ] JCR-046 [direct] Verificar: Métodos, atributos e classes com regra, limitação, contrato ou comportamento específico devem possuir Javadoc.
- [ ] JCR-047 [direct] Verificar: Javadoc deve informar finalidade, argumentos obrigatórios ou nullable, retorno, possíveis retornos `null` e exceções lançadas.
- [ ] JCR-048 [direct] Verificar: Use `@see` quando houver documentação externa relevante.
- [ ] JCR-049 [direct] Verificar: Use `{@link}` para referenciar tipos, métodos ou campos dentro do Javadoc.
- [ ] JCR-050 [direct] Verificar: Não use Javadoc para histórico de alteração.
- [ ] JCR-051 [direct] Verificar: Comentários devem explicar o porquê, não o quê.
- [ ] JCR-052 [direct] Verificar: Não escreva comentários óbvios.
- [ ] JCR-053 [direct] Verificar: Comentários TODO devem usar o formato `// TODO`.
- [ ] JCR-054 [direct] Verificar: Não transforme Javadoc em tutorial.
### Enums

- [ ] JCR-055 [defer] Verificar: Toda enum em classe própria deve usar sufixo `Enum`.
- [ ] JCR-056 [defer] Verificar: Enum interna só é permitida para uso estritamente local da classe/container.
- [ ] JCR-057 [defer] Verificar: Enum compartilhada entre camadas, persistência, i18n, serialização, integração ou contrato público deve ser classe própria.
- [ ] JCR-058 [defer] Verificar: Enums expostas devem ter chave i18n no padrão `enum.<SimpleName>.<VALUE>`.
### DTO, VO e Entity

- [ ] JCR-059 [defer] Verificar: `DTO` é mutável, transporta dados e não contém regra de negócio.
- [ ] JCR-060 [defer] Verificar: `VO` é imutável, definido preferencialmente como `record` e sem setters.
- [ ] JCR-061 [defer] Verificar: `Entity` representa persistência e não contém regra de apresentação ou contrato externo.
- [ ] JCR-062 [defer] Verificar: Não coloque acesso a `Service` ou `Repository` em `DTO`, `VO` ou `Entity`.
- [ ] JCR-063 [defer] Verificar: Não referencie atributos de `DTO` ou `VO` por string literal quando houver metaobject disponível.
### Utility Classes

- [ ] JCR-064 [defer] Verificar: Utility class deve ser `final`.
- [ ] JCR-065 [defer] Verificar: Utility class deve ter construtor privado.
- [ ] JCR-066 [defer] Verificar: Utility class não deve manter estado.
- [ ] JCR-067 [defer] Verificar: Utility class deve ter testes unitários com 100% de cobertura quando testes forem solicitados.
### Testes Java

- [ ] JCR-068 [conditional] Verificar: Não crie testes sem solicitação explícita.
- [ ] JCR-069 [conditional] Verificar: Testes devem ficar no mesmo package da classe testada; a pasta física segue o padrão do projeto.
- [ ] JCR-070 [conditional] Verificar: Classe de teste unitário: `<ClasseTestada>Test`.
- [ ] JCR-071 [conditional] Verificar: Classe de teste de integração: `<ClasseTestada>IT`.
- [ ] JCR-072 [conditional] Verificar: Não use prefixos ou sufixos alternativos.
- [ ] JCR-073 [conditional] Verificar: Classe de teste deve ser package-private.
- [ ] JCR-074 [conditional] Verificar: Use `@Nested` para agrupar cenários quando fizer sentido.
- [ ] JCR-075 [conditional] Verificar: Use `@DisplayName` para legibilidade.
- [ ] JCR-076 [conditional] Verificar: Método de teste: `<methodName>_should<ExpectedBehavior>_when<Condition>`.
- [ ] JCR-077 [conditional] Verificar: Use `camelCase` nas partes textuais do nome do teste.
- [ ] JCR-078 [conditional] Verificar: Um método de teste deve validar um comportamento.
- [ ] JCR-079 [conditional] Verificar: Estruture testes em blocos `arrange`, `act`, `assert`.
- [ ] JCR-080 [direct] Verificar: Não use `System.out.println`.
- [ ] JCR-081 [direct] Verificar: Não use `try/catch` para validar exceções; use `assertThrows`.
- [ ] JCR-082 [conditional] Verificar: Teste contratos e comportamento observável, não detalhes internos triviais.
- [ ] JCR-083 [conditional] Verificar: Testes devem ser pequenos, determinísticos e independentes.

## Regras dinamicas

Depois de aplicar JCR-001 a JCR-083, comparar a fonte vigente, as instruções do usuário e os `AGENTS.md` aplicáveis com esta baseline.

- Registrar regras adicionais ou alteradas como `JCR-DYN-001`, `JCR-DYN-002` e assim por diante.
- Registrar a fonte, precedência, texto e evidência de cada regra dinâmica no relatório.
- Marcar uma regra estática removida ou substituída como `not-applicable` e explicar o drift.
- Resolver conflitos pela precedência das instruções vigente; nunca combinar regras incompatíveis silenciosamente.
