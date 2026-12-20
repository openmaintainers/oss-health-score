# Contributing to `oss-health-score`

Thanks for helping improve open-source repository health metrics!

## Principles
- **Zero-dependency core:** Keep `src/oss_health_score/` strictly on the Python standard library.
- **Deterministic scoring:** Given the same inputs, the score and grade must always be identical.
- **Explainable signals:** Every point added or deducted must include a clear human-readable reason.

## Running Tests
```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
