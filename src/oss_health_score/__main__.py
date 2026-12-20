"""Allow execution via `python3 -m oss_health_score`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
