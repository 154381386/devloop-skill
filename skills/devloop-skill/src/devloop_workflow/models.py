from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class CheckResult:
    name: str
    status: str
    detail: str = ""

    @property
    def ok(self) -> bool:
        return self.status == "pass"


@dataclass
class Issue:
    id: str
    number: str
    title: str
    state: str
    labels: list[str] = field(default_factory=list)
    assignees: list[str] = field(default_factory=list)
    author: str = ""
    url: str = ""
    updated_at: datetime | None = None
    body: str = ""
    repo: str = ""


@dataclass
class ScmMutationResult:
    ok: bool
    action: str
    dry_run: bool
    command: list[str] = field(default_factory=list)
    detail: str = ""
    url: str = ""
    item: dict[str, Any] = field(default_factory=dict)


@dataclass
class ChangeRequest:
    id: str
    number: str
    title: str
    state: str
    assignees: list[str] = field(default_factory=list)
    reviewers: list[str] = field(default_factory=list)
    author: str = ""
    url: str = ""
    updated_at: datetime | None = None
    source_branch: str = ""
    target_branch: str = ""
    body: str = ""
    repo: str = ""


@dataclass
class ReviewStatus:
    kind: str
    state: str
    url: str = ""
    updated_at: datetime | None = None


def dataclass_to_jsonable(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    if hasattr(value, "__dataclass_fields__"):
        return {k: dataclass_to_jsonable(v) for k, v in asdict(value).items()}
    if isinstance(value, list):
        return [dataclass_to_jsonable(v) for v in value]
    if isinstance(value, dict):
        return {str(k): dataclass_to_jsonable(v) for k, v in value.items()}
    return value
