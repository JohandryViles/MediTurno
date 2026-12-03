"""Genera recomendaciones a partir de resultados SARIF de Semgrep."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

import yaml


def cwes(obj):
    """Extrae CWEs de los metadatos, incluso etiquetas y taxonomías SARIF."""
    encontrados = set()
    if isinstance(obj, dict):
        for valor in obj.values():
            encontrados.update(cwes(valor))
    elif isinstance(obj, list):
        for valor in obj:
            encontrados.update(cwes(valor))
    elif isinstance(obj, str):
        encontrados.update(x.upper() for x in re.findall(r"CWE-\d+", obj, re.I))
    return encontrados


def generar(sarif, mapping):
    conteo = Counter()
    modulos = {}
    desconocidos = Counter()
    total = 0
    for run in sarif.get("runs", []):
        reglas = run.get("tool", {}).get("driver", {}).get("rules", [])
        por_id = {r.get("id"): r for r in reglas}
        for resultado in run.get("results", []):
            total += 1
            rule_id = resultado.get("ruleId")
            indice = resultado.get("ruleIndex")
            regla = por_id.get(rule_id, {})
            if not regla and isinstance(indice, int) and 0 <= indice < len(reglas):
                regla = reglas[indice]
                rule_id = rule_id or regla.get("id")
            rule_id = rule_id or "regla desconocida"
            candidatos = sorted(cwes(regla) | cwes(resultado.get("properties", {})))
            config = mapping.get("reglas", {}).get(rule_id)
            if not config:
                config = next((mapping.get("cwes", {}).get(cwe) for cwe in candidatos
                               if mapping.get("cwes", {}).get(cwe)), None)
            if config:
                clave = config["modulo"]
                conteo[clave] += 1
                modulos[clave] = config["titulo"]
            else:
                desconocidos[rule_id] += 1
    lineas = ["## Recomendaciones de capacitación", "", f"Hallazgos analizados: {total}.", ""]
    if conteo:
        lineas += ["### Módulos recomendados", "", "Actividades: `training/modulos.md`.", ""]
        for clave, n in sorted(conteo.items(), key=lambda item: (-item[1], item[0])):
            lineas.append(f"- **{modulos[clave]}** (`{clave}`): {n} hallazgo(s).")
        lineas += ["", "### Top 3 para el calendario", ""]
        for i, (clave, n) in enumerate(sorted(conteo.items(), key=lambda item: (-item[1], item[0]))[:3], 1):
            lineas.append(f"{i}. {modulos[clave]} — {n} hallazgo(s).")
    elif not total:
        lineas.append("No se encontraron hallazgos; no hay prioridades basadas en este análisis.")
    else:
        lineas.append("No hay módulos asociados a los hallazgos; actualiza el mapeo.")
    if desconocidos:
        lineas += ["", "### Reglas sin correspondencia", ""]
        for regla, n in sorted(desconocidos.items()):
            lineas.append(f"- `{regla}`: {n} hallazgo(s).")
    return "\n".join(lineas) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sarif", type=Path)
    parser.add_argument("--mapping", type=Path, default=Path(__file__).with_name("mapping.yml"))
    parser.add_argument("--salida", type=Path, help="Markdown de salida; por defecto stdout")
    args = parser.parse_args()
    try:
        sarif = json.loads(args.sarif.read_text(encoding="utf-8"))
        mapping = yaml.safe_load(args.mapping.read_text(encoding="utf-8"))
        if not isinstance(sarif, dict) or not isinstance(sarif.get("runs"), list):
            raise ValueError("SARIF debe contener una lista runs")
        if not isinstance(mapping, dict) or not all(isinstance(mapping.get(k, {}), dict) for k in ("reglas", "cwes")):
            raise ValueError("mapping debe contener mapas reglas y cwes")
        salida = generar(sarif, mapping)
        if args.salida:
            args.salida.parent.mkdir(parents=True, exist_ok=True)
            args.salida.write_text(salida, encoding="utf-8")
        else:
            print(salida, end="")
    except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
