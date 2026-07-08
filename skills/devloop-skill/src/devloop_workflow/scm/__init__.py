from __future__ import annotations

from devloop_workflow.config import DevloopWorkflowConfig

from .base import ScmProvider
from .github import GitHubProvider
from .gitlab import GitLabProvider


def build_provider(config: DevloopWorkflowConfig) -> ScmProvider:
    if config.scm.provider == "gitlab":
        return GitLabProvider(config)
    return GitHubProvider(config)


__all__ = ["ScmProvider", "GitHubProvider", "GitLabProvider", "build_provider"]
