import csv
import json

import pytest
import samm_score
from samm_score import (
    ENTRADA_POR_DEFECTO,
    ErrorEvaluacion,
    calcular_escenario,
    calcular_puntajes,
    cargar_evaluacion,
    id_pregunta,
    ids_esperados,
)


def respuestas_en_cero():
    return {identificador: 0.0 for identificador in ids_esperados()}


def escribir_json(ruta, registros, metadatos=None):
    ruta.write_text(
        json.dumps({"metadatos": metadatos or {}, "respuestas": registros}),
        encoding="utf-8",
    )
    return ruta


def registros_base(valor_actual=0, valor_objetivo=1):
    return [
        {"id": identificador, "actual": valor_actual, "objetivo": valor_objetivo}
        for identificador in ids_esperados()
    ]


def test_el_modelo_tiene_90_preguntas():
    ids = ids_esperados()
    assert len(ids) == 90
    assert len(set(ids)) == 90
    assert len(samm_score.PRACTICAS) == 15
    assert len(samm_score.FUNCIONES) == 5


def test_formula_oficial_de_samm_v2():
    valores = respuestas_en_cero()
    # Stream A de Strategy & Metrics: 1 + 0.5 + 0.25 = 1.75; stream B: 0.25.
    valores[id_pregunta("G-SM", "A", 1)] = 1
    valores[id_pregunta("G-SM", "A", 2)] = 0.5
    valores[id_pregunta("G-SM", "A", 3)] = 0.25
    valores[id_pregunta("G-SM", "B", 1)] = 0.25

    resultado = calcular_escenario(valores)

    assert resultado["streams"]["G-SM-A"] == pytest.approx(1.75)
    assert resultado["streams"]["G-SM-B"] == pytest.approx(0.25)
    assert resultado["practicas"]["G-SM"] == pytest.approx(1.0)  # (1.75 + 0.25) / 2
    assert resultado["funciones"]["G"] == pytest.approx(1 / 3)  # (1 + 0 + 0) / 3
    assert resultado["global"] == pytest.approx(1 / 15)  # (1/3 + 0 + 0 + 0 + 0) / 5


def test_todas_las_respuestas_en_uno_dan_madurez_tres():
    resultado = calcular_escenario({i: 1.0 for i in ids_esperados()})
    assert set(resultado["practicas"].values()) == {3.0}
    assert resultado["global"] == pytest.approx(3.0)


def test_lee_csv_de_excel_con_punto_y_coma_y_coma_decimal(tmp_path):
    ruta = tmp_path / "respuestas.csv"
    with ruta.open("w", encoding="utf-8-sig", newline="") as archivo:
        escritor = csv.writer(archivo, delimiter=";")
        escritor.writerow(["id", "actual", "fase1", "objetivo", "justificacion_actual"])
        for identificador in ids_esperados():
            escritor.writerow(
                [identificador, "0,25", "0,5", "1", "texto; con separador"]
            )

    evaluacion = cargar_evaluacion(ruta)

    assert evaluacion["escenarios"] == ["actual", "fase1", "objetivo"]
    assert evaluacion["respuestas"]["actual"]["G-SM-A-1-1"] == 0.25
    assert evaluacion["respuestas"]["fase1"]["O-OM-B-3-1"] == 0.5
    assert (
        evaluacion["preguntas"]["G-SM-A-1-1"]["justificacion_actual"]
        == "texto; con separador"
    )


def test_json_y_csv_dan_el_mismo_resultado(tmp_path):
    datos = json.loads(ENTRADA_POR_DEFECTO.read_text(encoding="utf-8"))
    columnas = ["id", "actual", "fase1", "fase2", "objetivo"]
    ruta_csv = tmp_path / "respuestas.csv"
    with ruta_csv.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas, extrasaction="ignore")
        escritor.writeheader()
        escritor.writerows(datos["respuestas"])

    desde_json = calcular_puntajes(cargar_evaluacion(ENTRADA_POR_DEFECTO))
    desde_csv = calcular_puntajes(cargar_evaluacion(ruta_csv))

    assert [p["puntajes"] for p in desde_json["practicas"]] == [
        p["puntajes"] for p in desde_csv["practicas"]
    ]
    assert desde_json["global"] == desde_csv["global"]


def test_acepta_id_corto_sin_numero_de_pregunta(tmp_path):
    registros = registros_base()
    registros[0]["id"] = "g-sm-a-1"
    evaluacion = cargar_evaluacion(escribir_json(tmp_path / "e.json", registros))
    assert "G-SM-A-1-1" in evaluacion["respuestas"]["actual"]


@pytest.mark.parametrize("valor", [0.3, 2, -1, "sí"])
def test_rechaza_valores_que_no_son_de_samm(tmp_path, valor):
    registros = registros_base()
    registros[5]["actual"] = valor
    with pytest.raises(ErrorEvaluacion, match="G-SM-B-3-1"):
        cargar_evaluacion(escribir_json(tmp_path / "e.json", registros))


def test_rechaza_evaluacion_incompleta(tmp_path):
    registros = registros_base()[:-1]
    with pytest.raises(ErrorEvaluacion, match="O-OM-B-3-1"):
        cargar_evaluacion(escribir_json(tmp_path / "e.json", registros))


def test_rechaza_preguntas_duplicadas(tmp_path):
    registros = registros_base() + [{"id": "G-SM-A-1-1", "actual": 0, "objetivo": 0}]
    with pytest.raises(ErrorEvaluacion, match="duplicada"):
        cargar_evaluacion(escribir_json(tmp_path / "e.json", registros))


def test_rechaza_id_desconocido(tmp_path):
    registros = registros_base()
    registros[0]["id"] = "G-XX-A-1-1"
    with pytest.raises(ErrorEvaluacion, match="desconocida"):
        cargar_evaluacion(escribir_json(tmp_path / "e.json", registros))


def test_fase_vacia_conserva_el_valor_de_la_fase_anterior(tmp_path):
    registros = [{**r, "fase1": 0.5, "fase2": ""} for r in registros_base()]
    evaluacion = cargar_evaluacion(escribir_json(tmp_path / "e.json", registros))
    assert evaluacion["respuestas"]["fase2"]["G-SM-A-1-1"] == 0.5


def test_main_genera_json_csv_radar_y_markdown(tmp_path):
    salida = tmp_path / "salida"
    codigo = samm_score.main(["--salida", str(salida), "--markdown"])

    assert codigo == 0
    puntajes = json.loads((salida / "puntajes_samm.json").read_text(encoding="utf-8"))
    assert puntajes["escenarios"] == ["actual", "fase1", "fase2", "objetivo"]
    with (salida / "puntajes_samm.csv").open(encoding="utf-8") as archivo:
        filas = list(csv.DictReader(archivo))
    assert len(filas) == 1 + 5 + 15 + 30  # global, funciones, prácticas y streams
    assert (salida / "radar_samm.png").read_bytes().startswith(b"\x89PNG")
    reporte = (salida / "reporte_samm.md").read_text(encoding="utf-8")
    assert "G-SM-A-1-1" in reporte and "★" in reporte


def test_main_devuelve_error_con_datos_invalidos(tmp_path, capsys):
    ruta = escribir_json(tmp_path / "e.json", registros_base()[:10])
    assert samm_score.main(["--entrada", str(ruta), "--salida", str(tmp_path)]) == 2
    assert "Faltan 80" in capsys.readouterr().err


# --- Coherencia de la evaluación de MediTurno -------------------------------


@pytest.fixture(scope="module")
def evaluacion_mediturno():
    return cargar_evaluacion(ENTRADA_POR_DEFECTO)


def test_las_fases_nunca_retroceden(evaluacion_mediturno):
    respuestas = evaluacion_mediturno["respuestas"]
    escenarios = evaluacion_mediturno["escenarios"]
    for identificador in ids_esperados():
        valores = [respuestas[e][identificador] for e in escenarios]
        assert valores == sorted(valores), f"{identificador} retrocede: {valores}"


def test_cada_respuesta_esta_justificada(evaluacion_mediturno):
    for identificador, info in evaluacion_mediturno["preguntas"].items():
        assert info.get("justificacion_actual"), (
            f"{identificador} sin justificación actual"
        )
        assert info.get("justificacion_objetivo"), (
            f"{identificador} sin justificación objetivo"
        )
        assert info.get("pregunta"), (
            f"{identificador} sin el texto oficial de la pregunta"
        )


def test_se_priorizan_entre_4_y_5_practicas_y_son_las_que_mas_suben(
    evaluacion_mediturno,
):
    resultado = calcular_puntajes(evaluacion_mediturno)
    priorizadas = [p for p in resultado["practicas"] if p["priorizada"]]
    assert 4 <= len(priorizadas) <= 5
    brecha_minima_priorizada = min(p["brecha"] for p in priorizadas)
    otras = [p["brecha"] for p in resultado["practicas"] if not p["priorizada"]]
    assert brecha_minima_priorizada > max(otras)
