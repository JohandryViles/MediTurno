import csv
import json
import re
from datetime import UTC, datetime, timedelta
from itertools import pairwise

import kpis
import pytest
from kpis import (
    ClienteGitHub,
    ErrorAPI,
    Periodo,
    alertas_abiertas_en,
    calcular_builds,
    calcular_hallazgos_kloc,
    calcular_mttr,
    calcular_prs_escaneados,
    construir_resultado,
    generar_markdown,
    motivo_bloqueo,
    periodos_semanales,
    pr_escaneado,
    recolectar,
    sparkline,
)

HASTA = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)
PATRON = re.compile(kpis.PATRON_QUALITY_GATE_POR_DEFECTO)


def iso(dias_antes: float) -> str:
    return (HASTA - timedelta(days=dias_antes)).isoformat().replace("+00:00", "Z")


def pr(numero, dias_antes, sha="", rama=""):
    return {
        "number": numero,
        "created_at": iso(dias_antes),
        "head": {"sha": sha, "ref": rama},
    }


def ejecucion(
    id_,
    dias_antes,
    conclusion="success",
    prs=(),
    sha="",
    rama="",
    evento="pull_request",
):
    return {
        "id": id_,
        "created_at": iso(dias_antes),
        "status": "completed",
        "conclusion": conclusion,
        "event": evento,
        "head_sha": sha,
        "head_branch": rama,
        "pull_requests": [{"number": n} for n in prs],
    }


def alerta(creada, estado="open", cerrada=None, severidad="high"):
    datos = {
        "created_at": iso(creada),
        "state": estado,
        "rule": {"security_severity_level": severidad},
    }
    if estado == "fixed":
        datos["fixed_at"] = iso(cerrada)
    if estado == "dismissed":
        datos["dismissed_at"] = iso(cerrada)
    return datos


class ContadorFijo:
    """Sustituto de ContadorLineas que no usa git ni el disco."""

    usa_git = False
    aviso = None

    def __init__(self, lineas=2000):
        self.lineas = lineas

    def lineas_en(self, momento):
        return self.lineas


# --- Periodos -----------------------------------------------------------------


def test_periodos_semanales_son_contiguos_y_terminan_en_hasta():
    semanas = periodos_semanales(HASTA, 4)
    assert len(semanas) == 4
    assert semanas[-1].fin == HASTA
    assert semanas[0].inicio == HASTA - timedelta(weeks=4)
    for anterior, siguiente in pairwise(semanas):
        assert anterior.fin == siguiente.inicio


def test_periodo_es_semiabierto():
    periodo = Periodo(HASTA - timedelta(days=7), HASTA)
    assert periodo.contiene(HASTA)
    assert not periodo.contiene(HASTA - timedelta(days=7))


# --- PRs escaneados -----------------------------------------------------------


def test_pr_escaneado_por_numero_commit_o_rama():
    assert pr_escaneado(pr(1, 3), [ejecucion(10, 3, prs=[1])])
    assert pr_escaneado(
        pr(2, 3, sha="abc"), [ejecucion(11, 3, sha="abc", evento="push")]
    )
    assert pr_escaneado(
        pr(3, 3, rama="feature/x"), [ejecucion(12, 3, rama="feature/x")]
    )


def test_ejecucion_cancelada_o_de_otra_rama_no_cuenta_como_escaneo():
    assert not pr_escaneado(
        pr(1, 3), [ejecucion(10, 3, conclusion="cancelled", prs=[1])]
    )
    assert not pr_escaneado(pr(1, 3, rama="a"), [ejecucion(10, 3, rama="b")])
    # Un push a una rama no es un PR, aunque la rama coincida.
    assert not pr_escaneado(
        pr(1, 3, rama="a"), [ejecucion(10, 3, rama="a", evento="push")]
    )


def test_ejecucion_fallida_si_cuenta_como_escaneo():
    assert pr_escaneado(pr(1, 3), [ejecucion(10, 3, conclusion="failure", prs=[1])])


def test_porcentaje_de_prs_escaneados_del_periodo():
    prs = [pr(1, 2), pr(2, 3), pr(3, 4), pr(4, 5), pr(5, 30)]  # el #5 queda fuera
    ejecuciones = [
        ejecucion(10, 2, prs=[1]),
        ejecucion(11, 3, prs=[2]),
        ejecucion(12, 4, prs=[3]),
    ]
    resultado = calcular_prs_escaneados(
        prs, ejecuciones, Periodo(HASTA - timedelta(days=7), HASTA)
    )
    assert resultado["prs_total"] == 4
    assert resultado["prs_escaneados"] == 3
    assert resultado["pct_prs_escaneados"] == 75.0
    assert resultado["prs_no_escaneados"] == [4]


def test_sin_prs_el_porcentaje_queda_sin_datos():
    resultado = calcular_prs_escaneados(
        [], [], Periodo(HASTA - timedelta(days=7), HASTA)
    )
    assert resultado["pct_prs_escaneados"] is None


# --- MTTR y hallazgos -----------------------------------------------------------


def test_mttr_promedia_solo_alertas_corregidas_en_el_periodo():
    alertas = [
        alerta(10, "fixed", cerrada=6),  # 4 días = 96 h, corregida dentro
        alerta(5, "fixed", cerrada=3),  # 2 días = 48 h, corregida dentro
        alerta(20, "fixed", cerrada=15),  # corregida fuera del periodo
        alerta(5, "dismissed", cerrada=1),  # descartada: no es corrección
        alerta(2),  # sigue abierta
    ]
    resultado = calcular_mttr(alertas, Periodo(HASTA - timedelta(days=7), HASTA))
    assert resultado == {"alertas_corregidas": 2, "mttr_horas": 72.0}


def test_mttr_sin_correcciones_queda_sin_datos():
    resultado = calcular_mttr([alerta(2)], Periodo(HASTA - timedelta(days=7), HASTA))
    assert resultado == {"alertas_corregidas": 0, "mttr_horas": None}


def test_alertas_abiertas_en_un_momento_dado():
    alertas = [
        alerta(10),  # abierta
        alerta(10, "fixed", cerrada=8),  # cerrada antes del momento
        alerta(10, "fixed", cerrada=2),  # todavía abierta en el momento
        alerta(1),  # creada después del momento
    ]
    assert len(alertas_abiertas_en(alertas, HASTA - timedelta(days=5))) == 2


def test_hallazgos_por_kloc():
    resultado = calcular_hallazgos_kloc([alerta(3), alerta(2), alerta(1)], HASTA, 1500)
    assert resultado == {
        "hallazgos_abiertos": 3,
        "kloc": 1.5,
        "hallazgos_por_kloc": 2.0,
    }
    assert calcular_hallazgos_kloc([alerta(1)], HASTA, 0)["hallazgos_por_kloc"] is None


# --- Builds bloqueados -----------------------------------------------------------


def test_motivo_bloqueo_detecta_el_paso_del_quality_gate():
    trabajos = [
        {"name": "pruebas", "conclusion": "success", "steps": []},
        {
            "name": "analisis",
            "conclusion": "failure",
            "steps": [
                {"name": "Instalar", "conclusion": "success"},
                {"name": "Semgrep (quality gate)", "conclusion": "failure"},
            ],
        },
    ]
    assert motivo_bloqueo(trabajos, PATRON) == "analisis / Semgrep (quality gate)"


def test_fallo_ajeno_al_quality_gate_no_cuenta_como_bloqueo():
    trabajos = [
        {
            "name": "lint",
            "conclusion": "failure",
            "steps": [{"name": "Ruff", "conclusion": "failure"}],
        }
    ]
    assert motivo_bloqueo(trabajos, PATRON) is None
    # Sin patrón, cualquier job fallido bloquea.
    assert motivo_bloqueo(trabajos, None) == "lint"


def test_porcentaje_de_builds_bloqueados():
    ejecuciones = [
        ejecucion(1, 1),
        ejecucion(2, 2, conclusion="failure"),
        ejecucion(3, 3, conclusion="failure"),
        ejecucion(4, 4, conclusion="cancelled"),  # no cuenta como build completo
        ejecucion(5, 30),  # fuera del periodo
    ]
    resultado = calcular_builds(
        ejecuciones, {2: "semgrep"}, Periodo(HASTA - timedelta(days=7), HASTA)
    )
    assert resultado == {
        "builds_total": 3,
        "builds_bloqueados": 1,
        "pct_builds_bloqueados": 33.33,
    }


# --- Cliente de la API ------------------------------------------------------------


class RespuestaFalsa:
    def __init__(self, datos, estado=200, siguiente=None):
        self._datos = datos
        self.status_code = estado
        self.text = json.dumps(datos)
        self.links = {"next": {"url": siguiente}} if siguiente else {}

    def json(self):
        return self._datos


class SesionFalsa:
    def __init__(self, respuestas):
        self.respuestas = respuestas
        self.headers = {}
        self.llamadas = []

    def get(self, url, params=None, timeout=None):
        assert timeout, "toda llamada a la API debe tener timeout"
        self.llamadas.append((url, params))
        return self.respuestas[url]


def test_paginar_sigue_la_cabecera_link():
    base = "https://api.github.com/repos/org/repo"
    sesion = SesionFalsa(
        {
            f"{base}/pulls": RespuestaFalsa(
                [{"n": 1}, {"n": 2}], siguiente=f"{base}/pulls?page=2"
            ),
            f"{base}/pulls?page=2": RespuestaFalsa([{"n": 3}]),
        }
    )
    cliente = ClienteGitHub("org/repo", "token", sesion=sesion)
    assert [e["n"] for e in cliente.paginar("pulls")] == [1, 2, 3]
    assert sesion.headers["Authorization"] == "Bearer token"
    assert sesion.llamadas[1][1] is None  # la página siguiente ya trae sus parámetros


def test_pull_requests_se_detiene_al_salir_del_periodo():
    base = "https://api.github.com/repos/org/repo"
    sesion = SesionFalsa(
        {f"{base}/pulls": RespuestaFalsa([pr(1, 1), pr(2, 5), pr(3, 40)])}
    )
    cliente = ClienteGitHub("org/repo", None, sesion=sesion)
    numeros = [p["number"] for p in cliente.pull_requests(HASTA - timedelta(days=28))]
    assert numeros == [1, 2]


def test_error_http_se_convierte_en_error_api():
    base = "https://api.github.com/repos/org/repo"
    sesion = SesionFalsa(
        {
            f"{base}/code-scanning/alerts": RespuestaFalsa(
                {"message": "no analysis found"}, 404
            )
        }
    )
    with pytest.raises(ErrorAPI) as error:
        ClienteGitHub("org/repo", None, sesion=sesion).alertas()
    assert error.value.estado == 404


class ClienteFalso:
    """Cliente con datos fijos; ``fallas`` simula errores de la API por recurso."""

    def __init__(self, prs=(), ejecuciones=(), trabajos=None, alertas=(), fallas=None):
        self._prs = list(prs)
        self._ejecuciones = list(ejecuciones)
        self._trabajos = trabajos or {}
        self._alertas = list(alertas)
        self.fallas = fallas or {}

    def _quizas_fallar(self, recurso):
        if recurso in self.fallas:
            raise self.fallas[recurso]

    def pull_requests(self, desde):
        self._quizas_fallar("prs")
        return self._prs

    def ejecuciones(self, workflow, desde):
        self._quizas_fallar("ejecuciones")
        return self._ejecuciones

    def trabajos(self, id_ejecucion):
        return self._trabajos.get(id_ejecucion, [])

    def alertas(self, herramienta=None):
        self._quizas_fallar("alertas")
        return self._alertas


def test_recolectar_sin_workflow_cuenta_los_prs_como_no_escaneados():
    cliente = ClienteFalso(
        prs=[pr(1, 2)],
        fallas={
            "ejecuciones": ErrorAPI(404, "Not Found"),
            "alertas": ErrorAPI(404, "no analysis found"),
        },
    )
    datos = recolectar(
        cliente, "ci.yml", HASTA - timedelta(weeks=1), HASTA, None, PATRON
    )
    assert datos["ejecuciones"] == []
    assert datos["alertas"] is None
    assert any("ci.yml" in aviso for aviso in datos["avisos"])
    assert any("SARIF" in aviso for aviso in datos["avisos"])

    resultado = construir_resultado(
        datos, ContadorFijo(), "org/repo", "ci.yml", HASTA, 1
    )
    assert resultado["kpis"]["pct_prs_escaneados"]["valor"] == 0.0
    assert resultado["kpis"]["pct_prs_escaneados"]["cumple"] is False
    assert resultado["kpis"]["mttr_horas"]["valor"] is None
    assert resultado["kpis"]["pct_builds_bloqueados"]["cumple"] is None


def datos_completos():
    trabajos_fallidos = {
        21: [
            {
                "name": "seguridad",
                "conclusion": "failure",
                "steps": [{"name": "Semgrep", "conclusion": "failure"}],
            }
        ],
        22: [{"name": "pruebas", "conclusion": "failure", "steps": []}],
    }
    cliente = ClienteFalso(
        prs=[pr(1, 1), pr(2, 2), pr(3, 9), pr(4, 10)],
        ejecuciones=[
            ejecucion(20, 1, prs=[1]),
            ejecucion(21, 2, conclusion="failure", prs=[2]),
            ejecucion(22, 9, conclusion="failure", prs=[3]),
            ejecucion(23, 10, prs=[4]),
        ],
        trabajos=trabajos_fallidos,
        alertas=[
            alerta(12, "fixed", cerrada=9),
            alerta(5),
            alerta(3, severidad="medium"),
        ],
    )
    return recolectar(
        cliente, "ci.yml", HASTA - timedelta(weeks=2), HASTA, None, PATRON
    )


def test_resultado_completo_con_evolucion_semanal():
    datos = datos_completos()
    assert datos["bloqueos"] == {21: "seguridad"}

    resultado = construir_resultado(
        datos, ContadorFijo(2000), "org/repo", "ci.yml", HASTA, 2
    )
    kpis_ = resultado["kpis"]
    assert kpis_["pct_prs_escaneados"]["valor"] == 100.0
    assert kpis_["mttr_horas"]["valor"] == 72.0
    assert kpis_["hallazgos_por_kloc"]["valor"] == 1.0  # 2 abiertas / 2 KLOC
    assert kpis_["pct_builds_bloqueados"]["valor"] == 25.0
    assert kpis_["pct_builds_bloqueados"]["cumple"] is False
    assert [s["hallazgos_abiertos"] for s in resultado["evolucion_semanal"]] == [0, 2]
    assert resultado["detalle"]["hallazgos_abiertos_por_severidad"] == {
        "high": 1,
        "medium": 1,
    }


def test_markdown_muestra_metas_estado_y_evolucion():
    datos = datos_completos()
    resultado = construir_resultado(
        datos, ContadorFijo(2000), "org/repo", "ci.yml", HASTA, 2
    )
    markdown = generar_markdown(resultado)
    assert "## KPIs de seguridad: org/repo" in markdown
    assert "✅ Cumple" in markdown and "⚠️ No cumple" in markdown
    assert "### Evolución semanal" in markdown
    assert markdown.count("| 2026-") == 2  # una fila por semana
    assert "3.0 días" in markdown


def test_sparkline():
    assert sparkline([0, 50, 100]) == "▁▅█"
    assert sparkline([None, 3, 3]) == "·▄▄"
    assert sparkline([None, None]) == "sin datos"


def test_main_exporta_json_csv_y_markdown(tmp_path, monkeypatch):
    datos = datos_completos()
    monkeypatch.setattr(kpis, "recolectar", lambda *args, **kwargs: datos)
    monkeypatch.setattr(
        kpis, "ContadorLineas", lambda raiz, extensiones: ContadorFijo(2000)
    )
    monkeypatch.setenv("GITHUB_TOKEN", "token-de-prueba")

    codigo = kpis.main(
        [
            "--repo",
            "org/repo",
            "--semanas",
            "2",
            "--hasta",
            HASTA.isoformat(),
            "--salida",
            str(tmp_path),
            "--markdown",
        ]
    )

    assert codigo == 0
    resultado = json.loads((tmp_path / "kpis.json").read_text(encoding="utf-8"))
    assert set(resultado["kpis"]) == set(kpis.INDICADORES)
    with (tmp_path / "kpis.csv").open(encoding="utf-8") as archivo:
        filas = list(csv.DictReader(archivo))
    assert [f["periodo"] for f in filas] == ["semana 1", "semana 2", "total"]
    assert filas[-1]["pct_builds_bloqueados"] == "25.0"
    assert (tmp_path / "kpis.md").read_text(encoding="utf-8").startswith("## KPIs")


def test_main_exige_repositorio(monkeypatch, capsys):
    monkeypatch.delenv("GITHUB_REPOSITORY", raising=False)
    assert kpis.main([]) == 1
    assert "GITHUB_REPOSITORY" in capsys.readouterr().err


def test_contador_de_lineas_del_directorio(tmp_path):
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "rutas.py").write_text(
        "import x\n\n\ndef f():\n    return 1\n", encoding="utf-8"
    )
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "lib.py").write_text("x = 1\n" * 50, encoding="utf-8")
    (tmp_path / "notas.txt").write_text("no es código\n", encoding="utf-8")
    contador = kpis.ContadorLineas(tmp_path)
    assert contador.lineas_directorio() == 3
