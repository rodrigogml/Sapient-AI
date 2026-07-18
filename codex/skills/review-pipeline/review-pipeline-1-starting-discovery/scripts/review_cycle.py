#!/usr/bin/env python3
"""Calculate and validate review-pipeline cycle metadata."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


REVIEW_ID_RE = re.compile(r"^(?P<date>\d{8})_(?P<number>\d{3})$")
BRANCH_RE = re.compile(r"^(?:origin/)?review-(?P<id>\d{8}_\d{3})$")
REQUIRED_FIELDS = {
    "review_id",
    "review_branch",
    "status",
    "pipeline_schema_version",
    "pipeline_version",
    "current_stage",
    "stage_status",
    "started_at",
    "updated_at",
    "repository_name",
    "remote_name",
    "baseline_branch",
    "baseline_commit",
    "selection_mode",
    "selection_owner",
    "selection_score",
    "scope_key",
    "scope_name",
    "scope_roots",
    "included_paths",
    "excluded_paths",
    "scope_budget_exception",
}


class ReviewCycleError(RuntimeError):
    """Report a review-cycle contract violation."""


def run_git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )
    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ReviewCycleError(f"git {' '.join(args)} falhou: {detail}")
    return result


def repository_root(repo: Path) -> Path:
    root = run_git(repo, "rev-parse", "--show-toplevel").stdout.strip()
    return Path(root).resolve()


def ref_names(repo: Path) -> list[str]:
    output = run_git(
        repo,
        "for-each-ref",
        "--format=%(refname:short)",
        "refs/heads",
        "refs/remotes/origin",
    ).stdout
    return [line.strip() for line in output.splitlines() if line.strip()]


def review_ids(repo: Path) -> set[str]:
    ids: set[str] = set()
    tree = run_git(repo, "ls-tree", "-d", "--name-only", "main:reviews", check=False)
    if tree.returncode == 0:
        ids.update(name for name in tree.stdout.splitlines() if REVIEW_ID_RE.fullmatch(name.strip()))
    for name in ref_names(repo):
        match = BRANCH_RE.fullmatch(name)
        if match:
            ids.add(match.group("id"))
    return ids


def next_review_id(repo: Path, date_value: str | None = None) -> str:
    date_key = date_value or dt.datetime.now().strftime("%Y%m%d")
    if not re.fullmatch(r"\d{8}", date_key):
        raise ReviewCycleError("A data deve usar o formato YYYYMMDD.")
    numbers = [
        int(match.group("number"))
        for value in review_ids(repo)
        if (match := REVIEW_ID_RE.fullmatch(value)) and match.group("date") == date_key
    ]
    number = max(numbers, default=-1) + 1
    if number > 999:
        raise ReviewCycleError(f"O limite diario de reviews foi atingido para {date_key}.")
    return f"{date_key}_{number:03d}"


def parse_value(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.strip().strip('"').strip("'")


def parse_frontmatter(content: str) -> dict[str, Any]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ReviewCycleError("O discovery deve iniciar com frontmatter YAML.")
    try:
        end = next(index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---")
    except StopIteration as exc:
        raise ReviewCycleError("O frontmatter YAML nao foi encerrado.") from exc
    data: dict[str, Any] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ReviewCycleError(f"Linha invalida no frontmatter: {line}")
        key, raw = line.split(":", 1)
        key = key.strip()
        if key in data:
            raise ReviewCycleError(f"Campo duplicado no frontmatter: {key}")
        data[key] = parse_value(raw.strip())
    return data


def show_file(repo: Path, ref: str, path: str) -> str | None:
    result = run_git(repo, "show", f"{ref}:{path}", check=False)
    return result.stdout if result.returncode == 0 else None


def is_ancestor(repo: Path, ancestor: str, descendant: str) -> bool:
    return run_git(repo, "merge-base", "--is-ancestor", ancestor, descendant, check=False).returncode == 0


def pending_reviews(repo: Path) -> list[dict[str, str]]:
    pending: dict[str, dict[str, str]] = {}
    run_git(repo, "rev-parse", "--verify", "origin/main")
    for name in ref_names(repo):
        match = BRANCH_RE.fullmatch(name)
        if not match:
            continue
        review_id = match.group("id")
        main_document = show_file(repo, "origin/main", f"reviews/{review_id}/discovery.md")
        if main_document is not None:
            try:
                status = parse_frontmatter(main_document).get("status")
                if status == "completed" or is_ancestor(repo, name, "origin/main"):
                    continue
            except ReviewCycleError:
                pass
        origin = "remote" if name.startswith("origin/") else "local"
        current = pending.get(review_id)
        if current is None or current["origin"] == "local":
            pending[review_id] = {"review_id": review_id, "branch": name, "origin": origin}
    return sorted(pending.values(), key=lambda item: item["review_id"])


def ensure_string(data: dict[str, Any], field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ReviewCycleError(f"O campo {field} deve ser uma string nao vazia.")
    return value


def validate_discovery(repo: Path, document: Path, registry: Path | None = None) -> None:
    root = repository_root(repo)
    path = document if document.is_absolute() else root / document
    path = path.resolve()
    try:
        relative = path.relative_to(root).as_posix()
    except ValueError as exc:
        raise ReviewCycleError("O discovery deve estar dentro do repositorio.") from exc
    if not path.is_file():
        raise ReviewCycleError(f"Discovery nao encontrado: {path}")
    data = parse_frontmatter(path.read_text(encoding="utf-8"))
    missing = sorted(REQUIRED_FIELDS - data.keys())
    if missing:
        raise ReviewCycleError(f"Campos obrigatorios ausentes: {', '.join(missing)}")

    review_id = ensure_string(data, "review_id")
    if not REVIEW_ID_RE.fullmatch(review_id):
        raise ReviewCycleError("review_id deve usar YYYYMMDD_XXX.")
    expected_document = f"reviews/{review_id}/discovery.md"
    if relative != expected_document:
        raise ReviewCycleError(f"O discovery deve estar em {expected_document}.")
    expected_branch = f"review-{review_id}"
    if data["review_branch"] != expected_branch:
        raise ReviewCycleError(f"review_branch deve ser {expected_branch}.")
    current_branch = run_git(root, "branch", "--show-current").stdout.strip()
    if current_branch != expected_branch or current_branch == "main":
        raise ReviewCycleError(f"O branch atual deve ser {expected_branch}.")
    if data["remote_name"] != "origin" or data["baseline_branch"] != "main":
        raise ReviewCycleError("remote_name e baseline_branch devem ser origin e main.")
    if data["status"] != "active" or data["stage_status"] != "completed":
        raise ReviewCycleError("A inicializacao validada deve estar active/completed.")
    if data["pipeline_schema_version"] != 1 or not re.fullmatch(r"[1-9][0-9]*\.[0-9]+\.[0-9]+", str(data["pipeline_version"])):
        raise ReviewCycleError("pipeline_schema_version/pipeline_version invalidos.")
    if registry is not None:
        try:
            registry_data = json.loads(registry.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ReviewCycleError("O registro do pipeline nao contem JSON valido.") from exc
        if data["pipeline_schema_version"] != registry_data.get("schema_version") or data["pipeline_version"] != registry_data.get("pipeline_version"):
            raise ReviewCycleError("A versao do pipeline no discovery diverge do registro atual.")
    if data["current_stage"] != "review-pipeline-1-starting-discovery":
        raise ReviewCycleError("current_stage nao corresponde a esta skill.")
    if data["selection_mode"] not in {"automatic", "consultative", "user-specified"}:
        raise ReviewCycleError("selection_mode invalido.")
    if data["selection_owner"] not in {"agent", "user"}:
        raise ReviewCycleError("selection_owner invalido.")
    expected_owner = "agent" if data["selection_mode"] == "automatic" else "user"
    if data["selection_owner"] != expected_owner:
        raise ReviewCycleError(f"selection_owner deve ser {expected_owner} para esse modo.")
    score = data["selection_score"]
    if not isinstance(score, (int, float)) or isinstance(score, bool) or not 0 <= score <= 100:
        raise ReviewCycleError("selection_score deve estar entre 0 e 100.")
    scope_key = ensure_string(data, "scope_key")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", scope_key):
        raise ReviewCycleError("scope_key deve usar kebab-case minusculo.")
    ensure_string(data, "scope_name")

    baseline = ensure_string(data, "baseline_commit")
    run_git(root, "cat-file", "-e", f"{baseline}^{{commit}}")
    main_commit = run_git(root, "rev-parse", "main^{commit}").stdout.strip()
    if baseline != main_commit:
        raise ReviewCycleError("baseline_commit deve ser o HEAD atual de main.")

    included = data["included_paths"]
    roots = data["scope_roots"]
    excluded = data["excluded_paths"]
    if not isinstance(included, list) or not included or not all(isinstance(item, str) for item in included):
        raise ReviewCycleError("included_paths deve ser uma lista nao vazia de arquivos.")
    if len(set(included)) != len(included):
        raise ReviewCycleError("included_paths nao pode conter duplicatas.")
    if not isinstance(roots, list) or not roots or not all(isinstance(item, str) for item in roots):
        raise ReviewCycleError("scope_roots deve ser uma lista nao vazia.")
    if not isinstance(excluded, list) or not all(isinstance(item, str) for item in excluded):
        raise ReviewCycleError("excluded_paths deve ser uma lista.")
    for scoped_path in [*roots, *included, *excluded]:
        if Path(scoped_path).is_absolute() or ".." in Path(scoped_path).parts:
            raise ReviewCycleError(f"Caminho inseguro no escopo: {scoped_path}")
    for root_path in roots:
        run_git(root, "cat-file", "-e", f"{baseline}:{root_path}")
    for included_path in included:
        object_type = run_git(root, "cat-file", "-t", f"{baseline}:{included_path}").stdout.strip()
        if object_type != "blob":
            raise ReviewCycleError(f"included_paths deve conter arquivos: {included_path}")
    exception = data["scope_budget_exception"]
    if not isinstance(exception, bool):
        raise ReviewCycleError("scope_budget_exception deve ser booleano.")
    if not 10 <= len(included) <= 30 and not exception:
        raise ReviewCycleError("Escopos fora de 10 a 30 arquivos exigem scope_budget_exception: true.")

    changes = run_git(root, "status", "--porcelain", "--untracked-files=all").stdout.splitlines()
    changed_paths = {line[3:].replace("\\", "/") for line in changes if len(line) > 3}
    if changed_paths - {relative}:
        extras = ", ".join(sorted(changed_paths - {relative}))
        raise ReviewCycleError(f"A inicializacao contem alteracoes fora do discovery: {extras}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    next_id_parser = subparsers.add_parser("next-id", help="Calculate the next daily review ID")
    next_id_parser.add_argument("--repo", type=Path, default=Path.cwd())
    next_id_parser.add_argument("--date", dest="date_value")
    pending_parser = subparsers.add_parser("pending", help="List pending local and remote review branches")
    pending_parser.add_argument("--repo", type=Path, default=Path.cwd())
    validate_parser = subparsers.add_parser("validate", help="Validate a discovery document")
    validate_parser.add_argument("--repo", type=Path, default=Path.cwd())
    validate_parser.add_argument("--document", type=Path, required=True)
    validate_parser.add_argument("--registry", type=Path, required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        repo = repository_root(args.repo)
        if args.command == "next-id":
            print(next_review_id(repo, args.date_value))
        elif args.command == "pending":
            pending = pending_reviews(repo)
            print(json.dumps(pending, ensure_ascii=False, indent=2))
            if pending:
                return 2
        elif args.command == "validate":
            validate_discovery(repo, args.document, args.registry)
            print("Discovery valido.")
        return 0
    except ReviewCycleError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
