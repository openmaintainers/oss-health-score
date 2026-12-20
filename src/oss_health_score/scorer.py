"""Deterministic five-dimension repository health scoring engine."""

from __future__ import annotations

from typing import Any

from .models import DimensionScore, HealthReport, SignalResult

WEIGHTS: dict[str, float] = {
    "maintenance": 0.25,
    "community": 0.20,
    "documentation": 0.20,
    "security": 0.20,
    "sustainability": 0.15,
}


def compute_grade(score: float) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def _dim_score(signals: list[SignalResult]) -> float:
    total_max = sum(s.max_points for s in signals)
    if total_max <= 0:
        return 0.0
    earned = sum(s.points for s in signals)
    return round((earned / total_max) * 100.0, 2)


def _bool_signal(name: str, value: bool, max_points: float, ok_msg: str, fail_msg: str) -> SignalResult:
    return SignalResult(
        name=name,
        passed=bool(value),
        points=max_points if value else 0.0,
        max_points=max_points,
        reason=ok_msg if value else fail_msg,
    )


def score_metrics(metrics: dict[str, Any]) -> HealthReport:
    """Compute a HealthReport from a normalized metrics dictionary."""
    repo_name = str(metrics.get("repository") or "unknown")
    maint = metrics.get("maintenance", {})
    comm = metrics.get("community", {})
    docs = metrics.get("documentation", {})
    sec = metrics.get("security", {})
    sust = metrics.get("sustainability", {})

    # 1. Maintenance & Activity (25%)
    days_since_commit = maint.get("days_since_last_commit")
    if days_since_commit is None:
        commit_pts, commit_ok, commit_reason = 0.0, False, "Last commit age unknown."
    elif days_since_commit <= 30:
        commit_pts, commit_ok, commit_reason = 40.0, True, f"Active commit within 30 days ({days_since_commit}d)."
    elif days_since_commit <= 90:
        commit_pts, commit_ok, commit_reason = 25.0, True, f"Commit within 90 days ({days_since_commit}d)."
    elif days_since_commit <= 180:
        commit_pts, commit_ok, commit_reason = 10.0, False, f"No commit in {days_since_commit} days."
    else:
        commit_pts, commit_ok, commit_reason = 0.0, False, f"Stale: last commit {days_since_commit} days ago."

    bus_factor = int(maint.get("bus_factor", 1) or 1)
    if bus_factor >= 3:
        bf_pts, bf_ok, bf_reason = 30.0, True, f"Healthy bus factor ({bus_factor})."
    elif bus_factor == 2:
        bf_pts, bf_ok, bf_reason = 20.0, True, "Bus factor of 2; consider adding a third maintainer."
    else:
        bf_pts, bf_ok, bf_reason = 5.0, False, "Single-maintainer bus factor (1)."

    maint_signals = [
        SignalResult("recent_commits", commit_ok, commit_pts, 40.0, commit_reason),
        SignalResult("bus_factor", bf_ok, bf_pts, 30.0, bf_reason),
        _bool_signal(
            "active_issue_triage",
            bool(maint.get("issue_response_median_days") is not None and maint.get("issue_response_median_days") <= 7),
            30.0,
            "Median issue response time is <= 7 days.",
            "Track and keep median issue response time <= 7 days.",
        ),
    ]

    # 2. Community & Governance (20%)
    contrib_count = int(comm.get("contributors_last_year", 0) or 0)
    comm_signals = [
        _bool_signal("code_of_conduct", bool(comm.get("has_code_of_conduct")), 25.0, "CODE_OF_CONDUCT.md present.", "Add CODE_OF_CONDUCT.md."),
        _bool_signal("contributing_guide", bool(comm.get("has_contributing")), 25.0, "CONTRIBUTING.md present.", "Add CONTRIBUTING.md."),
        _bool_signal("governance_doc", bool(comm.get("has_governance")), 25.0, "GOVERNANCE.md present.", "Document decision-making in GOVERNANCE.md."),
        SignalResult(
            "contributors",
            contrib_count >= 3,
            25.0 if contrib_count >= 5 else (15.0 if contrib_count >= 2 else (5.0 if contrib_count == 1 else 0.0)),
            25.0,
            f"{contrib_count} contributor(s) in the last year.",
        ),
    ]

    # 3. Documentation & Onboarding (20%)
    doc_signals = [
        _bool_signal("readme", bool(docs.get("has_readme")), 35.0, "README.md present.", "Add a clear README.md with quickstart steps."),
        _bool_signal("license", bool(docs.get("has_license")), 25.0, "LICENSE present.", "Add an explicit open-source LICENSE file."),
        _bool_signal("changelog", bool(docs.get("has_changelog")), 20.0, "CHANGELOG.md present.", "Add CHANGELOG.md to track releases."),
        _bool_signal("docs_or_examples", bool(docs.get("has_docs_dir") or docs.get("has_examples_dir")), 20.0, "Docs or examples directory present.", "Add a docs/ or examples/ directory for onboarding."),
    ]

    # 4. Security & Supply Chain (20%)
    sec_signals = [
        _bool_signal("security_policy", bool(sec.get("has_security_policy")), 35.0, "SECURITY.md present.", "Add SECURITY.md with private disclosure instructions."),
        _bool_signal("ci_workflows", bool(sec.get("has_ci")), 30.0, "CI workflow configuration detected.", "Add CI workflows under .github/workflows/."),
        _bool_signal("dependency_updates", bool(sec.get("has_dependabot_or_renovate")), 20.0, "Automated dependency updates configured.", "Enable Dependabot or Renovate."),
        _bool_signal("lockfile_or_pinned_deps", bool(sec.get("has_lockfile")), 15.0, "Lockfile or pinned dependencies detected.", "Commit a lockfile or pinned dependency manifest."),
    ]

    # 5. Release & Sustainability (15%)
    sust_signals = [
        _bool_signal("tagged_releases", bool(sust.get("has_releases")), 35.0, "Tagged releases published.", "Publish versioned releases/tags."),
        _bool_signal("issue_templates", bool(sust.get("has_issue_templates")), 25.0, "Issue templates configured.", "Add issue templates under .github/ISSUE_TEMPLATE/."),
        _bool_signal("pr_template", bool(sust.get("has_pr_template")), 20.0, "Pull request template configured.", "Add .github/PULL_REQUEST_TEMPLATE.md."),
        _bool_signal("funding_info", bool(sust.get("has_funding")), 20.0, "Funding / sponsorship metadata present.", "Add .github/FUNDING.yml if seeking sponsorship."),
    ]

    dimensions = [
        DimensionScore("maintenance", "Maintenance & Activity", WEIGHTS["maintenance"], _dim_score(maint_signals), maint_signals),
        DimensionScore("community", "Community & Governance", WEIGHTS["community"], _dim_score(comm_signals), comm_signals),
        DimensionScore("documentation", "Documentation & Onboarding", WEIGHTS["documentation"], _dim_score(doc_signals), doc_signals),
        DimensionScore("security", "Security & Supply Chain", WEIGHTS["security"], _dim_score(sec_signals), sec_signals),
        DimensionScore("sustainability", "Release & Sustainability", WEIGHTS["sustainability"], _dim_score(sust_signals), sust_signals),
    ]

    total = round(sum(d.score * d.weight for d in dimensions), 2)
    recommendations = [
        f"[{d.label}] {s.reason}"
        for d in dimensions
        for s in d.signals
        if not s.passed
    ][:8]

    return HealthReport(
        repository=repo_name,
        total_score=total,
        grade=compute_grade(total),
        dimensions=dimensions,
        recommendations=recommendations,
    )
