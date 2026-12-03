import json
import subprocess
import sys
from pathlib import Path

import yaml

from training.quiz.app import mejora, registrar
from training.recomendar import generar

ROOT = Path(__file__).resolve().parents[2]


def test_banco():
    preguntas = json.loads((ROOT / "training/quiz/preguntas.json").read_text(encoding="utf-8"))
    assert len(preguntas) >= 20
    assert len({p["id"] for p in preguntas}) == len(preguntas)
    assert all(0 <= p["correcta"] < len(p["opciones"]) for p in preguntas)


def test_mejora_usa_parejas_y_ultimo_intento(tmp_path):
    ruta = tmp_path / "resultados.csv"
    registrar(ruta, "a", "previo", 2, 4)
    registrar(ruta, "a", "posterior", 3, 4)
    registrar(ruta, "a", "posterior", 4, 4)
    registrar(ruta, "b", "previo", 1, 4)
    assert mejora(ruta) == (50, 1)


def test_mejora_no_combina_posterior_antiguo_con_nuevo_previo(tmp_path):
    ruta = tmp_path / "resultados.csv"
    registrar(ruta, "a", "posterior", 4, 4)
    registrar(ruta, "a", "previo", 2, 4)
    assert mejora(ruta) == (None, 0)
    registrar(ruta, "a", "posterior", 4, 4)
    registrar(ruta, "a", "previo", 3, 4)
    assert mejora(ruta) == (None, 0)
    registrar(ruta, "a", "posterior", 4, 4)
    assert mejora(ruta) == (25, 1)


def test_recomendador_cwe_regla_desconocido_y_empate():
    mapping = {"reglas": {"r1": {"modulo": "z", "titulo": "Z"}}, "cwes": {"CWE-89": {"modulo": "a", "titulo": "SQL"}}}
    sarif = {"runs": [{"tool": {"driver": {"rules": [{"id": "r2", "properties": {"tags": ["CWE-89: SQL"]}}]}}, "results": [{"ruleId": "r1"}, {"ruleId": "r2"}, {"ruleId": "sin-mapeo"}]}]}
    texto = generar(sarif, mapping)
    assert "Hallazgos analizados: 3" in texto
    assert "1. SQL" in texto and "2. Z" in texto
    assert "`sin-mapeo`: 1" in texto


def test_sin_hallazgos():
    assert "No se encontraron hallazgos" in generar({"runs": []}, {})


def test_mapping_cubre_reglas_del_pipeline_y_cwes():
    mapping = yaml.safe_load((ROOT / "training/mapping.yml").read_text(encoding="utf-8"))
    sarif = {"runs": [{"results": [
        {"ruleId": "mediturno.md5-password"},
        {"ruleId": "otra.ssrf", "properties": {"cwe": "CWE-918"}},
        {"ruleId": "otra.log", "properties": {"cwe": "CWE-532"}},
    ]}]}
    texto = generar(sarif, mapping)
    assert "`passwords`" in texto
    assert "`ssrf`" in texto
    assert "`logs`" in texto
    assert "Reglas sin correspondencia" not in texto


def test_sarif_invalido(tmp_path):
    ruta = tmp_path / "invalido.sarif"
    ruta.write_text("no es json", encoding="utf-8")
    proceso = subprocess.run([sys.executable, str(ROOT / "training/recomendar.py"), str(ruta)], capture_output=True, text=True)
    assert proceso.returncode == 1
    assert "Error:" in proceso.stderr


def test_mapping_cubre_ids_observados_en_sarif_de_alejo():
    mapping = yaml.safe_load((ROOT / "training/mapping.yml").read_text(encoding="utf-8"))
    sarif = {"runs": [{"results": [
        {"ruleId": "semgrep-rules.mediturno.md5-password"},
        {"ruleId": "semgrep-rules.mediturno.sqlite-fstring-query"},
        {"ruleId": "python.flask.security.injection.tainted-sql-string.tainted-sql-string"},
    ]}]}
    texto = generar(sarif, mapping)
    assert "`passwords`): 1" in texto
    assert "`sql`): 2" in texto
    assert "Reglas sin correspondencia" not in texto
