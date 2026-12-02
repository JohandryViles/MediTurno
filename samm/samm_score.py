"""Calculadora OWASP SAMM v2 para MediTurno.

Lee las respuestas de una evaluación SAMM (JSON o CSV), calcula el puntaje por
stream, por práctica y por función de negocio, y genera:

- ``puntajes_samm.json`` y ``puntajes_samm.csv`` con todos los puntajes.
- ``radar_samm.png``: gráfico radar del estado actual frente al objetivo.
- ``reporte_samm.md`` (opcional, con ``--markdown``): tablas y justificaciones.

Fórmula de puntuación de SAMM v2 (la misma de la SAMM Toolbox oficial):

- Cada respuesta vale 0, 0.25, 0.5 o 1.
- Stream = suma de sus respuestas de los niveles 1, 2 y 3 (de 0 a 3).
- Práctica = promedio de sus streams A y B (de 0 a 3).
- Función de negocio = promedio de sus tres prácticas (de 0 a 3).
- Puntaje global = promedio de las cinco funciones de negocio.

Uso:
    python samm/samm_score.py
    python samm/samm_score.py --entrada respuestas.csv --salida salida/ --markdown
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from statistics import mean

DIRECTORIO_SAMM = Path(__file__).resolve().parent
ENTRADA_POR_DEFECTO = DIRECTORIO_SAMM / "datos" / "evaluacion_mediturno.json"
SALIDA_POR_DEFECTO = DIRECTORIO_SAMM / "salida"

VALORES_VALIDOS = (0.0, 0.25, 0.5, 1.0)
NIVELES = (1, 2, 3)
ESCENARIOS_OBLIGATORIOS = ("actual", "objetivo")
ETIQUETAS_ESCENARIO = {"actual": "Actual", "objetivo": "Objetivo"}

# Funciones de negocio de SAMM v2: código -> (nombre oficial, nombre en español).
FUNCIONES = {
    "G": ("Governance", "Gobernanza"),
    "D": ("Design", "Diseño"),
    "I": ("Implementation", "Implementación"),
    "V": ("Verification", "Verificación"),
    "O": ("Operations", "Operaciones"),
}

# Prácticas de SAMM v2, en el orden oficial. Cada una tiene dos streams (A y B).
# código -> (nombre oficial, nombre en español, (stream A, stream A en español),
#            (stream B, stream B en español))
PRACTICAS = {
    "G-SM": (
        "Strategy & Metrics",
        "Estrategia y métricas",
        ("Create and Promote", "Crear y promover"),
        ("Measure and Improve", "Medir y mejorar"),
    ),
    "G-PC": (
        "Policy & Compliance",
        "Políticas y cumplimiento",
        ("Policy and Standards", "Políticas y estándares"),
        ("Compliance Management", "Gestión del cumplimiento"),
    ),
    "G-EG": (
        "Education & Guidance",
        "Educación y orientación",
        ("Training and Awareness", "Formación y concienciación"),
        ("Organization and Culture", "Organización y cultura"),
    ),
    "D-TA": (
        "Threat Assessment",
        "Evaluación de amenazas",
        ("Application Risk Profile", "Perfil de riesgo de la aplicación"),
        ("Threat Modeling", "Modelado de amenazas"),
    ),
    "D-SR": (
        "Security Requirements",
        "Requisitos de seguridad",
        ("Software Requirements", "Requisitos del software"),
        ("Supplier Security", "Seguridad de proveedores"),
    ),
    "D-SA": (
        "Secure Architecture",
        "Arquitectura segura",
        ("Architecture Design", "Diseño de la arquitectura"),
        ("Technology Management", "Gestión de tecnologías"),
    ),
    "I-SB": (
        "Secure Build",
        "Construcción segura",
        ("Build Process", "Proceso de build"),
        ("Software Dependencies", "Dependencias de software"),
    ),
    "I-SD": (
        "Secure Deployment",
        "Despliegue seguro",
        ("Deployment Process", "Proceso de despliegue"),
        ("Secret Management", "Gestión de secretos"),
    ),
    "I-DM": (
        "Defect Management",
        "Gestión de defectos",
        ("Defect Tracking", "Seguimiento de defectos"),
        ("Metrics and Feedback", "Métricas y retroalimentación"),
    ),
    "V-AA": (
        "Architecture Assessment",
        "Evaluación de la arquitectura",
        ("Architecture Validation", "Validación de la arquitectura"),
        ("Architecture Mitigation", "Mitigación en la arquitectura"),
    ),
    "V-RT": (
        "Requirements-driven Testing",
        "Pruebas guiadas por requisitos",
        ("Control Verification", "Verificación de controles"),
        ("Misuse/Abuse Testing", "Pruebas de abuso"),
    ),
    "V-ST": (
        "Security Testing",
        "Pruebas de seguridad",
        ("Scalable Baseline", "Línea base escalable"),
        ("Deep Understanding", "Comprensión profunda"),
    ),
    "O-IM": (
        "Incident Management",
        "Gestión de incidentes",
        ("Incident Detection", "Detección de incidentes"),
        ("Incident Response", "Respuesta a incidentes"),
    ),
    "O-EM": (
        "Environment Management",
        "Gestión del entorno",
        ("Configuration Hardening", "Endurecimiento de la configuración"),
        ("Patching and Updating", "Parches y actualizaciones"),
    ),
    "O-OM": (
        "Operational Management",
        "Gestión operativa",
        ("Data Protection", "Protección de datos"),
        ("System Decommissioning / Legacy Management", "Retiro de sistemas y legado"),
    ),
}

# Acepta "G-SM-A-1-1" (formato de la Toolbox) o "G-SM-A-1".
PATRON_ID = re.compile(r"^([GDIVO])-([A-Z]{2})-([AB])-([123])(?:-(\d+))?$")
PATRON_FASE = re.compile(r"^fase\d+$")


class ErrorEvaluacion(ValueError):
    """Los datos de la evaluación no cumplen el formato esperado."""


def id_pregunta(practica: str, stream: str, nivel: int) -> str:
    """Devuelve el identificador de pregunta con el formato de la Toolbox."""
    return f"{practica}-{stream}-{nivel}-1"


def ids_esperados() -> list[str]:
    """Las 90 preguntas del modelo: 15 prácticas x 2 streams x 3 niveles."""
    return [
        id_pregunta(practica, stream, nivel)
        for practica in PRACTICAS
        for stream in "AB"
        for nivel in NIVELES
    ]


def normalizar_id(valor: str) -> str:
    """Valida un identificador y lo devuelve con el formato de la Toolbox."""
    texto = str(valor).strip().upper()
    coincidencia = PATRON_ID.match(texto)
    if not coincidencia:
        raise ErrorEvaluacion(
            f"Identificador inválido: '{valor}'. Formato esperado: G-SM-A-1-1."
        )
    funcion, sigla, stream, nivel, orden = coincidencia.groups()
    practica = f"{funcion}-{sigla}"
    if practica not in PRACTICAS:
        raise ErrorEvaluacion(f"Práctica desconocida en '{valor}': {practica}.")
    if orden not in (None, "1"):
        raise ErrorEvaluacion(
            f"'{valor}': SAMM v2 tiene una sola pregunta por actividad."
        )
    return id_pregunta(practica, stream, int(nivel))


def normalizar_valor(valor: object, contexto: str) -> float:
    """Convierte una respuesta a número. Acepta coma decimal (CSV de Excel)."""
    if isinstance(valor, bool):
        raise ErrorEvaluacion(f"{contexto}: valor no numérico '{valor}'.")
    try:
        numero = float(str(valor).strip().replace(",", "."))
    except ValueError as exc:
        raise ErrorEvaluacion(f"{contexto}: valor no numérico '{valor}'.") from exc
    for valido in VALORES_VALIDOS:
        if abs(numero - valido) < 1e-9:
            return valido
    raise ErrorEvaluacion(
        f"{contexto}: '{valor}' no es una respuesta SAMM válida (0, 0.25, 0.5 o 1)."
    )


def ordenar_escenarios(escenarios: set[str]) -> list[str]:
    """Ordena los escenarios: actual, fase1, fase2, ..., objetivo."""
    fases = sorted(
        (e for e in escenarios if PATRON_FASE.match(e)), key=lambda e: int(e[4:])
    )
    return ["actual", *fases, "objetivo"]


def etiqueta_escenario(escenario: str) -> str:
    if escenario in ETIQUETAS_ESCENARIO:
        return ETIQUETAS_ESCENARIO[escenario]
    return f"Fase {escenario[4:]}"


def _leer_registros(ruta: Path) -> tuple[dict, list[dict]]:
    sufijo = ruta.suffix.lower()
    if sufijo == ".json":
        with ruta.open(encoding="utf-8") as archivo:
            datos = json.load(archivo)
        if isinstance(datos, list):
            return {}, datos
        if isinstance(datos, dict) and isinstance(datos.get("respuestas"), list):
            return datos.get("metadatos", {}), datos["respuestas"]
        raise ErrorEvaluacion(
            "El JSON debe ser una lista de respuestas o un objeto con la clave 'respuestas'."
        )
    if sufijo == ".csv":
        # utf-8-sig quita el BOM que agrega Excel; Excel en español usa ';'.
        # El separador se decide por el encabezado, que no lleva comas decimales.
        with ruta.open(encoding="utf-8-sig", newline="") as archivo:
            encabezado = archivo.readline()
            archivo.seek(0)
            separador = ";" if encabezado.count(";") > encabezado.count(",") else ","
            return {}, list(csv.DictReader(archivo, delimiter=separador))
    raise ErrorEvaluacion(f"Formato no soportado: '{ruta.suffix}'. Use .json o .csv.")


def cargar_evaluacion(ruta: str | Path) -> dict:
    """Lee y valida una evaluación SAMM.

    Cada registro necesita ``id``, ``actual`` y ``objetivo``. Las columnas
    ``fase1``, ``fase2``, ... son opcionales. Cualquier otra columna (pregunta,
    justificaciones) se conserva como información de la pregunta.

    Devuelve ``{"metadatos", "escenarios", "respuestas", "preguntas"}`` donde
    ``respuestas[escenario][id]`` es el valor numérico.
    """
    ruta = Path(ruta)
    if not ruta.is_file():
        raise ErrorEvaluacion(f"No se encontró el archivo '{ruta}'.")
    metadatos, registros = _leer_registros(ruta)
    if not registros:
        raise ErrorEvaluacion(f"'{ruta}' no contiene respuestas.")

    columnas = {str(c).strip() for registro in registros for c in registro}
    escenarios = ordenar_escenarios(columnas)
    faltan_columnas = [c for c in ("id", *ESCENARIOS_OBLIGATORIOS) if c not in columnas]
    if faltan_columnas:
        raise ErrorEvaluacion(
            f"Faltan columnas obligatorias: {', '.join(faltan_columnas)}."
        )

    respuestas: dict[str, dict[str, float]] = {e: {} for e in escenarios}
    preguntas: dict[str, dict] = {}
    for posicion, registro in enumerate(registros, start=1):
        registro = {str(k).strip(): v for k, v in registro.items() if k is not None}
        identificador = normalizar_id(registro.get("id", ""))
        if identificador in preguntas:
            raise ErrorEvaluacion(f"Pregunta duplicada: {identificador}.")
        for escenario in escenarios:
            valor = registro.get(escenario)
            if valor is None or str(valor).strip() == "":
                if escenario in ESCENARIOS_OBLIGATORIOS:
                    raise ErrorEvaluacion(
                        f"{identificador}: falta el valor '{escenario}'."
                    )
                # Una fase vacía conserva el valor de la fase anterior.
                anterior = escenarios[escenarios.index(escenario) - 1]
                valor = respuestas[anterior][identificador]
            contexto = f"{identificador} ({escenario}, registro {posicion})"
            respuestas[escenario][identificador] = normalizar_valor(valor, contexto)
        preguntas[identificador] = {
            k: v for k, v in registro.items() if k != "id" and k not in escenarios
        }

    esperados = ids_esperados()
    faltantes = [i for i in esperados if i not in preguntas]
    if faltantes:
        raise ErrorEvaluacion(
            f"Faltan {len(faltantes)} de las 90 preguntas de SAMM v2: "
            + ", ".join(faltantes)
        )
    return {
        "metadatos": metadatos,
        "escenarios": escenarios,
        "respuestas": respuestas,
        "preguntas": {i: preguntas[i] for i in esperados},
    }


def calcular_escenario(valores: dict[str, float]) -> dict:
    """Aplica la fórmula de SAMM v2 a las respuestas de un escenario."""
    streams = {
        f"{practica}-{stream}": sum(
            valores[id_pregunta(practica, stream, nivel)] for nivel in NIVELES
        )
        for practica in PRACTICAS
        for stream in "AB"
    }
    practicas = {
        practica: mean((streams[f"{practica}-A"], streams[f"{practica}-B"]))
        for practica in PRACTICAS
    }
    funciones = {
        funcion: mean(p for codigo, p in practicas.items() if codigo[0] == funcion)
        for funcion in FUNCIONES
    }
    return {
        "streams": streams,
        "practicas": practicas,
        "funciones": funciones,
        "global": mean(funciones.values()),
    }


def calcular_puntajes(evaluacion: dict) -> dict:
    """Calcula los puntajes de todos los escenarios y arma el resultado."""
    escenarios = evaluacion["escenarios"]
    calculos = {e: calcular_escenario(evaluacion["respuestas"][e]) for e in escenarios}
    priorizadas = set(evaluacion["metadatos"].get("practicas_priorizadas", []))

    def valor(escenario: str, nivel: str, codigo: str | None) -> float:
        return (
            calculos[escenario][nivel]
            if codigo is None
            else calculos[escenario][nivel][codigo]
        )

    def por_escenario(nivel: str, codigo: str | None = None) -> dict[str, float]:
        return {e: round(valor(e, nivel, codigo), 4) for e in escenarios}

    def brecha(nivel: str, codigo: str | None = None) -> float:
        """Objetivo menos actual, calculada antes de redondear."""
        return round(
            valor("objetivo", nivel, codigo) - valor("actual", nivel, codigo), 4
        )

    funciones = []
    for codigo, (nombre, nombre_es) in FUNCIONES.items():
        puntajes = por_escenario("funciones", codigo)
        funciones.append(
            {
                "codigo": codigo,
                "nombre": nombre,
                "nombre_es": nombre_es,
                "puntajes": puntajes,
                "brecha": brecha("funciones", codigo),
            }
        )

    practicas = []
    for codigo, (nombre, nombre_es, stream_a, stream_b) in PRACTICAS.items():
        streams = []
        for letra, (nombre_stream, nombre_stream_es) in zip("AB", (stream_a, stream_b)):
            puntajes = por_escenario("streams", f"{codigo}-{letra}")
            streams.append(
                {
                    "codigo": f"{codigo}-{letra}",
                    "nombre": nombre_stream,
                    "nombre_es": nombre_stream_es,
                    "puntajes": puntajes,
                    "brecha": brecha("streams", f"{codigo}-{letra}"),
                }
            )
        puntajes = por_escenario("practicas", codigo)
        practicas.append(
            {
                "codigo": codigo,
                "funcion": codigo[0],
                "nombre": nombre,
                "nombre_es": nombre_es,
                "priorizada": codigo in priorizadas,
                "puntajes": puntajes,
                "brecha": brecha("practicas", codigo),
                "streams": streams,
            }
        )

    global_ = por_escenario("global")
    return {
        "metadatos": evaluacion["metadatos"],
        "formula": (
            "Stream = suma de las respuestas de los niveles 1 a 3; práctica = promedio de "
            "sus 2 streams; función = promedio de sus 3 prácticas; global = promedio de "
            "las 5 funciones. Escala de 0 a 3."
        ),
        "escenarios": escenarios,
        "global": {"puntajes": global_, "brecha": brecha("global")},
        "funciones": funciones,
        "practicas": practicas,
    }


def exportar_json(resultado: dict, ruta: Path) -> None:
    with ruta.open("w", encoding="utf-8") as archivo:
        json.dump(resultado, archivo, ensure_ascii=False, indent=2)
        archivo.write("\n")


def exportar_csv(resultado: dict, ruta: Path) -> None:
    """Una fila por elemento (global, función, práctica y stream)."""
    escenarios = resultado["escenarios"]
    encabezado = ["nivel", "codigo", "nombre", "nombre_es", *escenarios, "brecha"]

    def fila(nivel: str, elemento: dict) -> list:
        return [
            nivel,
            elemento.get("codigo", "GLOBAL"),
            elemento.get("nombre", "Global"),
            elemento.get("nombre_es", "Global"),
            *(elemento["puntajes"][e] for e in escenarios),
            elemento["brecha"],
        ]

    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(encabezado)
        escritor.writerow(fila("global", resultado["global"]))
        for funcion in resultado["funciones"]:
            escritor.writerow(fila("funcion", funcion))
        for practica in resultado["practicas"]:
            escritor.writerow(fila("practica", practica))
            for stream in practica["streams"]:
                escritor.writerow(fila("stream", stream))


def _partir_etiqueta(texto: str, ancho: int = 16) -> str:
    """Parte una etiqueta larga en varias líneas para el radar."""
    lineas: list[str] = []
    for palabra in texto.split():
        if lineas and len(lineas[-1]) + 1 + len(palabra) <= ancho:
            lineas[-1] += f" {palabra}"
        else:
            lineas.append(palabra)
    return "\n".join(lineas)


def generar_radar(resultado: dict, ruta: Path) -> None:
    """Gráfico radar de las 15 prácticas: estado actual frente al objetivo."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    superficie, texto, texto_secundario, rejilla = (
        "#ffffff",
        "#191919",
        "#666666",
        "#e3e3e3",
    )
    serie_actual, serie_objetivo = "#257de0", "#f47230"

    practicas = resultado["practicas"]
    angulos = np.linspace(0, 2 * np.pi, len(practicas), endpoint=False)
    cerrar = np.append(angulos, angulos[0])

    figura = plt.figure(figsize=(10, 10.6), facecolor=superficie)
    eje = figura.add_axes((0.18, 0.125, 0.64, 0.64 * 10 / 10.6), projection="polar")
    eje.set_facecolor(superficie)
    eje.set_theta_offset(np.pi / 2)
    eje.set_theta_direction(-1)
    eje.set_ylim(0, 3)
    eje.set_yticks([1, 2, 3])
    eje.set_yticklabels(["1", "2", "3"], color=texto_secundario, fontsize=9)
    eje.set_rlabel_position(360 / len(practicas) / 2)
    eje.grid(color=rejilla, linewidth=0.8, linestyle="-")
    eje.spines["polar"].set_color(rejilla)

    series = (
        ("actual", "Actual (as-is)", serie_actual, "-", 0.12),
        ("objetivo", "Objetivo (to-be)", serie_objetivo, "--", 0.07),
    )
    for escenario, etiqueta, color, estilo, relleno in series:
        valores = [p["puntajes"][escenario] for p in practicas]
        valores.append(valores[0])
        eje.fill(cerrar, valores, color=color, alpha=relleno, linewidth=0, zorder=2)
        eje.plot(
            cerrar,
            valores,
            color=color,
            linewidth=2,
            linestyle=estilo,
            solid_joinstyle="round",
            dash_capstyle="round",
            marker="o",
            markersize=6.5,
            markerfacecolor=color,
            markeredgecolor=superficie,
            markeredgewidth=1.5,
            label=etiqueta,
            zorder=3,
        )

    # Etiquetas colocadas a mano: alineadas hacia afuera para no pisar el círculo.
    eje.set_xticks(angulos)
    eje.set_xticklabels([])
    for angulo, practica in zip(angulos, practicas):
        horizontal = np.sin(angulo)
        vertical = np.cos(angulo)
        if abs(horizontal) < 0.2:
            alineacion = "center"
        else:
            alineacion = "left" if horizontal > 0 else "right"
        eje.text(
            angulo,
            3.32,
            f"{_partir_etiqueta(practica['nombre_es'])}\n({practica['codigo']})",
            ha=alineacion,
            va="bottom" if vertical > 0.5 else "top" if vertical < -0.5 else "center",
            fontsize=9.5,
            color=texto,
            fontweight="bold" if practica["priorizada"] else "normal",
            linespacing=1.25,
        )

    metadatos = resultado["metadatos"]
    global_ = resultado["global"]["puntajes"]
    figura.text(
        0.06,
        0.965,
        f"OWASP SAMM v2: {metadatos.get('aplicacion', 'evaluación')}",
        fontsize=15,
        fontweight="bold",
        color=texto,
    )
    figura.text(
        0.06,
        0.935,
        f"Madurez por práctica (0 a 3). Global: actual {_formato(global_['actual'])}"
        f" → objetivo {_formato(global_['objetivo'])}. En negrita, las prácticas priorizadas.",
        fontsize=10,
        color=texto_secundario,
    )
    figura.text(
        0.06,
        0.912,
        "G Gobernanza · D Diseño · I Implementación · V Verificación · O Operaciones",
        fontsize=10,
        color=texto_secundario,
    )
    leyenda = figura.legend(
        loc="upper left",
        bbox_to_anchor=(0.05, 0.9),
        ncol=2,
        frameon=False,
        fontsize=10,
        handlelength=2.8,
    )
    for texto_leyenda in leyenda.get_texts():
        texto_leyenda.set_color(texto)
    figura.savefig(ruta, dpi=150, facecolor=superficie)
    plt.close(figura)


def _formato(valor: float) -> str:
    """Dos decimales redondeando la mitad hacia arriba, como Excel (0.575 -> 0.58)."""
    return str(Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _celda(texto: object) -> str:
    """Escapa texto para una celda de tabla Markdown."""
    return str(texto or "").replace("|", "\\|").replace("\n", " ").strip() or "—"


def generar_markdown(resultado: dict, evaluacion: dict, ruta: Path) -> None:
    """Reporte con puntajes por función, práctica y stream, y el detalle justificado."""
    escenarios = resultado["escenarios"]
    etiquetas = [etiqueta_escenario(e) for e in escenarios]
    metadatos = resultado["metadatos"]
    lineas = [
        f"# Resultados OWASP SAMM v2: {metadatos.get('aplicacion', 'evaluación')}",
        "",
        "Archivo generado por `samm/samm_score.py`; no editar a mano.",
        "",
    ]
    for clave, titulo in (
        ("organizacion", "Organización"),
        ("version_samm", "Versión de SAMM"),
        ("fecha_evaluacion", "Fecha de la evaluación"),
        ("evaluador", "Evaluador"),
        ("alcance", "Alcance"),
        ("escala", "Escala"),
    ):
        if metadatos.get(clave):
            lineas.append(f"- **{titulo}:** {metadatos[clave]}")
    for escenario, descripcion in metadatos.get("escenarios", {}).items():
        lineas.append(f"- **{etiqueta_escenario(escenario)}:** {descripcion}")
    lineas += ["", f"**Fórmula:** {resultado['formula']}", ""]

    cabecera = "| " + " | ".join(etiquetas) + " | Brecha |"
    separador = "|" + "---:|" * (len(escenarios) + 1)

    def valores(elemento: dict) -> str:
        celdas = [_formato(elemento["puntajes"][e]) for e in escenarios]
        return (
            " | ".join(celdas)
            + f" | {'+' if elemento['brecha'] >= 0 else ''}{_formato(elemento['brecha'])} |"
        )

    lineas += [
        "## Puntaje global",
        "",
        cabecera,
        separador,
        "| " + valores(resultado["global"]),
        "",
        "## Por función de negocio",
        "",
        "| Función " + cabecera,
        "|---" + separador,
    ]
    for funcion in resultado["funciones"]:
        lineas.append(
            f"| {funcion['nombre_es']} ({funcion['nombre']}) | " + valores(funcion)
        )

    lineas += [
        "",
        "## Por práctica",
        "",
        "Las prácticas priorizadas aparecen marcadas con ★.",
        "",
        "| Función | Práctica " + cabecera,
        "|---|---" + separador,
    ]
    nombres_funcion = {
        codigo: nombre_es for codigo, (_, nombre_es) in FUNCIONES.items()
    }
    for practica in resultado["practicas"]:
        marca = " ★" if practica["priorizada"] else ""
        lineas.append(
            f"| {nombres_funcion[practica['funcion']]} | {practica['nombre_es']}"
            f" ({practica['codigo']}){marca} | " + valores(practica)
        )

    lineas += [
        "",
        "## Por stream",
        "",
        "| Stream " + cabecera,
        "|---" + separador,
    ]
    for practica in resultado["practicas"]:
        for stream in practica["streams"]:
            lineas.append(
                f"| {stream['codigo']} {stream['nombre_es']} ({stream['nombre']}) | "
                + valores(stream)
            )

    lineas += ["", "## Respuestas y justificaciones", ""]
    for practica in resultado["practicas"]:
        marca = " ★" if practica["priorizada"] else ""
        lineas += [
            f"### {practica['codigo']} {practica['nombre_es']} ({practica['nombre']}){marca}",
            "",
            "| Pregunta | " + " | ".join(etiquetas) + " | Justificación actual "
            "| Justificación objetivo |",
            "|---|" + "---:|" * len(escenarios) + "---|---|",
        ]
        for letra in "AB":
            for nivel in NIVELES:
                identificador = id_pregunta(practica["codigo"], letra, nivel)
                info = evaluacion["preguntas"][identificador]
                pregunta = info.get("pregunta_es") or info.get("pregunta") or ""
                respuestas = " | ".join(
                    f"{evaluacion['respuestas'][e][identificador]:g}"
                    for e in escenarios
                )
                lineas.append(
                    f"| **{identificador}** {_celda(pregunta)} | {respuestas} | "
                    f"{_celda(info.get('justificacion_actual'))} | "
                    f"{_celda(info.get('justificacion_objetivo'))} |"
                )
        lineas.append("")

    ruta.write_text("\n".join(lineas), encoding="utf-8")


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Calcula los puntajes OWASP SAMM v2 y genera el radar actual vs. objetivo."
    )
    parser.add_argument(
        "--entrada",
        type=Path,
        default=ENTRADA_POR_DEFECTO,
        help="Respuestas en JSON o CSV (por defecto, samm/datos/evaluacion_mediturno.json).",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=SALIDA_POR_DEFECTO,
        help="Carpeta de resultados (por defecto, samm/salida).",
    )
    parser.add_argument(
        "--markdown", action="store_true", help="Genera también reporte_samm.md."
    )
    parser.add_argument(
        "--sin-grafico", action="store_true", help="No genera el radar PNG."
    )
    return parser


def main(argumentos: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argumentos)
    try:
        evaluacion = cargar_evaluacion(args.entrada)
    except (ErrorEvaluacion, json.JSONDecodeError, csv.Error) as exc:
        print(f"Error en la evaluación: {exc}", file=sys.stderr)
        return 2

    resultado = calcular_puntajes(evaluacion)
    args.salida.mkdir(parents=True, exist_ok=True)
    archivos = [args.salida / "puntajes_samm.json", args.salida / "puntajes_samm.csv"]
    exportar_json(resultado, archivos[0])
    exportar_csv(resultado, archivos[1])
    if not args.sin_grafico:
        archivos.append(args.salida / "radar_samm.png")
        generar_radar(resultado, archivos[-1])
    if args.markdown:
        archivos.append(args.salida / "reporte_samm.md")
        generar_markdown(resultado, evaluacion, archivos[-1])

    global_ = resultado["global"]["puntajes"]
    print(
        "Puntaje global: "
        + ", ".join(
            f"{etiqueta_escenario(e)} {_formato(global_[e])}"
            for e in resultado["escenarios"]
        )
    )
    print(
        f"{'Práctica':<40}"
        + "".join(f"{etiqueta_escenario(e):>10}" for e in resultado["escenarios"])
    )
    for practica in resultado["practicas"]:
        marca = "*" if practica["priorizada"] else " "
        nombre = f"{marca} {practica['codigo']} {practica['nombre_es']}"
        print(
            f"{nombre:<40}"
            + "".join(
                f"{practica['puntajes'][e]:>10.2f}" for e in resultado["escenarios"]
            )
        )
    for archivo in archivos:
        print(f"Generado: {archivo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
