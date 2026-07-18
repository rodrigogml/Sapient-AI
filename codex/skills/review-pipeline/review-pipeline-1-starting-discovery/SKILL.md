---
name: review-pipeline-1-starting-discovery
description: Initialize a new repository code-review cycle from an updated main branch by checking Git safety gates, blocking concurrent review branches, studying the repository and prior reviews, selecting a cohesive scope, creating reviews/YYYYMMDD_XXX/discovery.md, and publishing review-YYYYMMDD_XXX. Use when the user asks to start, initialize, discover, or choose the scope of a new progressive code review. Skip when continuing an existing review or reviewing a pull request directly.
---

# Review Pipeline - 1. Starting Discovery

## Objetivo

Iniciar um unico ciclo progressivo de revisao a partir do `HEAD` sincronizado de `main`, escolher um escopo coeso e publicar um branch exclusivo com um discovery rastreavel.

Esta etapa cria o contrato imutavel de baseline e escopo consumido pelas skills posteriores. Nao revisar nem corrigir codigo nesta etapa.

## Contrato de saida

Criar e publicar:

```text
branch: review-YYYYMMDD_XXX
arquivo: reviews/YYYYMMDD_XXX/discovery.md
commit: Initialize review YYYYMMDD_XXX
```

Usar a data local no inicio do ciclo. Reiniciar `XXX` em `000` a cada dia e calcular o proximo valor pelo maior ID encontrado em `main`, branches locais e branches remotos. Nunca reutilizar lacunas.

## Recursos obrigatorios

- Definir `<skill-dir>` como o diretorio que contem este `SKILL.md` e `<pipeline-dir>` como seu diretorio pai; os scripts nao ficam no repositorio revisado.
- Validar `<pipeline-dir>/shared/pipeline.json` com `shared/scripts/review_pipeline.py validate` e obter esta etapa com o comando `stage` antes do preflight.
- Ler `references/selection-policy.md` antes de formar candidatos ou escolher o escopo.
- Usar `templates/discovery.md` como contrato do documento.
- Usar `scripts/review_cycle.py` para calcular o ID, detectar ciclos pendentes e validar o documento.

## Fluxo

### 1. Executar o preflight Git

1. Localizar a raiz com `git rev-parse --show-toplevel`.
2. Ler `AGENTS.md` e as instrucoes especializadas aplicaveis antes de agir.
3. Exigir que `git status --porcelain` esteja vazio, incluindo arquivos nao rastreados. Se houver qualquer pendencia, bloquear sem fazer checkout, stash, commit ou descarte.
4. Exigir o remoto `origin` e a referencia `origin/main`.
5. Executar `git fetch --prune origin`.
6. Executar `python <skill-dir>/scripts/review_cycle.py pending --repo <raiz>`.
7. Se houver review pendente local ou remoto, bloquear a criacao de outro ciclo e informar ID, branch e origem.
8. Executar `git switch main` e `git pull --ff-only origin main`.
9. Exigir que `main` e `origin/main` apontem para o mesmo commit. Se `main` estiver a frente ou divergente, bloquear.
10. Confirmar novamente que o worktree esta limpo.

Considerar encerrado um branch quando seu discovery ja existir em `origin/main` e, adicionalmente, seu tip for ancestral de `origin/main` ou o documento incorporado tiver `status: "completed"`. Essa combinacao cobre merge normal, squash e rebase sem liberar branches vazios criados por uma inicializacao interrompida. Considerar branches sem discovery valido em `origin/main` como pendentes.

Se o branch atual for um `review-*` pendente com inicializacao incompleta, nao criar outro ciclo. Informar que o ciclo deve ser retomado ou abandonado explicitamente.

### 2. Estudar o snapshot de main

Analisar somente o commit de `main`; nao usar conteudo de outro branch ou alteracoes locais. Ler, quando existirem:

- `README.md`, `AGENTS.md` e instrucoes especializadas roteadas;
- documentacao de arquitetura, specs, planos, tarefas e decisoes;
- manifests, modulos, pacotes, entrypoints, configuracoes e integracoes;
- fontes, testes e comandos de build/validacao;
- historico Git dos ultimos 90 dias;
- todos os `reviews/*/discovery.md` incorporados em `main`.

Ignorar artefatos gerados, binarios, dependencias vendorizadas, saidas de build e submodulos, salvo pedido explicito.

### 3. Escolher o escopo

Aplicar a politica de `references/selection-policy.md`.

- No modo padrao `automatic`, selecionar o candidato de maior pontuacao e registrar somente sua justificativa.
- No modo `consultative`, quando o usuario pedir sugestoes ou aprovacao, apresentar tres candidatos e aguardar. Repetir todo o preflight depois da escolha.
- No modo `user-specified`, validar o escopo fornecido e registrar que a decisao foi do usuario.

Representar o bloco como uma funcionalidade coesa, com `scope_key`, raizes e lista exata de arquivos. Mirar 10 a 30 arquivos, incluindo testes e contratos diretamente relevantes. Dividir escopos maiores quando houver fronteira funcional segura; justificar qualquer excecao.

### 4. Criar o ciclo no branch proprio

1. Calcular o ID com `python <skill-dir>/scripts/review_cycle.py next-id --repo <raiz>`.
2. Criar `review-<ID>` a partir de `main` com `git switch -c review-<ID> main`.
3. Confirmar que o branch atual e exatamente `review-<ID>` e nunca `main`.
4. Criar `reviews/<ID>/discovery.md` a partir do template e preencher todos os campos.
5. Fixar no discovery `pipeline_schema_version` e `pipeline_version` obtidos do registro validado.
6. Validar com `python <skill-dir>/scripts/review_cycle.py validate --repo <raiz> --document reviews/<ID>/discovery.md --registry <pipeline-dir>/shared/pipeline.json`.
7. Corrigir qualquer falha; nao usar flags para ignorar validacao.
8. Adicionar somente o discovery, criar o commit `Initialize review <ID>` e publicar com `git push -u origin review-<ID>`.
9. Confirmar que o branch local rastreia o remoto e que o worktree voltou a ficar limpo.

O commit e o push iniciais fazem parte desta skill e reservam o ciclo globalmente. Nao criar pull request nesta etapa.

Se o push for rejeitado porque outro processo reservou o mesmo nome, executar novo fetch, recalcular o ID, renomear o branch e a pasta, atualizar o discovery e emendar somente o commit inicial ainda nao publicado. Nunca usar force push. Limitar a tres tentativas; depois disso, bloquear e reportar a concorrencia.

Se o push falhar por autenticacao ou rede, preservar o branch e o commit locais. Considerar o ciclo pendente e orientar sua retomada; nao iniciar outro.

## Travas

- Nunca escrever em `main`.
- Nunca iniciar com worktree sujo.
- Nunca iniciar sem `origin/main` sincronizado com `main`.
- Nunca iniciar enquanto existir outro `review-*` pendente local ou remoto.
- Nunca alterar baseline, `scope_key`, raizes ou arquivos depois da publicacao. Mudanca de escopo exige abandonar o ciclo e iniciar outro.
- Nunca misturar correcoes de codigo no commit de inicializacao.
- Nunca integrar em `main` sem pull request e autorizacao do usuario.

## Entrega

Reportar ID, branch publicado, baseline, versao do pipeline, funcionalidade escolhida, quantidade de arquivos, justificativa resumida e caminho do discovery. Consultar `review_pipeline.py next` para indicar a proxima etapa implementada; nao codificar o nome da sucessora na skill.
