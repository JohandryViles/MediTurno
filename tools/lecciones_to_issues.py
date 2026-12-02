import csv
import os
import sys
import requests

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
REPO = os.getenv("GITHUB_REPOSITORY", "JohandryViles/MediTurno")
CSV_PATH = os.getenv("LECCIONES_CSV", "docs/lecciones_aprendidas.csv")

COLUMNAS_REQUERIDAS = {
    "id",
    "fase",
    "titulo",
    "descripcion",
    "causa_raiz",
    "accion_preventiva",
}
FASE_LABELS = {
    "Requisitos": "sdlc:requisitos",
    "Diseño": "sdlc:diseno",
    "Desarrollo": "sdlc:desarrollo",
    "Pruebas": "sdlc:pruebas",
    "Despliegue": "sdlc:despliegue",
}


def obtener_issues_existentes(headers: dict) -> set[str]:
    """Obtiene los títulos de todos los issues existentes paginando resultados."""
    titulos: set[str] = set()
    page = 1
    while True:
        url = f"https://api.github.com/repos/{REPO}/issues?state=all&per_page=100&page={page}"
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        lote = resp.json()
        if not lote:
            break
        titulos.update(issue["title"] for issue in lote)
        page += 1
    return titulos


def crear_issues_desde_csv() -> None:
    if not GITHUB_TOKEN:
        print("Error: Define la variable de entorno GITHUB_TOKEN.")
        sys.exit(1)

    if not os.path.isfile(CSV_PATH):
        print(f"Error: No se encontró el archivo CSV en '{CSV_PATH}'.")
        sys.exit(1)

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    try:
        existentes = obtener_issues_existentes(headers)
    except requests.RequestException as exc:
        print(f"Error de conexión al consultar issues existentes: {exc}")
        sys.exit(1)

    url_crear = f"https://api.github.com/repos/{REPO}/issues"

    with open(CSV_PATH, mode="r", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        if not lector.fieldnames or not COLUMNAS_REQUERIDAS.issubset(
            set(lector.fieldnames)
        ):
            print(f"Error: El CSV debe contener las columnas {COLUMNAS_REQUERIDAS}.")
            sys.exit(1)

        for num_fila, fila in enumerate(lector, start=2):
            if not all(fila.get(col, "").strip() for col in COLUMNAS_REQUERIDAS):
                print(f"Advertencia: Fila {num_fila} incompleta, omitida.")
                continue

            titulo = f"[{fila['id'].strip()}] {fila['titulo'].strip()}"
            if titulo in existentes:
                print(f"Omitido (ya existe): {titulo}")
                continue

            etiqueta_fase = FASE_LABELS.get(fila["fase"].strip(), "sdlc:general")
            cuerpo = (
                f"### Fase del SDLC: {fila['fase'].strip()}\n\n"
                f"**Descripción del hallazgo:**\n{fila['descripcion'].strip()}\n\n"
                f"**Causa raíz:**\n{fila['causa_raiz'].strip()}\n\n"
                f"**Acción preventiva (Shift-Left):**\n{fila['accion_preventiva'].strip()}\n"
            )

            payload = {
                "title": titulo,
                "body": cuerpo,
                "labels": ["leccion-aprendida", etiqueta_fase],
            }

            try:
                resp = requests.post(
                    url_crear, json=payload, headers=headers, timeout=15
                )
                if resp.status_code == 201:
                    print(f"Issue creado: {titulo} -> {resp.json()['html_url']}")
                else:
                    print(
                        f"Error al crear '{titulo}': {resp.status_code} - {resp.text}"
                    )
            except requests.RequestException as exc:
                print(f"Error de red al crear '{titulo}': {exc}")


if __name__ == "__main__":
    crear_issues_desde_csv()
