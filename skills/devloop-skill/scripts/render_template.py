#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from pathlib import Path


TOKEN_RE = re.compile(r"\{\{([a-zA-Z0-9_]+)\}\}")


def parse_vars(items: list[str]) -> dict[str, str]:
    values: dict[str, str] = {}
    for item in items:
        if "=" not in item:
            raise ValueError(f"expected key=value, got: {item}")
        key, value = item.split("=", 1)
        values[key.strip()] = value
    return values


def render(template: str, values: dict[str, str]) -> str:
    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        return values.get(key, f"{{{{{key}}}}}")

    return TOKEN_RE.sub(replace, template)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a DevLoop markdown template.")
    parser.add_argument("template", help="Path to template markdown file.")
    parser.add_argument("output", help="Path to write rendered markdown.")
    parser.add_argument("vars", nargs="*", help="Template variables as key=value.")
    args = parser.parse_args()

    template_path = Path(args.template)
    output_path = Path(args.output)
    values = parse_vars(args.vars)
    rendered = render(template_path.read_text(encoding="utf-8"), values)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered, encoding="utf-8")
    unresolved = sorted(set(TOKEN_RE.findall(rendered)))
    if unresolved:
        print("unresolved variables: " + ", ".join(unresolved))
    print(str(output_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

