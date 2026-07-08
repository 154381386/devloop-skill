from __future__ import annotations

import json
import shutil
import subprocess
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Sequence

from devloop_workflow.models import ChangeRequest, CheckResult, Issue, ScmMutationResult


class ScmProvider(ABC):
    @abstractmethod
    def auth_status(self) -> CheckResult:
        raise NotImplementedError

    @abstractmethod
    def list_my_issues(self, since: datetime | None = None) -> list[Issue]:
        raise NotImplementedError

    @abstractmethod
    def list_my_change_requests(self, since: datetime | None = None) -> list[ChangeRequest]:
        raise NotImplementedError

    @abstractmethod
    def view_issue(self, repo: str, number: str) -> Issue:
        raise NotImplementedError

    @abstractmethod
    def search_issues(self, repo: str, query: str, state: str = "open", limit: int = 20) -> list[Issue]:
        raise NotImplementedError

    @abstractmethod
    def create_issue(
        self,
        repo: str,
        title: str,
        body: str,
        labels: list[str] | None = None,
        assignees: list[str] | None = None,
        dry_run: bool = True,
    ) -> ScmMutationResult:
        raise NotImplementedError

    @abstractmethod
    def view_change_request(self, repo: str, number: str) -> ChangeRequest:
        raise NotImplementedError


def cli_exists(binary: str) -> bool:
    return shutil.which(binary) is not None


def run_command(args: Sequence[str], timeout: int = 30) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        list(args),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
        check=False,
    )


def run_json(args: Sequence[str], timeout: int = 30) -> object:
    proc = run_command(args, timeout=timeout)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        raise RuntimeError(detail or f"Command failed: {' '.join(args)}")
    try:
        return json.loads(proc.stdout or "null")
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Command did not return JSON: {' '.join(args)}") from exc


def parse_datetime(value: object) -> datetime | None:
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed


def names_from_nodes(value: object, *keys: str) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        names: list[str] = []
        for item in value:
            if isinstance(item, str):
                names.append(item)
            elif isinstance(item, dict):
                for key in keys or ("login", "username", "name"):
                    candidate = item.get(key)
                    if candidate:
                        names.append(str(candidate))
                        break
        return names
    return []
