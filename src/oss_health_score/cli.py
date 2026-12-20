"""Command-line interface for oss-health-score."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .collectors import collect_local_repo, load_metrics_json
from .scorer import score_metrics


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="oss-health-score",
        description="Compute a deterministic health score for an open-source repository.",
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--path", help="Path to a local repository directory.")
    source.add_argument("--metrics", help="Path to a metrics JSON file.")
    parser.add_argument(
        "--format",
        choices=["text", "markdown", "json"],
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument("--output", help="Optional output file path.")
    parser.add_argument(
        "--min-score",
        type=float,
        help="Fail with exit code 1 if overall score is below this threshold (0-100).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.metrics:
            metrics = load_metrics_json(Path(args.metrics))
        else:
            repo_path = Path(args.path)
            if not repo_path.is_dir():
                print(f"Error: directory not found: {repo_path}", file=sys.stderr)
                return 2
            metrics = collect_local_repo(repo_path)
    except Exception as exc:
        print(f"Error reading input: {exc}", file=sys.stderr)
        return 2

    report = score_metrics(metrics)

    if args.format == "json":
        rendered = json.dumps(report.to_dict(), indent=2) + "
"
    elif args.format == "markdown":
        rendered = report.to_markdown()
    else:
        rendered = report.to_text()

    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)

    if args.min_score is not None and report.total_score < args.min_score:
        print(
            f"Health score {report.total_score:.1f} is below threshold {args.min_score:.1f}.",
            file=sys.stderr,
        )
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
