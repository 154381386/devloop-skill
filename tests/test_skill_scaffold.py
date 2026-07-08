from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "devloop-skill"


def test_skill_has_required_files() -> None:
    assert (SKILL / "SKILL.md").exists()
    assert (SKILL / "references" / "requirement-discovery.md").exists()
    assert (SKILL / "references" / "code-workflow-rules.md").exists()
    assert (SKILL / "references" / "branch-commit-rules.md").exists()
    assert (SKILL / "templates" / "issue-draft.md").exists()
    assert (SKILL / "scripts" / "devloop_doctor.py").exists()
    assert (SKILL / "scripts" / "issue_flow.py").exists()
    assert (SKILL / "scripts" / "scm_query.py").exists()
    assert (SKILL / "src" / "devloop_workflow" / "scm" / "github.py").exists()


def test_skill_is_pure_scm_workflow_without_remote_or_report_features() -> None:
    scripts = {path.name for path in (SKILL / "scripts").glob("*.py")}
    assert {"devloop_doctor.py", "render_template.py", "issue_flow.py", "scm_query.py", "_bootstrap.py"} <= scripts
    assert "workday_report.py" not in scripts
    assert "mindset_report.py" not in scripts
    assert "feishu_send_card.py" not in scripts
    assert "install_cc_commands.py" not in scripts

    references = {path.name for path in (SKILL / "references").glob("*.md")}
    assert "remote-agent-rules.md" not in references
    assert "chat-provider-rules.md" not in references
    assert "workday-memory-rules.md" not in references
    assert "mindset-analysis-rules.md" not in references


def test_templates_expose_core_sections() -> None:
    issue_template = (SKILL / "templates" / "issue-draft.md").read_text(encoding="utf-8")
    for section in ["背景", "问题 / 需求", "目标行为", "验收标准", "风险与回滚"]:
        assert section in issue_template
    implementation_template = (SKILL / "templates" / "implementation-plan.md").read_text(encoding="utf-8")
    for section in ["Issue", "当前代码观察", "方案设计", "需要修改的文件", "校验计划"]:
        assert section in implementation_template
    validation_template = (SKILL / "templates" / "validation-log.md").read_text(encoding="utf-8")
    assert "| 命令 | 工作目录 | 结果 | 摘要 | 后续动作 |" in validation_template


def test_pr_mr_template_supports_issue_auto_close() -> None:
    template = (SKILL / "templates" / "pr-mr-description.md").read_text(encoding="utf-8")
    rules = (SKILL / "references" / "pr-mr-rules.md").read_text(encoding="utf-8")
    assert "{{closing_keywords}}" in template
    assert (SKILL / "templates" / "pr-description-feature.md").exists()
    assert (SKILL / "templates" / "pr-description-bugfix.md").exists()
    assert (SKILL / "templates" / "pr-description-refactor.md").exists()
    assert "Closes #123" in rules
    assert "Related to #123" in rules


def test_readme_documents_draft_mode() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    scm_rules = (SKILL / "references" / "scm-provider-rules.md").read_text(encoding="utf-8")
    assert "本地草稿模式" in readme
    assert "没有安装或登录 `gh` / `glab` 也可以先用" in readme
    assert "只覆盖源码交付流程" in readme
    assert "本地草稿模式" in scm_rules
    assert "远程 IM" not in readme
    assert "日报" not in readme
    assert "周报" not in readme


def test_issue_flow_draft_works_without_config(tmp_path: Path) -> None:
    import subprocess

    output = tmp_path / "issue.md"
    result = subprocess.run(
        [
            "python3",
            str(SKILL / "scripts" / "issue_flow.py"),
            "draft",
            "--title",
            "Test issue",
            "--problem",
            "Problem",
            "--output",
            str(output),
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert output.exists()
    assert "Test issue" in output.read_text(encoding="utf-8")
