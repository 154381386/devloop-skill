from __future__ import annotations

from pathlib import Path

from .config import DevloopWorkflowConfig
from .models import Issue, ScmMutationResult
from .scm import build_provider


def render_issue_draft(
    title: str,
    background: str = "",
    problem: str = "",
    target: str = "",
    non_goal: str = "",
    compatibility: str = "",
    acceptance: str = "",
    scope: str = "",
    risk: str = "",
    reference: str = "",
) -> str:
    return "\n".join(
        [
            f"# {title}",
            "",
            "## 背景",
            background or "待补充",
            "",
            "## 问题 / 需求",
            problem or "待补充",
            "",
            "## 目标行为",
            target or "待补充",
            "",
            "## 非目标",
            non_goal or "待补充",
            "",
            "## 兼容性要求",
            compatibility or "待补充",
            "",
            "## 验收标准",
            acceptance or "待补充",
            "",
            "## 影响范围",
            scope or "待补充",
            "",
            "## 风险与回滚",
            risk or "待补充",
            "",
            "## 参考信息",
            reference or "待补充",
            "",
        ]
    )


def write_issue_draft(output: Path, markdown: str, dry_run: bool = False) -> ScmMutationResult:
    if dry_run:
        return ScmMutationResult(True, "draft_issue", True, detail=f"would write {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(markdown, encoding="utf-8")
    return ScmMutationResult(True, "draft_issue", False, detail=f"written {output}", item={"path": str(output)})


def search_duplicate_issues(
    config: DevloopWorkflowConfig,
    query: str,
    repo: str = "",
    state: str = "open",
    limit: int = 20,
) -> list[Issue]:
    return build_provider(config).search_issues(repo or config.scm.default_repo, query, state=state, limit=limit)


def create_issue_from_body(
    config: DevloopWorkflowConfig,
    title: str,
    body: str,
    repo: str = "",
    labels: list[str] | None = None,
    assignees: list[str] | None = None,
    dry_run: bool = True,
) -> ScmMutationResult:
    return build_provider(config).create_issue(
        repo or config.scm.default_repo,
        title,
        body,
        labels=labels or [],
        assignees=assignees or [],
        dry_run=dry_run,
    )
