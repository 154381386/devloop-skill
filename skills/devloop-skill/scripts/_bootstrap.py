from pathlib import Path
import sys


def main_for(command: str) -> int:
    script = Path(__file__).resolve()
    candidates = [
        script.parents[1] / "src",
        script.parents[3] / "src",
    ]
    for src in candidates:
        if (src / "devloop_workflow").exists():
            sys.path.insert(0, str(src))
            break
    else:
        raise SystemExit(
            "Cannot find devloop_workflow source. Install the package or copy src/devloop_workflow into the Skill directory."
        )

    from devloop_workflow.cli import main

    return main([command, *sys.argv[1:]])
