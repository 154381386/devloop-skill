from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "devloop-skill"


def test_skill_has_required_files() -> None:
    assert (SKILL / "SKILL.md").exists()
    assert (SKILL / "references" / "requirement-discovery.md").exists()
    assert (SKILL / "templates" / "issue-draft.md").exists()
    assert (SKILL / "scripts" / "devloop_doctor.py").exists()


def test_skill_is_pure_devloop_without_report_features() -> None:
    scripts = {path.name for path in (SKILL / "scripts").glob("*.py")}
    assert scripts == {"devloop_doctor.py", "render_template.py"}


def test_templates_expose_core_sections() -> None:
    issue_template = (SKILL / "templates" / "issue-draft.md").read_text(encoding="utf-8")
    for section in ["背景", "问题 / 需求", "目标行为", "验收标准", "风险与回滚"]:
        assert section in issue_template


def test_pr_mr_template_supports_issue_auto_close() -> None:
    template = (SKILL / "templates" / "pr-mr-description.md").read_text(encoding="utf-8")
    rules = (SKILL / "references" / "pr-mr-rules.md").read_text(encoding="utf-8")
    assert "{{closing_keywords}}" in template
    assert "Closes #123" in rules
    assert "Related to #123" in rules
