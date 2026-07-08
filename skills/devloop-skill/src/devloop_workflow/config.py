from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:  # Python 3.11+
    import tomllib  # type: ignore[import-not-found]
except ModuleNotFoundError:  # pragma: no cover - exercised on older Python only
    tomllib = None


DEFAULT_CONFIG_PATH = Path("~/.devloop-skill/config.toml")


class ConfigError(RuntimeError):
    pass


@dataclass
class WorkspaceConfig:
    work_dir: Path
    repos: list[Path] = field(default_factory=list)


@dataclass
class ScmConfig:
    provider: str = "github"
    host: str = "github.com"
    username: str = ""
    default_repo: str = ""
    github_cli: str = "gh"
    gitlab_cli: str = "glab"


@dataclass
class DevloopWorkflowConfig:
    path: Path
    workspace: WorkspaceConfig
    scm: ScmConfig


_ENV_PATTERN = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


def load_config(path: str | Path | None = None) -> DevloopWorkflowConfig:
    config_path = expand_path(path or DEFAULT_CONFIG_PATH)
    if not config_path.exists():
        raise ConfigError(
            f"Config file not found: {config_path}. Create ~/.devloop-skill/config.toml "
            "or pass --config <path>."
        )
    raw = _loads_toml(config_path.read_text(encoding="utf-8"), config_path)
    return parse_config(_expand_value(raw), config_path)


def parse_config(raw: dict[str, Any], path: str | Path = DEFAULT_CONFIG_PATH) -> DevloopWorkflowConfig:
    config_path = expand_path(path)
    base_dir = config_path.parent
    workspace_raw = raw.get("workspace", {})
    scm_raw = raw.get("scm", {})

    provider = str(scm_raw.get("provider", "github")).lower()
    if provider not in {"github", "gitlab"}:
        raise ConfigError("scm.provider must be github or gitlab")

    workspace = WorkspaceConfig(
        work_dir=expand_path(workspace_raw.get("work_dir", "."), base_dir),
        repos=[expand_path(v, base_dir) for v in workspace_raw.get("repos", [])],
    )

    github_raw = scm_raw.get("github", {})
    gitlab_raw = scm_raw.get("gitlab", {})
    scm = ScmConfig(
        provider=provider,
        host=str(scm_raw.get("host", "github.com")),
        username=str(scm_raw.get("username", "")),
        default_repo=str(scm_raw.get("default_repo", "")),
        github_cli=str(github_raw.get("cli", "gh")),
        gitlab_cli=str(gitlab_raw.get("cli", "glab")),
    )

    return DevloopWorkflowConfig(path=config_path, workspace=workspace, scm=scm)


def expand_path(value: str | Path, base_dir: Path | None = None) -> Path:
    expanded = Path(os.path.expanduser(os.path.expandvars(str(value))))
    if not expanded.is_absolute() and base_dir is not None:
        expanded = base_dir / expanded
    return expanded.resolve()


def _expand_value(value: Any) -> Any:
    if isinstance(value, str):
        return os.path.expanduser(_ENV_PATTERN.sub(lambda m: os.environ.get(m.group(1), ""), value))
    if isinstance(value, list):
        return [_expand_value(v) for v in value]
    if isinstance(value, dict):
        return {k: _expand_value(v) for k, v in value.items()}
    return value


def _loads_toml(text: str, path: Path) -> dict[str, Any]:
    if tomllib is not None:
        try:
            return tomllib.loads(text)
        except tomllib.TOMLDecodeError as exc:  # type: ignore[union-attr]
            raise ConfigError(f"Invalid TOML config: {path}: {exc}") from exc
    return _loads_simple_toml(text, path)


def _loads_simple_toml(text: str, path: Path) -> dict[str, Any]:
    data: dict[str, Any] = {}
    current: dict[str, Any] = data
    pending_key: str | None = None
    pending_lines: list[str] = []
    for line_no, raw_line in enumerate(text.splitlines(), 1):
        line = _strip_comment(raw_line).strip()
        if not line:
            continue
        if pending_key is not None:
            pending_lines.append(line)
            if line.endswith("]"):
                current[pending_key] = _parse_value(" ".join(pending_lines), path, line_no)
                pending_key = None
                pending_lines = []
            continue
        if line.startswith("[") and line.endswith("]"):
            current = data
            for part in line[1:-1].split("."):
                current = current.setdefault(part, {})
            continue
        if "=" not in line:
            raise ConfigError(f"Invalid TOML config: {path}:{line_no}: expected key = value")
        key, value = [part.strip() for part in line.split("=", 1)]
        if value.startswith("[") and not value.endswith("]"):
            pending_key = key
            pending_lines = [value]
            continue
        current[key] = _parse_value(value, path, line_no)
    if pending_key is not None:
        raise ConfigError(f"Invalid TOML config: {path}: unterminated array for {pending_key}")
    return data


def _strip_comment(line: str) -> str:
    in_quote = False
    escaped = False
    result: list[str] = []
    for char in line:
        if char == "\\" and in_quote:
            escaped = not escaped
            result.append(char)
            continue
        if char == '"' and not escaped:
            in_quote = not in_quote
        if char == "#" and not in_quote:
            break
        result.append(char)
        escaped = False
    return "".join(result)


def _parse_value(value: str, path: Path, line_no: int) -> Any:
    value = value.strip()
    if value.startswith('"') and value.endswith('"'):
        return value[1:-1]
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1]
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_parse_value(part.strip(), path, line_no) for part in inner.split(",") if part.strip()]
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    try:
        return int(value)
    except ValueError:
        if value:
            return value
        raise ConfigError(f"Invalid TOML config: {path}:{line_no}: empty value")
