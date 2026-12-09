"""Compatibility entry point for the evaluator now in tools.review."""

from tools.review import *  # Keep existing imports from review working.


if __name__ == "__main__":
    raise SystemExit(main())
