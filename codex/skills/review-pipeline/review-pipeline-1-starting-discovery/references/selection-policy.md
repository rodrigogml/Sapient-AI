# Politica de Selecao do Escopo

## Sumario

1. Formacao de candidatos
2. Exclusoes
3. Pontuacao
4. Desempate
5. Modos de escolha
6. Evidencias no discovery

## Formacao de candidatos

Formar candidatos por responsabilidade funcional, nao apenas por proximidade fisica. Usar documentacao, modulos, pacotes, entrypoints, testes, contratos e dependencias para agrupar arquivos que implementem um fluxo reconhecivel de ponta a ponta.

Cada candidato deve ter:

- nome legivel e `scope_key` estavel em kebab-case;
- objetivo ou responsabilidade unica;
- raizes predominantes;
- lista exata de arquivos no commit de baseline;
- testes e contratos diretamente relacionados;
- fronteiras explicitas do que fica fora.

Mirar 10 a 30 arquivos. Se o candidato exceder 30, procurar uma subfuncionalidade independente. Se o repositorio ou funcionalidade tiver menos de 10, permitir o escopo menor com justificativa.

## Exclusoes

Excluir por padrao:

- codigo gerado;
- dependencias vendorizadas;
- binarios e arquivos minificados;
- caches e saidas de build;
- submodulos e repositorios aninhados;
- arquivos sem relacao funcional usados apenas para atingir o tamanho alvo.

## Pontuacao

Pontuar cada candidato de 0 a 100.

| Criterio | Peso | Orientacao |
|---|---:|---|
| Cobertura | 40 | Priorizar arquivos nunca revisados ou ha mais tempo sem revisao concluida. Recuperar gradualmente a prioridade ao longo de 365 dias. |
| Atividade recente | 20 | Comparar commits e churn dos ultimos 90 dias entre os candidatos. |
| Criticidade | 15 | Considerar APIs publicas, seguranca, persistencia, concorrencia, integracoes e impacto operacional. |
| Complexidade | 15 | Considerar tamanho, ramificacoes, acoplamento, dependencias e quantidade de camadas. |
| Lacuna de testes | 10 | Pontuar mais quando faltarem testes proporcionais ao risco ou houver fluxos relevantes sem cobertura. |

Calcular cobertura por arquivo. Arquivo nunca presente em uma revisao concluida recebe 100% da parcela. Arquivo revisado hoje recebe 0% e recupera linearmente ate 100% em 365 dias. Usar a media dos arquivos do candidato para obter os 40 pontos.

Para atividade, ordenar os candidatos por commits e linhas adicionadas/removidas nos ultimos 90 dias e converter a posicao relativa em 0 a 20. Para os criterios qualitativos, atribuir nota de 0 a 5 com evidencia concreta e multiplicar pelo peso proporcional.

Nao inventar precisao quando dados estiverem indisponiveis. Registrar a limitacao e usar zero no criterio sem evidencia comparavel.

## Desempate

Resolver empates nesta ordem:

1. maior pontuacao de cobertura;
2. revisao mais antiga ou nunca realizada;
3. maior atividade recente;
4. `scope_key` em ordem lexical.

Nao usar aleatoriedade.

## Modos de escolha

### Automatic

Escolher o maior resultado. Registrar somente o vencedor, seus fatores e a justificativa.

### Consultative

Mostrar ao usuario os tres melhores candidatos com nome, quantidade de arquivos, pontuacao e justificativa curta. Nao criar branch nem documento antes da escolha. Registrar `selection_owner: "user"`.

### User-specified

Validar coesao, existencia dos arquivos e tamanho do escopo indicado. Registrar que a escolha veio do usuario. Nao substituir silenciosamente o escopo por outro.

## Evidencias no discovery

Registrar para o candidato escolhido:

- pontuacao total e por criterio;
- data da ultima revisao relacionada, se houver;
- sinais de mudanca, risco, complexidade e testes;
- motivo pelo qual o bloco forma uma funcionalidade coesa;
- excecoes de tamanho ou exclusoes relevantes.

Nao registrar a lista completa dos candidatos descartados no modo automatico.
