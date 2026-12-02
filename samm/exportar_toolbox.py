"""Vuelca la evaluación SAMM de MediTurno en la SAMM Toolbox oficial (Excel).

Toma la plantilla oficial de OWASP (``samm/toolbox/SAMM_Toolbox_v2.2_oficial.xlsx``)
y escribe:

- Hoja *Interview*: datos de la evaluación, la respuesta actual (as-is) de cada
  pregunta y su justificación en la columna "Interview Notes".
- Hoja *Roadmap*: las respuestas de cada fase (Fase 1, Fase 2) y del objetivo
  (to-be) en la columna de la Fase 3.

Las fórmulas, gráficos y listas desplegables de la plantilla no se tocan: el
archivo se edita a nivel XML y Excel recalcula los puntajes (hoja *Scorecard*)
al abrirlo. Las respuestas se escriben con el texto exacto de las opciones de la
Toolbox (por ejemplo, "Yes, for some applications"), que equivale a 0.25.

Uso:
    python samm/exportar_toolbox.py
    python samm/exportar_toolbox.py --entrada respuestas.csv --salida evaluacion.xlsx
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape

from samm_score import (
    DIRECTORIO_SAMM,
    ENTRADA_POR_DEFECTO,
    ErrorEvaluacion,
    cargar_evaluacion,
    etiqueta_escenario,
    normalizar_id,
)

PLANTILLA_POR_DEFECTO = DIRECTORIO_SAMM / "toolbox" / "SAMM_Toolbox_v2.2_oficial.xlsx"
SALIDA_POR_DEFECTO = DIRECTORIO_SAMM / "toolbox" / "MediTurno_SAMM_Toolbox_v2.2.xlsx"

NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}
# Columnas de respuesta de cada fase en la hoja Roadmap (Phase 1 a Phase 4).
COLUMNAS_FASES_ROADMAP = ("J", "N", "R", "V")
# Celdas de datos generales en la hoja Interview.
CELDAS_DATOS = {
    "D10": "organizacion",
    "D11": "aplicacion",
    "D12": "fecha_evaluacion",
    "D13": "evaluador",
    "D14": "participantes",
}


class ErrorToolbox(ValueError):
    """La plantilla no tiene la estructura esperada de la SAMM Toolbox v2."""


def _ruta_parte(destino: str) -> str:
    destino = destino.lstrip("/")
    return destino if destino.startswith("xl/") else f"xl/{destino}"


def rutas_hojas(libro: zipfile.ZipFile) -> dict[str, str]:
    """Nombre de hoja -> ruta del XML dentro del .xlsx."""
    workbook = ElementTree.fromstring(libro.read("xl/workbook.xml"))
    relaciones = ElementTree.fromstring(libro.read("xl/_rels/workbook.xml.rels"))
    destinos = {
        r.get("Id"): _ruta_parte(r.get("Target", ""))
        for r in relaciones.findall("rel:Relationship", NS)
    }
    return {
        hoja.get("name"): destinos[hoja.get(f"{{{NS['r']}}}id")]
        for hoja in workbook.findall("m:sheets/m:sheet", NS)
    }


def leer_celdas(xml: bytes, compartidas: list[str]) -> dict[str, str]:
    """Referencia de celda -> texto (las fórmulas se devuelven con '=' al inicio)."""
    celdas = {}
    for celda in ElementTree.fromstring(xml).iter(f"{{{NS['m']}}}c"):
        formula = celda.find("m:f", NS)
        valor = celda.find("m:v", NS)
        if formula is not None and formula.text:
            celdas[celda.get("r")] = f"={formula.text}"
        elif celda.get("t") == "inlineStr":
            celdas[celda.get("r")] = "".join(
                t.text or "" for t in celda.iter(f"{{{NS['m']}}}t")
            )
        elif celda.get("t") == "s" and valor is not None:
            celdas[celda.get("r")] = compartidas[int(valor.text)]
        elif valor is not None and valor.text is not None:
            celdas[celda.get("r")] = valor.text
    return celdas


def leer_compartidas(libro: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in libro.namelist():
        return []
    raiz = ElementTree.fromstring(libro.read("xl/sharedStrings.xml"))
    return [
        "".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t"))
        for si in raiz.findall("m:si", NS)
    ]


def _fila(referencia: str) -> int:
    return int(re.sub(r"^[A-Z]+", "", referencia))


def poner_texto(xml: str, referencia: str, texto: str) -> str:
    """Reemplaza el contenido de una celda existente por un texto, conservando su estilo."""
    patron = re.compile(
        rf'<c r="{referencia}"(?P<atributos>[^>]*?)(?:\s*/>|>.*?</c>)', re.DOTALL
    )
    coincidencia = patron.search(xml)
    if not coincidencia:
        raise ErrorToolbox(f"La plantilla no tiene la celda {referencia}.")
    estilo = re.search(r'\ss="\d+"', coincidencia.group("atributos"))
    nueva = (
        f'<c r="{referencia}"{estilo.group(0) if estilo else ""} t="inlineStr">'
        f'<is><t xml:space="preserve">{escape(texto)}</t></is></c>'
    )
    return xml[: coincidencia.start()] + nueva + xml[coincidencia.end() :]


def quitar_vinculos_externos(contenido: dict[str, bytes]) -> list[str]:
    """Elimina los vínculos a libros externos y los nombres que dependen de ellos.

    La Toolbox v2.2.0 publicada trae un vínculo a una copia local del autor
    (``Z:\\toreontop\\SAMM_spreadsheet (1).xlsx``) cuya relación está rota
    (``r:id="rId1"`` frente a ``Id="rId2"``). Excel considera el archivo dañado
    y no lo abre por automatización. Los 90 nombres que apuntan a ese libro son
    copias locales de nombres que también existen a nivel de libro, así que
    quitarlos no cambia las listas desplegables ni los cálculos.
    """
    partes = [p for p in contenido if p.startswith("xl/externalLinks/")]
    if not partes:
        return []
    for parte in partes:
        del contenido[parte]
    workbook = contenido["xl/workbook.xml"].decode("utf-8")
    workbook = re.sub(
        r"<externalReferences>.*?</externalReferences>", "", workbook, flags=re.DOTALL
    )
    workbook = re.sub(
        r"<definedName\b[^>]*>[^<]*\[\d+\][^<]*</definedName>", "", workbook
    )
    contenido["xl/workbook.xml"] = workbook.encode("utf-8")
    relaciones = contenido["xl/_rels/workbook.xml.rels"].decode("utf-8")
    relaciones = re.sub(r'<Relationship\b[^>]*/externalLink"[^>]*/>', "", relaciones)
    contenido["xl/_rels/workbook.xml.rels"] = relaciones.encode("utf-8")
    tipos = contenido["[Content_Types].xml"].decode("utf-8")
    tipos = re.sub(r'<Override PartName="/xl/externalLinks/[^"]*"[^>]*/>', "", tipos)
    contenido["[Content_Types].xml"] = tipos.encode("utf-8")
    return partes


def exportar(evaluacion: dict, plantilla: Path, salida: Path) -> dict:
    """Escribe la evaluación en una copia de la plantilla. Devuelve un resumen."""
    escenarios = evaluacion["escenarios"]
    escenarios_roadmap = escenarios[1:]  # fases y objetivo; "actual" va en Interview
    if len(escenarios_roadmap) > len(COLUMNAS_FASES_ROADMAP):
        raise ErrorToolbox("La Toolbox admite como máximo 4 fases en la hoja Roadmap.")

    with zipfile.ZipFile(plantilla) as libro:
        hojas = rutas_hojas(libro)
        faltan = {"Interview", "Roadmap", "imp-questions", "imp-answers"} - hojas.keys()
        if faltan:
            raise ErrorToolbox(
                f"La plantilla no es la SAMM Toolbox v2: faltan {sorted(faltan)}."
            )
        compartidas = leer_compartidas(libro)
        celdas = {
            nombre: leer_celdas(libro.read(hojas[nombre]), compartidas)
            for nombre in hojas
        }
        contenido = {
            item.filename: libro.read(item.filename) for item in libro.infolist()
        }
        orden = libro.infolist()

    # Opciones de respuesta de cada pregunta: valor numérico -> texto de la Toolbox.
    conjuntos: dict[str, dict[float, str]] = {}
    respuestas_toolbox = celdas["imp-answers"]
    for referencia, codigo in respuestas_toolbox.items():
        fila = _fila(referencia)
        if referencia.startswith("A") and fila > 1:
            conjuntos[codigo] = {
                float(respuestas_toolbox[f"{peso}{fila}"]): respuestas_toolbox[
                    f"{texto}{fila}"
                ]
                for texto, peso in zip("BCDE", "FGHI")
            }
    preguntas = celdas["imp-questions"]
    opciones = {
        normalizar_id(preguntas[f"A{_fila(r)}"]): conjuntos[preguntas[f"H{_fila(r)}"]]
        for r in preguntas
        if r.startswith("A") and _fila(r) > 1
    }

    # Fila de cada pregunta en Interview y en Roadmap (que referencia a Interview).
    filas_interview = {}
    for referencia, valor in celdas["Interview"].items():
        if referencia.startswith("A") and re.match(
            r"^[GDIVO]-[A-Z]{2}-[AB]-\d-\d$", valor
        ):
            filas_interview[normalizar_id(valor)] = _fila(referencia)
    fila_roadmap_por_interview = {}
    for referencia, valor in celdas["Roadmap"].items():
        vinculo = re.fullmatch(r"=Interview!A(\d+)", valor)
        if referencia.startswith("A") and vinculo:
            fila_roadmap_por_interview[int(vinculo.group(1))] = _fila(referencia)

    sin_ubicar = [i for i in evaluacion["preguntas"] if i not in filas_interview]
    if sin_ubicar:
        raise ErrorToolbox(
            f"Preguntas que no están en la hoja Interview: {sin_ubicar}."
        )

    interview = contenido[hojas["Interview"]].decode("utf-8")
    roadmap = contenido[hojas["Roadmap"]].decode("utf-8")
    metadatos = evaluacion["metadatos"]
    for referencia, clave in CELDAS_DATOS.items():
        valor = metadatos.get(clave)
        if valor:
            interview = poner_texto(
                interview,
                referencia,
                ", ".join(valor) if isinstance(valor, list) else str(valor),
            )

    for identificador, info in evaluacion["preguntas"].items():
        fila = filas_interview[identificador]
        texto = opciones[identificador]
        interview = poner_texto(
            interview,
            f"F{fila}",
            texto[evaluacion["respuestas"]["actual"][identificador]],
        )
        nota = info.get("justificacion_actual")
        if nota:
            interview = poner_texto(interview, f"I{fila}", str(nota))
        fila_roadmap = fila_roadmap_por_interview[fila]
        for columna, escenario in zip(COLUMNAS_FASES_ROADMAP, escenarios_roadmap):
            valor = evaluacion["respuestas"][escenario][identificador]
            roadmap = poner_texto(roadmap, f"{columna}{fila_roadmap}", texto[valor])

    # Encabezados de las fases en español (fila de "Current / Phase 1 ...").
    fila_encabezado = next(
        (
            _fila(r)
            for r, v in celdas["Roadmap"].items()
            if r.startswith("J") and v == "Phase 1"
        ),
        None,
    )
    if fila_encabezado:
        for columna, escenario in zip(COLUMNAS_FASES_ROADMAP, escenarios_roadmap):
            titulo = etiqueta_escenario(escenario)
            if escenario == "objetivo":
                titulo = f"Fase {len(escenarios_roadmap)} (objetivo)"
            roadmap = poner_texto(roadmap, f"{columna}{fila_encabezado}", titulo)

    contenido[hojas["Interview"]] = interview.encode("utf-8")
    contenido[hojas["Roadmap"]] = roadmap.encode("utf-8")
    vinculos_quitados = quitar_vinculos_externos(contenido)
    workbook = contenido["xl/workbook.xml"].decode("utf-8")
    if "fullCalcOnLoad" not in workbook:  # obliga a Excel a recalcular al abrir
        workbook = re.sub(r"<calcPr\b", '<calcPr fullCalcOnLoad="1"', workbook, count=1)
        contenido["xl/workbook.xml"] = workbook.encode("utf-8")

    salida.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as destino:
        for item in orden:
            if item.filename in contenido:
                destino.writestr(item, contenido[item.filename])
    return {
        "preguntas": len(evaluacion["preguntas"]),
        "fases": escenarios_roadmap,
        "vinculos_quitados": vinculos_quitados,
    }


def main(argumentos: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--entrada", type=Path, default=ENTRADA_POR_DEFECTO)
    parser.add_argument("--plantilla", type=Path, default=PLANTILLA_POR_DEFECTO)
    parser.add_argument("--salida", type=Path, default=SALIDA_POR_DEFECTO)
    args = parser.parse_args(argumentos)
    try:
        evaluacion = cargar_evaluacion(args.entrada)
        resumen = exportar(evaluacion, args.plantilla, args.salida)
    except (
        ErrorEvaluacion,
        ErrorToolbox,
        OSError,
        zipfile.BadZipFile,
        KeyError,
    ) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    fases = ", ".join(etiqueta_escenario(e) for e in resumen["fases"])
    print(
        f"{resumen['preguntas']} respuestas escritas (Interview: actual; Roadmap: {fases})."
    )
    if resumen["vinculos_quitados"]:
        print("Se quitó el vínculo externo roto de la plantilla oficial.")
    print(f"Generado: {args.salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
