# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-20
### Added
- Five-dimension weighted repository health scoring model (`scorer.py`).
- Zero-dependency local repository collector and JSON metrics loader (`collectors.py`).
- CLI with `text`, `markdown`, and `json` output formats plus `--min-score` CI gate.
- JSON Schema (`schemas/metrics.schema.json`) and sample metrics (`examples/sample-metrics.json`).
- Scoring methodology documentation, GitHub Actions workflow, and unit tests.
