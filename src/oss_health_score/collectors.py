"""Collectors for loading metrics from JSON files or local git repositories."""

from __future__ import annotations

import datetime
import json
from pathlib import Path
import subprocess
from typing import Any


def load_metrics_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _exists_any(root: Path, candidates: list[str]) -> bool:
    for rel in candidates:
        if (root / rel).exists():
            return True
    return False


def _git_days_since_last_commit(root: Path) -> int | None:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "log", "-1", "--format=%ct"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        if not out:
            return None
        ts = datetime.datetime.fromtimestamp(int(out), tz=datetime.timezone.utc)
        now = datetime.datetime.now(tz=datetime.timezone.utc)
        return max(0, (now - ts).days)
    except Exception:
        return None


def _git_has_tags(root: Path) -> bool:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "tag", "--list"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return bool(out)
    except Exception:
        return False


def _git_recent_contributors(root: Path) -> int:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "shortlog", "-sn", "--since=1 year ago", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        if not out:
            return 0
        return len([line for line in out.splitlines() if line.strip()])
    except Exception:
        return 0


def collect_local_repo(path: Path) -> dict[str, Any]:
    """Inspect a local repository directory and return a metrics dictionary."""
    root = path.resolve()
    workflows_dir = root / ".github" / "workflows"
    has_ci = workflows_dir.is_dir() and any(workflows_dir.glob("*.y*ml"))
    issue_tpl_dir = root / ".github" / "ISSUE_TEMPLATE"
    has_issue_templates = (
        issue_tpl_dir.is_dir() and any(issue_tpl_dir.iterdir())
    ) or (root / ".github" / "ISSUE_TEMPLATE.md").exists()

    contributors = _git_recent_contributors(root)
    return {
        "repository": root.name,
        "maintenance": {
            "days_since_last_commit": _git_days_since_last_commit(root),
            "bus_factor": max(1, min(contributors, 3)) if contributors else 1,
            "issue_response_median_days": None,
        },
        "community": {
            "has_code_of_conduct": _exists_any(root, ["CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md"]),
            "has_contributing": _exists_any(root, ["CONTRIBUTING.md", ".github/CONTRIBUTING.md"]),
            "has_governance": _exists_any(root, ["GOVERNANCE.md", "governance/GOVERNANCE.md"]),
            "contributors_last_year": contributors,
        },
        "documentation": {
            "has_readme": _exists_any(root, ["README.md", "README.rst", "README"]),
            "has_license": _exists_any(root, ["LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"]),
            "has_changelog": _exists_any(root, ["CHANGELOG.md", "CHANGES.md", "HISTORY.md"]),
            "has_docs_dir": (root / "docs").is_dir(),
            "has_examples_dir": (root / "examples").is_dir(),
        },
        "security": {
            "has_security_policy": _exists_any(root, ["SECURITY.md", ".github/SECURITY.md"]),
            "has_ci": has_ci,
            "has_dependabot_or_renovate": _exists_any(
                root,
                [".github/dependabot.yml", ".github/dependabot.yaml", "renovate.json", ".github/renovate.json"],
            ),
            "has_lockfile": _exists_any(
                root,
                ["package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock", "uv.lock", "Cargo.lock", "go.sum"],
            ),
        },
        "sustainability": {
            "has_releases": _git_has_tags(root),
            "has_issue_templates": has_issue_templates,
            "has_pr_template": _exists_any(root, [".github/PULL_REQUEST_TEMPLATE.md", "PULL_REQUEST_TEMPLATE.md"]),
            "has_funding": _exists_any(root, [".github/FUNDING.yml", "FUNDING.yml"]),
        },
    }
