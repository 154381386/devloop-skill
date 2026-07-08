from __future__ import annotations

import tempfile
from datetime import datetime

from devloop_workflow.config import DevloopWorkflowConfig
from devloop_workflow.models import ChangeRequest, CheckResult, Issue, ScmMutationResult

from .base import ScmProvider, cli_exists, names_from_nodes, parse_datetime, run_command, run_json


ISSUE_FIELDS = "id,number,title,state,labels,assignees,author,url,updatedAt,body"
PR_FIELDS = "id,number,title,state,assignees,reviewers,author,url,updatedAt,headRefName,baseRefName,body"


class GitHubProvider(ScmProvider):
    def __init__(self, config: DevloopWorkflowConfig):
        self.config = config
        self.cli = config.scm.github_cli
        self.default_repo = config.scm.default_repo

    def auth_status(self) -> CheckResult:
        if not cli_exists(self.cli):
            return CheckResult("gh cli", "fail", f"`{self.cli}` not found in PATH")
        proc = run_command([self.cli, "auth", "status"], timeout=20)
        if proc.returncode == 0:
            return CheckResult("gh auth", "pass", "Authenticated")
        return CheckResult("gh auth", "fail", (proc.stderr or proc.stdout).strip())

    def list_my_issues(self, since: datetime | None = None) -> list[Issue]:
        args = [
            self.cli,
            "issue",
            "list",
            "--assignee",
            "@me",
            "--state",
            "all",
            "--json",
            ISSUE_FIELDS,
            "--limit",
            "100",
        ]
        if self.default_repo:
            args.extend(["--repo", self.default_repo])
        data = run_json(args)
        issues = [parse_github_issue(item, self.default_repo) for item in _as_list(data)]
        if since:
            issues = [issue for issue in issues if not issue.updated_at or issue.updated_at >= since]
        return issues

    def list_my_change_requests(self, since: datetime | None = None) -> list[ChangeRequest]:
        args = [
            self.cli,
            "pr",
            "list",
            "--state",
            "all",
            "--json",
            PR_FIELDS,
            "--limit",
            "100",
        ]
        if self.default_repo:
            args.extend(["--repo", self.default_repo])
        data = run_json(args)
        changes = [parse_github_pr(item, self.default_repo) for item in _as_list(data)]
        if since:
            changes = [change for change in changes if not change.updated_at or change.updated_at >= since]
        return changes

    def view_issue(self, repo: str, number: str) -> Issue:
        args = [self.cli, "issue", "view", number, "--json", ISSUE_FIELDS]
        if repo:
            args.extend(["--repo", repo])
        return parse_github_issue(run_json(args), repo or self.default_repo)

    def search_issues(self, repo: str, query: str, state: str = "open", limit: int = 20) -> list[Issue]:
        args = [
            self.cli,
            "issue",
            "list",
            "--search",
            query,
            "--state",
            state,
            "--json",
            ISSUE_FIELDS,
            "--limit",
            str(limit),
        ]
        target_repo = repo or self.default_repo
        if target_repo:
            args.extend(["--repo", target_repo])
        data = run_json(args)
        return [parse_github_issue(item, target_repo) for item in _as_list(data)]

    def create_issue(
        self,
        repo: str,
        title: str,
        body: str,
        labels: list[str] | None = None,
        assignees: list[str] | None = None,
        dry_run: bool = True,
    ) -> ScmMutationResult:
        target_repo = repo or self.default_repo
        command = _github_issue_create_command(self.cli, target_repo, title, "<body-file>", labels or [], assignees or [])
        if dry_run:
            return ScmMutationResult(True, "create_issue", True, command, "dry-run only")
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md") as body_file:
            body_file.write(body)
            body_file.flush()
            args = _github_issue_create_command(self.cli, target_repo, title, body_file.name, labels or [], assignees or [])
            proc = run_command(args, timeout=60)
        detail = (proc.stdout or proc.stderr).strip()
        ok = proc.returncode == 0
        url = detail.splitlines()[-1] if ok and detail else ""
        return ScmMutationResult(ok, "create_issue", False, args, detail, url=url)

    def view_change_request(self, repo: str, number: str) -> ChangeRequest:
        args = [self.cli, "pr", "view", number, "--json", PR_FIELDS]
        if repo:
            args.extend(["--repo", repo])
        return parse_github_pr(run_json(args), repo or self.default_repo)


def parse_github_issue(raw: object, repo: str = "") -> Issue:
    item = raw if isinstance(raw, dict) else {}
    author = item.get("author") or {}
    return Issue(
        id=str(item.get("id") or item.get("number") or ""),
        number=str(item.get("number") or ""),
        title=str(item.get("title") or ""),
        state=str(item.get("state") or ""),
        labels=names_from_nodes(item.get("labels"), "name"),
        assignees=names_from_nodes(item.get("assignees"), "login", "name"),
        author=str(author.get("login") or author.get("name") or "") if isinstance(author, dict) else str(author),
        url=str(item.get("url") or ""),
        updated_at=parse_datetime(item.get("updatedAt") or item.get("updated_at")),
        body=str(item.get("body") or ""),
        repo=repo,
    )


def parse_github_pr(raw: object, repo: str = "") -> ChangeRequest:
    item = raw if isinstance(raw, dict) else {}
    author = item.get("author") or {}
    return ChangeRequest(
        id=str(item.get("id") or item.get("number") or ""),
        number=str(item.get("number") or ""),
        title=str(item.get("title") or ""),
        state=str(item.get("state") or ""),
        assignees=names_from_nodes(item.get("assignees"), "login", "name"),
        reviewers=names_from_nodes(item.get("reviewers"), "login", "name"),
        author=str(author.get("login") or author.get("name") or "") if isinstance(author, dict) else str(author),
        url=str(item.get("url") or ""),
        updated_at=parse_datetime(item.get("updatedAt") or item.get("updated_at")),
        source_branch=str(item.get("headRefName") or item.get("source_branch") or ""),
        target_branch=str(item.get("baseRefName") or item.get("target_branch") or ""),
        body=str(item.get("body") or ""),
        repo=repo,
    )


def _as_list(data: object) -> list[object]:
    return data if isinstance(data, list) else []


def _github_issue_create_command(
    cli: str,
    repo: str,
    title: str,
    body_file: str,
    labels: list[str],
    assignees: list[str],
) -> list[str]:
    args = [cli, "issue", "create", "--title", title, "--body-file", body_file]
    if repo:
        args.extend(["--repo", repo])
    for label in labels:
        args.extend(["--label", label])
    for assignee in assignees:
        args.extend(["--assignee", assignee])
    return args
