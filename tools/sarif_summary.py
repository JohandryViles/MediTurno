#!/usr/bin/env python3
"""Resume resultados SARIF de Semgrep como tabla Markdown/JSON."""

import argparse
import json
from pathlib import Path

SEVERITY = {"ERROR": "Alta", "WARNING": "Media", "NOTE": "Baja"}


def read_findings(path: Path) -> list[dict]:
    report = json.loads(path.read_text(encoding="utf-8"))
    rules = {
        item["id"]: item.get("properties", {}).get("tags", [])
        for item in report.get("runs", [{}])[0].get("tool", {}).get("driver", {}).get("rules", [])
    }
    rows = []
    for run in report.get("runs", []):
        for result in run.get("results", []):
            rule_id = result.get("ruleId", "unknown")
            tags = rules.get(rule_id, []) + result.get("properties", {}).get("tags", [])
            cwe = next((str(tag).upper() for tag in tags if "cwe-" in str(tag).lower()), "—")
            level = result.get("level", "warning").upper()
            location = (result.get("locations") or [{}])[0].get("physicalLocation", {})
            artifact = location.get("artifactLocation", {}).get("uri", "—")
            line = location.get("region", {}).get("startLine")
            rows.append({"rule": rule_id, "cwe": cwe, "severity": SEVERITY.get(level, level),
                         "file": f"{artifact}:{line}" if line else artifact,
                         "state": "Abierto"})
    return rows


def markdown(rows: list[dict]) -> str:
    header = "| Regla | CWE | Severidad | Archivo | Estado |\n|---|---|---|---|---|"
    body = [f"| {r['rule']} | {r['cwe']} | {r['severity']} | {r['file']} | {r['state']} |" for r in rows]
    return "\n".join([header, *body])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("sarif", type=Path)
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = parser.parse_args()
    rows = read_findings(args.sarif)
    print(markdown(rows) if args.format == "markdown" else json.dumps(rows, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
