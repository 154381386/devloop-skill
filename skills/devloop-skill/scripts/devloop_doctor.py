#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import asdict, dataclass


@dataclass
class ToolStatus:
    name: str
    found: bool
    path: str = ""
    version: str = ""
    error: str = ""


def check_tool(name: str, version_args: list[str]) -> ToolStatus:
    path = shutil.which(name) or ""
    if not path:
        return ToolStatus(name=name, found=False)
    try:
        result = subprocess.run(
            [name, *version_args],
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except Exception as exc:
        return ToolStatus(name=name, found=True, path=path, error=exc.__class__.__name__)
    output = (result.stdout or result.stderr or "").strip().splitlines()
    return ToolStatus(
        name=name,
        found=True,
        path=path,
        version=output[0] if output else "",
        error="" if result.returncode == 0 else f"exit_{result.returncode}",
    )


def main() -> int:
    statuses = [
        check_tool("git", ["--version"]),
        check_tool("gh", ["--version"]),
        check_tool("glab", ["--version"]),
    ]
    payload = {
        "ok": any(item.found for item in statuses if item.name in {"gh", "glab"}) and statuses[0].found,
        "draft_mode_available": statuses[0].found,
        "tools": [asdict(item) for item in statuses],
        "notes": [
            "GitHub workflows need gh.",
            "GitLab workflows need glab.",
            "Draft-only workflows only need git and Python.",
            "At least one SCM CLI should be available.",
        ],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if payload["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
