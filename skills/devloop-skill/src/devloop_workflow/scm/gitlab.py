from __future__ import annotations

from datetime import datetime

from devloop_workflow.config import DevloopWorkflowConfig
from devloop_workflow.models import ChangeRequest, CheckResult, Issue, ScmMutationResult

from .base import ScmProvider, cli_exists, names_from_nodes, parse_datetime, run_command, run_json


class GitLabProvider(ScmProvider):
    def __init__(self, config: DevloopWorkflowConfig):
        self.config = config
        self.cli = config.scm.gitlab_cli
        self.default_repo = config.scm.default_repo

    def auth_status(self) -> CheckResult:
        if not cli_exists(self.cli):
            return CheckResult("glab cli", "fail", f"`{self.cli}` not found in PATH")
        args = [self.cli, "auth", "status"]
        if self.config.scm.host:
            args.extend(["--hostname", self.config.scm.host])
        proc = run_command(args, timeout=20)
        if proc.returncode == 0:
            return CheckResult("glab auth", "pass", "Authenticated")
        return CheckResult("glab auth", "fail", (proc.stderr or proc.stdout).strip())

    def list_my_issues(self, since: datetime | None = None) -> list[Issue]:
        args = [self.cli, "issue", "list", "--output", "json"]
        if self.default_repo:
            args.extend(["--repo", self.default_repo])
        data = run_json(args)
        issues = [parse_gitlab_issue(item, self.default_repo) for item in _as_list(data)]
        if since:
            issues = [issue for issue in issues if not issue.updated_at or issue.updated_at >= since]
        return issues

    def list_my_change_requests(self, since: datetime | None = None) -> list[ChangeRequest]:
        args = [self.cli, "mr", "list", "--output", "json"]
        if self.default_repo:
            args.extend(["--repo", self.default_repo])
        data = run_json(args)
        changes = [parse_gitlab_mr(item, self.default_repo) for item in _as_list(data)]
        if since:
            changes = [change for change in changes if not change.updated_at or change.updated_at >= since]
        return changes

    def view_issue(self, repo: str, number: str) -> Issue:
        target_repo = repo or self.default_repo
        args = [self.cli, "issue", "view", number, "--output", "json"]
        if target_repo:
            args.extend(["--repo", target_repo])
        data = run_json(args)
        return parse_gitlab_issue(data, target_repo)

    def search_issues(self, repo: str, query: str, state: str = "opened", limit: int = 20) -> list[Issue]:
        state = {"open": "opened", "closed": "closed", "all": "all"}.get(state, state)
        args = [self.cli, "issue", "list", "--search", query, "--state", state, "--output", "json"]
        target_repo = repo or self.default_repo
        if target_repo:
            args.extend(["--repo", target_repo])
        data = run_json(args)
        return [parse_gitlab_issue(item, target_repo) for item in _as_list(data)[:limit]]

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
        args = _gitlab_issue_create_command(self.cli, target_repo, title, body, labels or [], assignees or [])
        if dry_run:
            preview = _gitlab_issue_create_command(self.cli, target_repo, title, "<description>", labels or [], assignees or [])
            return ScmMutationResult(True, "create_issue", True, preview, "dry-run only")
        proc = run_command(args, timeout=60)
        detail = (proc.stdout or proc.stderr).strip()
        ok = proc.returncode == 0
        url = detail.splitlines()[-1] if ok and detail else ""
        return ScmMutationResult(ok, "create_issue", False, args, detail, url=url)

    def view_change_request(self, repo: str, number: str) -> ChangeRequest:
        target_repo = repo or self.default_repo
        args = [self.cli, "mr", "view", number, "--output", "json"]
        if target_repo:
            args.extend(["--repo", target_repo])
        data = run_json(args)
        return parse_gitlab_mr(data, target_repo)


def parse_gitlab_issue(raw: object, repo: str = "") -> Issue:
    item = raw if isinstance(raw, dict) else {}
    return Issue(
        id=str(item.get("id") or item.get("iid") or item.get("number") or ""),
        number=str(item.get("iid") or item.get("number") or ""),
        title=str(item.get("title") or ""),
        state=str(item.get("state") or ""),
        labels=names_from_nodes(item.get("labels"), "name"),
        assignees=names_from_nodes(item.get("assignees") or item.get("assignee"), "username", "name"),
        author=_person_name(item.get("author")),
        url=str(item.get("web_url") or item.get("url") or ""),
        updated_at=parse_datetime(item.get("updated_at") or item.get("updatedAt")),
        body=str(item.get("description") or item.get("body") or ""),
        repo=repo,
    )


def parse_gitlab_mr(raw: object, repo: str = "") -> ChangeRequest:
    item = raw if isinstance(raw, dict) else {}
    return ChangeRequest(
        id=str(item.get("id") or item.get("iid") or item.get("number") or ""),
        number=str(item.get("iid") or item.get("number") or ""),
        title=str(item.get("title") or ""),
        state=str(item.get("state") or ""),
        assignees=names_from_nodes(item.get("assignees") or item.get("assignee"), "username", "name"),
        reviewers=names_from_nodes(item.get("reviewers"), "username", "name"),
        author=_person_name(item.get("author")),
        url=str(item.get("web_url") or item.get("url") or ""),
        updated_at=parse_datetime(item.get("updated_at") or item.get("updatedAt")),
        source_branch=str(item.get("source_branch") or item.get("sourceBranch") or ""),
        target_branch=str(item.get("target_branch") or item.get("targetBranch") or ""),
        body=str(item.get("description") or item.get("body") or ""),
        repo=repo,
    )


def _person_name(value: object) -> str:
    if isinstance(value, dict):
        return str(value.get("username") or value.get("login") or value.get("name") or "")
    return str(value or "")


def _as_list(data: object) -> list[object]:
    return data if isinstance(data, list) else []


def _gitlab_issue_create_command(
    cli: str,
    repo: str,
    title: str,
    body: str,
    labels: list[str],
    assignees: list[str],
) -> list[str]:
    args = [cli, "issue", "create", "--title", title, "--description", body]
    if repo:
        args.extend(["--repo", repo])
    for label in labels:
        args.extend(["--label", label])
    for assignee in assignees:
        args.extend(["--assignee", assignee])
    return args
