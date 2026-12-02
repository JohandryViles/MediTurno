#!/usr/bin/env python3
"""Falla ante hallazgos altos/críticos en un reporte SARIF."""

import json
import sys
from pathlib import Path


def severity(result: dict, rules: dict) -> tuple[str, float]:
    rule = rules.get(result.get("ruleId"), {})
    props = {**rule.get("properties", {}), **result.get("properties", {})}
    score = props.get("security-severity") or props.get("security_severity") or 0
    try:
        score = float(score)
    except (TypeError, ValueError):
        score = 0.0
    level = result.get("level", "warning").lower()
    declared = (
        props.get("severity")
        or props.get("problem.severity")
        or rule.get("defaultConfiguration", {}).get("level")
        or ""
    )
    if str(declared).lower() in {"error", "high", "critical"}:
        level = "error"
    if str(result.get("ruleId", "")).startswith("mediturno."):
        # Las reglas propias están declaradas como ERROR; conservar su política
        # de bloqueo incluso si el conversor SARIF no copia ese campo al result.
        level = "error"
    return level, score


def main() -> int:
    report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    blocking = []
    for run in report.get("runs", []):
        rules = {r.get("id"): r for r in run.get("tool", {}).get("driver", {}).get("rules", [])}
        for result in run.get("results", []):
            level, score = severity(result, rules)
            if level == "error" or score >= 7.0:
                loc = (result.get("locations") or [{}])[0].get("physicalLocation", {})
                file = loc.get("artifactLocation", {}).get("uri", "(archivo desconocido)")
                line = loc.get("region", {}).get("startLine", "?")
                blocking.append(f"{result.get('ruleId')} {file}:{line} (level={level}, score={score})")
    if blocking:
        print("Quality gate: merge bloqueado por hallazgos críticos/altos:", file=sys.stderr)
        print("\n".join(f"- {finding}" for finding in blocking), file=sys.stderr)
        return 1
    print("Quality gate: sin hallazgos críticos o altos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
