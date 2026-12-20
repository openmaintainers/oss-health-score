# OpenMaintainers: `oss-health-score`

A transparent, deterministic **repository health scoring model** for open-source maintainers, stewards, and organizations.

Part of the [OpenMaintainers](https://github.com/openmaintainers) toolkit — zero external runtime dependencies, pure Python 3.10+, CLI-first, and CI-ready.

## What It Measures

`oss-health-score` evaluates a repository across **five weighted dimensions** (0–100 total score, graded **A** through **F**):

| Dimension | Weight | Example Signals |
| --- | --- | --- |
| **Maintenance & Activity** | 25% | Recent commits, issue/PR response times, bus factor |
| **Community & Governance** | 20% | `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `GOVERNANCE.md`, contributor count |
| **Documentation & Onboarding** | 20% | `README.md`, `CHANGELOG.md`, `LICENSE`, examples/docs directory |
| **Security & Supply Chain** | 20% | `SECURITY.md`, lockfiles/pinned deps, CI workflows, automated dep updates |
| **Release & Sustainability** | 15% | Tagged releases, release cadence, issue/PR templates, funding/sponsorship info |

See [docs/scoring-methodology.md](docs/scoring-methodology.md) for the exact weights, thresholds, and rationale.

## Quick Start

### 1. Score a local repository directory
```bash
python3 -m oss_health_score --path . --format markdown
```

### 2. Score using a JSON metrics snapshot (CI / API exports)
```bash
python3 -m oss_health_score --metrics examples/sample-metrics.json --format json
```

### 3. Enforce a minimum health threshold in CI
```bash
python3 -m oss_health_score --path . --min-score 70 --format text
```
Exits `0` if passing, `1` if below `--min-score`, and `2` on invalid input.

## Repository Layout

```text
oss-health-score/
├── .github/
│   └── workflows/
│       └── health-score.yml
├── docs/
│   └── scoring-methodology.md
├── examples/
│   └── sample-metrics.json
├── schemas/
│   └── metrics.schema.json
├── src/
│   └── oss_health_score/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       ├── collectors.py
│       ├── models.py
│       └── scorer.py
├── tests/
│   └── test_scorer.py
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
├── README.md
└── SECURITY.md
```

## Installation (Editable / Local)

```bash
pip install -e .
oss-health-score --path .
```

## License

MIT — see [LICENSE](LICENSE).
