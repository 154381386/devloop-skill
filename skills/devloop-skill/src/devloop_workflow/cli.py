from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Sequence

from .config import ConfigError, load_config
from .issue_flow import create_issue_from_body, render_issue_draft, search_duplicate_issues, write_issue_draft
from .models import dataclass_to_jsonable
from .scm import build_provider


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "handler"):
        parser.print_help()
        return 0
    try:
        return args.handler(args)
    except ConfigError as exc:
        print(f"配置错误: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"执行失败: {exc}", file=sys.stderr)
        return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="devloop-skill")
    sub = parser.add_subparsers(dest="command")

    scm = sub.add_parser("scm-query", help="read-only GitHub/GitLab query")
    _add_config(scm)
    scm.add_argument("--json", action="store_true", help="print machine-readable JSON")
    scm_sub = scm.add_subparsers(dest="scm_command", required=True)

    today = scm_sub.add_parser("today", help="list my assigned issues and PRs/MRs")
    _add_config(today)
    today.add_argument("--json", action="store_true", help="print machine-readable JSON")
    today.set_defaults(handler=_handle_scm)

    issue = scm_sub.add_parser("issue", help="view issue")
    issue.add_argument("number")
    issue.add_argument("--repo", default="")
    _add_config(issue)
    issue.add_argument("--json", action="store_true", help="print machine-readable JSON")
    issue.set_defaults(handler=_handle_scm)

    change = scm_sub.add_parser("change", aliases=["pr", "mr"], help="view PR/MR")
    change.add_argument("number")
    change.add_argument("--repo", default="")
    _add_config(change)
    change.add_argument("--json", action="store_true", help="print machine-readable JSON")
    change.set_defaults(handler=_handle_scm)

    issue_flow = sub.add_parser("issue-flow", help="draft, search, and create SCM issues")
    _add_config(issue_flow)
    issue_flow.add_argument("--json", action="store_true", help="print machine-readable JSON")
    issue_sub = issue_flow.add_subparsers(dest="issue_command", required=True)

    draft = issue_sub.add_parser("draft", help="render a structured issue draft")
    draft.add_argument("--json", action="store_true", help="print machine-readable JSON")
    draft.add_argument("--title", required=True)
    draft.add_argument("--background", default="")
    draft.add_argument("--problem", default="")
    draft.add_argument("--target", default="")
    draft.add_argument("--non-goal", default="")
    draft.add_argument("--compatibility", default="")
    draft.add_argument("--acceptance", default="")
    draft.add_argument("--scope", default="")
    draft.add_argument("--risk", default="")
    draft.add_argument("--reference", default="")
    draft.add_argument("--output", type=Path, required=True)
    draft.add_argument("--dry-run", action="store_true")
    draft.set_defaults(handler=_handle_issue_flow)

    search = issue_sub.add_parser("search", help="search possible duplicate issues")
    _add_config(search)
    search.add_argument("--json", action="store_true", help="print machine-readable JSON")
    search.add_argument("--query", required=True)
    search.add_argument("--repo", default="")
    search.add_argument("--state", default="open")
    search.add_argument("--limit", type=int, default=20)
    search.set_defaults(handler=_handle_issue_flow)

    create = issue_sub.add_parser("create", help="create an issue from a confirmed draft")
    _add_config(create)
    create.add_argument("--json", action="store_true", help="print machine-readable JSON")
    create.add_argument("--title", required=True)
    create.add_argument("--body-file", type=Path, required=True)
    create.add_argument("--repo", default="")
    create.add_argument("--label", action="append", default=[])
    create.add_argument("--assignee", action="append", default=[])
    create.add_argument("--dry-run", action="store_true")
    create.add_argument("--duplicate-search-done", action="store_true")
    create.add_argument("--yes", action="store_true", help="execute creation after explicit human confirmation")
    create.set_defaults(handler=_handle_issue_flow)

    return parser


def _add_config(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--config", default=None, help="config path, default ~/.devloop-skill/config.toml")


def _handle_scm(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    provider = build_provider(config)
    check = provider.auth_status()
    if not check.ok:
        payload = {"ok": False, "error": asdict(check)}
        return _print_payload(payload, args.json, f"[{check.status}] {check.name}: {check.detail}", code=1)
    if args.scm_command == "today":
        payload = {"issues": provider.list_my_issues(), "change_requests": provider.list_my_change_requests()}
    elif args.scm_command == "issue":
        payload = {"issue": provider.view_issue(args.repo or config.scm.default_repo, args.number)}
    else:
        payload = {"change_request": provider.view_change_request(args.repo or config.scm.default_repo, args.number)}
    return _print_payload(payload, args.json, _render_scm_payload(payload))


def _handle_issue_flow(args: argparse.Namespace) -> int:
    if args.issue_command == "draft":
        markdown = render_issue_draft(
            title=args.title,
            background=args.background,
            problem=args.problem,
            target=args.target,
            non_goal=args.non_goal,
            compatibility=args.compatibility,
            acceptance=args.acceptance,
            scope=args.scope,
            risk=args.risk,
            reference=args.reference,
        )
        result = write_issue_draft(args.output, markdown, dry_run=args.dry_run)
        return _print_payload({"result": result, "markdown": markdown}, args.json, f"Issue draft {result.detail}")

    config = load_config(args.config)
    if args.issue_command == "search":
        provider = build_provider(config)
        check = provider.auth_status()
        if not check.ok:
            return _print_payload({"ok": False, "error": check}, args.json, f"[{check.status}] {check.name}: {check.detail}", code=1)
        issues = search_duplicate_issues(config, args.query, args.repo, args.state, args.limit)
        return _print_payload({"issues": issues}, args.json, _render_scm_payload({"issues": issues}))

    body = args.body_file.read_text(encoding="utf-8")
    dry_run = args.dry_run or not args.yes
    if not dry_run:
        if not args.duplicate_search_done:
            return _print_payload(
                {"ok": False, "error": "Refusing to create issue before duplicate search confirmation."},
                args.json,
                "Refusing to create issue before duplicate search confirmation. Run search first, then pass --duplicate-search-done.",
                code=2,
            )
        missing = _missing_issue_label_groups(args.label)
        if missing:
            return _print_payload(
                {"ok": False, "error": f"Missing required label groups: {', '.join(missing)}"},
                args.json,
                f"Missing required label groups: {', '.join(missing)}. Need category, state, and priority labels.",
                code=2,
            )
        provider = build_provider(config)
        check = provider.auth_status()
        if not check.ok:
            return _print_payload({"ok": False, "error": check}, args.json, f"[{check.status}] {check.name}: {check.detail}", code=1)
    result = create_issue_from_body(
        config,
        title=args.title,
        body=body,
        repo=args.repo,
        labels=args.label,
        assignees=args.assignee,
        dry_run=dry_run,
    )
    if dry_run and not args.yes:
        result.detail = result.detail + "; pass --yes to create after human confirmation"
    return _print_payload({"result": result}, args.json, _render_mutation_result(result), code=0 if result.ok else 1)


def _print_payload(payload: dict, as_json: bool, text: str, code: int = 0) -> int:
    if as_json:
        print(json.dumps(dataclass_to_jsonable(payload), ensure_ascii=False, indent=2))
    else:
        print(text)
    return code


def _render_scm_payload(payload: dict) -> str:
    lines: list[str] = []
    for issue in payload.get("issues", []):
        lines.append(f"Issue #{issue.number} [{issue.state}] {issue.title}")
    for change in payload.get("change_requests", []):
        lines.append(f"PR/MR #{change.number} [{change.state}] {change.title}")
    if "issue" in payload:
        issue = payload["issue"]
        lines.append(f"Issue #{issue.number} [{issue.state}] {issue.title}\n{issue.url}")
    if "change_request" in payload:
        change = payload["change_request"]
        lines.append(f"PR/MR #{change.number} [{change.state}] {change.title}\n{change.url}")
    return "\n".join(lines) if lines else "No SCM items found."


def _render_mutation_result(result) -> str:
    status = "ok" if result.ok else "fail"
    dry_run = " dry-run" if result.dry_run else ""
    lines = [f"[{status}{dry_run}] {result.action}: {result.detail}"]
    if result.command:
        lines.append("command: " + " ".join(result.command))
    if result.url:
        lines.append("url: " + result.url)
    return "\n".join(lines)


def _missing_issue_label_groups(labels: list[str]) -> list[str]:
    normalized = {label.lower() for label in labels}
    groups = {
        "category": {"requirement", "problem", "bug"},
        "state": {"open", "doing", "blocked", "done"},
        "priority": {"p0", "p1", "p2", "p3"},
    }
    return [name for name, allowed in groups.items() if not normalized.intersection(allowed)]
