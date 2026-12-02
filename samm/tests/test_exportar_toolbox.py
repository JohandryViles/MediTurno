import zipfile

import exportar_toolbox
import pytest
from exportar_toolbox import (
    PLANTILLA_POR_DEFECTO,
    exportar,
    leer_celdas,
    leer_compartidas,
    rutas_hojas,
)
from samm_score import ENTRADA_POR_DEFECTO, calcular_escenario, cargar_evaluacion


@pytest.fixture(scope="module")
def evaluacion():
    return cargar_evaluacion(ENTRADA_POR_DEFECTO)


@pytest.fixture(scope="module")
def libro_exportado(tmp_path_factory, evaluacion):
    salida = tmp_path_factory.mktemp("toolbox") / "evaluacion.xlsx"
    resumen = exportar(evaluacion, PLANTILLA_POR_DEFECTO, salida)
    with zipfile.ZipFile(salida) as libro:
        assert libro.testzip() is None
        hojas = rutas_hojas(libro)
        compartidas = leer_compartidas(libro)
        celdas = {
            nombre: leer_celdas(libro.read(ruta), compartidas)
            for nombre, ruta in hojas.items()
        }
        partes = libro.namelist()
        workbook = libro.read("xl/workbook.xml").decode("utf-8")
        interview_xml = libro.read(hojas["Interview"]).decode("utf-8")
    return {
        "resumen": resumen,
        "celdas": celdas,
        "partes": partes,
        "workbook": workbook,
        "interview_xml": interview_xml,
    }


def test_escribe_datos_generales_y_respuestas_actuales(libro_exportado, evaluacion):
    interview = libro_exportado["celdas"]["Interview"]
    assert interview["D10"] == evaluacion["metadatos"]["organizacion"]
    assert interview["A18"] == "G-SM-A-1-1"
    assert interview["F18"] == "Yes, it covers general risks"  # 0.25
    assert (
        interview["I18"]
        == evaluacion["preguntas"]["G-SM-A-1-1"]["justificacion_actual"]
    )
    assert interview["J18"].startswith("=SUM(")  # las fórmulas siguen intactas


def test_escribe_las_fases_en_roadmap(libro_exportado):
    roadmap = libro_exportado["celdas"]["Roadmap"]
    assert roadmap["A18"] == "=Interview!A18"
    assert roadmap["J18"] == "Yes, it covers general risks"  # Fase 1 = 0.25
    assert (
        roadmap["N18"] == "Yes, it covers organization-specific risks"
    )  # Fase 2 = 0.5
    assert (
        roadmap["R18"] == "Yes, it covers organization-specific risks"
    )  # Objetivo = 0.5
    assert roadmap["R16"] == "Fase 3 (objetivo)"
    assert roadmap["V18"] == "=R18"  # la Fase 4 sigue copiando la Fase 3


def test_quita_el_vinculo_externo_roto_de_la_plantilla(libro_exportado):
    assert libro_exportado["resumen"]["vinculos_quitados"]
    assert not any(p.startswith("xl/externalLinks/") for p in libro_exportado["partes"])
    assert "[1]" not in libro_exportado["workbook"]
    assert "externalReferences" not in libro_exportado["workbook"]
    # Las listas desplegables siguen apuntando a los nombres del propio libro.
    assert (
        "<definedName name=\"G_SM_A_1_1\">'DV-Lists'!$M$2:$M$6</definedName>"
        in (libro_exportado["workbook"])
    )
    assert libro_exportado["interview_xml"].count("<dataValidation ") == 92


def test_los_textos_escritos_reproducen_los_puntajes(libro_exportado, evaluacion):
    """Convierte los textos de vuelta a números con las tablas de la propia Toolbox."""
    celdas = libro_exportado["celdas"]
    respuestas = celdas["imp-answers"]
    valor_de_texto = {}
    for referencia, codigo in respuestas.items():
        fila = referencia[1:]
        if referencia.startswith("A") and fila != "1":
            for texto, peso in zip("BCDE", "FGHI"):
                valor_de_texto[(codigo, respuestas[f"{texto}{fila}"])] = float(
                    respuestas[f"{peso}{fila}"]
                )
    conjunto = {
        celdas["imp-questions"][f"A{r[1:]}"]: celdas["imp-questions"][f"H{r[1:]}"]
        for r in celdas["imp-questions"]
        if r.startswith("A") and r != "A1"
    }
    interview = celdas["Interview"]
    leidas = {
        valor: valor_de_texto[(conjunto[valor], interview[f"F{referencia[1:]}"])]
        for referencia, valor in interview.items()
        if referencia.startswith("A") and valor in conjunto
    }
    assert calcular_escenario(leidas) == calcular_escenario(
        evaluacion["respuestas"]["actual"]
    )


def test_main_genera_el_archivo(tmp_path, capsys):
    salida = tmp_path / "toolbox.xlsx"
    assert exportar_toolbox.main(["--salida", str(salida)]) == 0
    assert zipfile.is_zipfile(salida)
    assert "90 respuestas escritas" in capsys.readouterr().out
