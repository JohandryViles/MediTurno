#!/usr/bin/env python3
"""Exige una justificación visible para cada supresión nosemgrep."""

import re
import sys
from pathlib import Path

SUPPRESSION = re.compile(r"#\s*nosemgrep\s*:", re.IGNORECASE)
JUSTIFICATION = re.compile(r"justificaci[oó]n\s*:\s*\S+", re.IGNORECASE)


def main() -> int:
    files = [Path(arg) for arg in sys.argv[1:]] or list(Path(".").rglob("*.py"))
    failures = []
    for path in files:
        if any(part in {".git", ".venv", "venv"} for part in path.parts):
            continue
        try:
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if SUPPRESSION.search(line) and not JUSTIFICATION.search(line):
                    failures.append(f"{path}:{number}: nosemgrep sin 'justificación: ...'")
        except (OSError, UnicodeError):
            continue
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print("Todas las supresiones nosemgrep incluyen justificación.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
