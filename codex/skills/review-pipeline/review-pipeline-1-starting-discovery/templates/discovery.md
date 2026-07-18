---
review_id: "{{REVIEW_ID}}"
review_branch: "review-{{REVIEW_ID}}"
status: "active"
pipeline_schema_version: 1
pipeline_version: "{{PIPELINE_VERSION}}"
current_stage: "review-pipeline-1-starting-discovery"
stage_status: "completed"
started_at: "{{STARTED_AT}}"
updated_at: "{{UPDATED_AT}}"
repository_name: "{{REPOSITORY_NAME}}"
remote_name: "origin"
baseline_branch: "main"
baseline_commit: "{{BASELINE_COMMIT}}"
selection_mode: "{{SELECTION_MODE}}"
selection_owner: "{{SELECTION_OWNER}}"
selection_score: {{SELECTION_SCORE}}
scope_key: "{{SCOPE_KEY}}"
scope_name: "{{SCOPE_NAME}}"
scope_roots: {{SCOPE_ROOTS_JSON}}
included_paths: {{INCLUDED_PATHS_JSON}}
excluded_paths: {{EXCLUDED_PATHS_JSON}}
scope_budget_exception: {{SCOPE_BUDGET_EXCEPTION}}
---

# Review Discovery: {{REVIEW_ID}}

> [!IMPORTANT]
> Esta revisao esta ancorada no commit `{{BASELINE_COMMIT}}` de `main`. Baseline e escopo permanecem imutaveis durante o ciclo.

## 1. Contexto do Repositorio

**Proposito**: {{REPOSITORY_PURPOSE}}

**Stack e estrutura**: {{STACK_AND_STRUCTURE}}

**Regras aplicaveis**:

- {{APPLICABLE_RULE}}

**Build e testes detectados**:

- {{VALIDATION_COMMAND}}

## 2. Historico de Revisoes

**Revisoes concluidas consultadas**: {{COMPLETED_REVIEW_COUNT}}

**Ultima revisao relacionada**: {{LAST_RELATED_REVIEW}}

**Lacuna de cobertura identificada**: {{COVERAGE_GAP}}

## 3. Selecao e Justificativa do Escopo

**Origem da escolha**: {{SELECTION_ORIGIN_DESCRIPTION}}

**Funcionalidade escolhida**: {{SCOPE_NAME}}

**Responsabilidade**: {{SCOPE_RESPONSIBILITY}}

| Criterio | Pontos | Evidencia |
|---|---:|---|
| Cobertura | {{COVERAGE_SCORE}}/40 | {{COVERAGE_EVIDENCE}} |
| Atividade recente | {{ACTIVITY_SCORE}}/20 | {{ACTIVITY_EVIDENCE}} |
| Criticidade | {{CRITICALITY_SCORE}}/15 | {{CRITICALITY_EVIDENCE}} |
| Complexidade | {{COMPLEXITY_SCORE}}/15 | {{COMPLEXITY_EVIDENCE}} |
| Lacuna de testes | {{TEST_GAP_SCORE}}/10 | {{TEST_GAP_EVIDENCE}} |
| **Total** | **{{SELECTION_SCORE}}/100** | {{SELECTION_RATIONALE}} |

## 4. Arquivos e Limites da Revisao

| Arquivo | Tipo | Papel no escopo |
|---|---|---|
| `{{FILE_PATH}}` | {{FILE_TYPE}} | {{FILE_ROLE}} |

**Entrypoints**:

- `{{ENTRYPOINT_PATH}}`

**Dependencias relevantes**:

- {{DEPENDENCY}}

**Fora do escopo**:

- {{EXCLUSION}}

## 5. Baseline, Metricas e Dependencias

| Item | Valor |
|---|---|
| Branch base | `main` |
| Commit base | `{{BASELINE_COMMIT}}` |
| Branch da revisao | `review-{{REVIEW_ID}}` |
| Arquivos no escopo | {{INCLUDED_FILE_COUNT}} |
| Janela de atividade Git | 90 dias |

## 6. Riscos e Limitacoes

- {{RISK_OR_LIMITATION}}

## 7. Gate de Saida

- [x] `main` e `origin/main` estavam sincronizados no inicio.
- [x] Nenhuma outra revisao estava pendente.
- [x] O trabalho foi movido para `review-{{REVIEW_ID}}` antes da primeira escrita.
- [x] O baseline existe e esta registrado por SHA completo.
- [x] O escopo representa uma funcionalidade coesa.
- [x] Todos os arquivos incluidos existem no baseline.
- [x] O limite de 10 a 30 arquivos foi respeitado ou a excecao foi justificada.
- [x] Nenhuma correcao de codigo foi aplicada nesta etapa.
