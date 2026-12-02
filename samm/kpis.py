"""Motor de KPIs de seguridad de MediTurno.

Consulta la API de GitHub (pull requests, ejecuciones del workflow de CI y
alertas de Code Scanning) y calcula cuatro indicadores para el periodo
analizado y para cada semana del periodo:

1. Porcentaje de PRs escaneados: PRs creados en el periodo que tienen al menos
   una ejecución completada (éxito o fallo) del workflow de CI.
2. MTTR: tiempo medio entre la apertura de una alerta de Code Scanning y su
   corrección, para las alertas corregidas en el periodo.
3. Hallazgos por KLOC: alertas abiertas al cierre del periodo por cada mil
   líneas de código (líneas no vacías de los archivos analizados).
4. Porcentaje de builds bloqueados por el quality gate: ejecuciones del
   workflow de CI que fallaron en un job o paso del quality gate, sobre el
   total de ejecuciones completadas.

Exporta los resultados a JSON y CSV y, con ``--markdown``, un reporte en
Markdown que el workflow ``kpis.yml`` publica en el resumen del job.

Uso:
    GITHUB_TOKEN=... python samm/kpis.py --repo dueno/repositorio --markdown

Variables de entorno: GITHUB_TOKEN (o GH_TOKEN), GITHUB_REPOSITORY,
GITHUB_API_URL, KPI_WORKFLOW, KPI_SEMANAS, KPI_PATRON_QUALITY_GATE,
KPI_HERRAMIENTA.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime, time, timedelta
from pathlib import Path
from statistics import mean

import requests

DIRECTORIO_SAMM = Path(__file__).resolve().parent
SALIDA_POR_DEFECTO = DIRECTORIO_SAMM / "salida"
API_POR_DEFECTO = "https://api.github.com"
WORKFLOW_POR_DEFECTO = "ci.yml"
SEMANAS_POR_DEFECTO = 8
EXTENSIONES_POR_DEFECTO = (".py", ".html", ".js")
DIRECTORIOS_EXCLUIDOS = frozenset(
    {
        ".git",
        ".venv",
        "venv",
        "env",
        "node_modules",
        "__pycache__",
        ".pytest_cache",
        "instance",
    }
)
# Nombres de job o paso que se consideran parte del quality gate de seguridad.
# Ajustable con --patron-quality-gate; un patrón vacío cuenta cualquier fallo.
PATRON_QUALITY_GATE_POR_DEFECTO = (
    r"(?i)quality|gate|semgrep|gitleaks|sast|secret|security|seguridad"
)
# Una ejecución "escaneó" el código si terminó con éxito o con fallo; las
# canceladas, omitidas o con error de arranque no llegaron a analizar.
CONCLUSIONES_COMPLETAS = frozenset({"success", "failure"})

# Indicadores: clave -> (nombre, sentido de la meta, meta, unidad).
INDICADORES = {
    "pct_prs_escaneados": ("PRs escaneados", ">=", 95.0, "%"),
    "mttr_horas": ("Tiempo medio de corrección (MTTR)", "<=", 168.0, "h"),
    "hallazgos_por_kloc": ("Hallazgos por KLOC", "<=", 2.0, ""),
    "pct_builds_bloqueados": ("Builds bloqueados por el quality gate", "<=", 20.0, "%"),
}
COLUMNAS_CSV = (
    "periodo",
    "inicio",
    "fin",
    "prs_total",
    "prs_escaneados",
    "pct_prs_escaneados",
    "alertas_corregidas",
    "mttr_horas",
    "hallazgos_abiertos",
    "kloc",
    "hallazgos_por_kloc",
    "builds_total",
    "builds_bloqueados",
    "pct_builds_bloqueados",
)
BLOQUES_SPARKLINE = "▁▂▃▄▅▆▇█"


# --------------------------------------------------------------------------
# Utilidades de fechas
# --------------------------------------------------------------------------


def a_fecha(valor: str | None) -> datetime | None:
    """Convierte una fecha ISO 8601 de la API de GitHub a datetime con zona UTC."""
    if not valor:
        return None
    fecha = datetime.fromisoformat(valor)
    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=UTC)
    return fecha.astimezone(UTC)


@dataclass(frozen=True)
class Periodo:
    """Intervalo semiabierto (inicio, fin]."""

    inicio: datetime
    fin: datetime

    def contiene(self, momento: datetime | None) -> bool:
        return momento is not None and self.inicio < momento <= self.fin

    def etiqueta(self) -> str:
        return f"{self.inicio:%Y-%m-%d} → {self.fin:%Y-%m-%d}"


def periodos_semanales(hasta: datetime, semanas: int) -> list[Periodo]:
    """Semanas consecutivas que terminan en ``hasta``, de la más antigua a la más reciente."""
    return [
        Periodo(hasta - timedelta(weeks=i + 1), hasta - timedelta(weeks=i))
        for i in reversed(range(semanas))
    ]


# --------------------------------------------------------------------------
# Cliente de la API de GitHub
# --------------------------------------------------------------------------


class ErrorAPI(RuntimeError):
    def __init__(self, estado: int, mensaje: str) -> None:
        super().__init__(f"HTTP {estado}: {mensaje}")
        self.estado = estado
        self.mensaje = mensaje


class ClienteGitHub:
    """Cliente mínimo de la API REST de GitHub con paginación."""

    def __init__(
        self,
        repo: str,
        token: str | None,
        api: str = API_POR_DEFECTO,
        sesion: requests.Session | None = None,
    ) -> None:
        self.base = f"{api.rstrip('/')}/repos/{repo}"
        self.sesion = sesion or requests.Session()
        self.sesion.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "mediturno-kpis",
            }
        )
        if token:
            self.sesion.headers["Authorization"] = f"Bearer {token}"

    def _get(self, url: str, params: dict | None) -> requests.Response:
        respuesta = self.sesion.get(url, params=params, timeout=30)
        if respuesta.status_code >= 400:
            try:
                mensaje = respuesta.json().get("message", respuesta.text)
            except ValueError:
                mensaje = respuesta.text
            raise ErrorAPI(respuesta.status_code, mensaje)
        return respuesta

    def paginar(
        self,
        ruta: str,
        params: dict | None = None,
        clave: str | None = None,
        detener: Callable[[dict], bool] | None = None,
    ) -> Iterator[dict]:
        """Recorre todas las páginas siguiendo la cabecera Link (rel="next")."""
        url: str | None = f"{self.base}/{ruta}"
        parametros: dict | None = {"per_page": 100, **(params or {})}
        while url:
            respuesta = self._get(url, parametros)
            datos = respuesta.json()
            for elemento in datos[clave] if clave else datos:
                if detener and detener(elemento):
                    return
                yield elemento
            url = respuesta.links.get("next", {}).get("url")
            parametros = None  # la URL "next" ya incluye los parámetros

    def pull_requests(self, desde: datetime) -> list[dict]:
        return list(
            self.paginar(
                "pulls",
                {"state": "all", "sort": "created", "direction": "desc"},
                detener=lambda pr: a_fecha(pr["created_at"]) <= desde,
            )
        )

    def ejecuciones(self, workflow: str, desde: datetime) -> list[dict]:
        return list(
            self.paginar(
                f"actions/workflows/{workflow}/runs",
                {"created": f">={desde:%Y-%m-%d}"},
                clave="workflow_runs",
            )
        )

    def trabajos(self, id_ejecucion: int) -> list[dict]:
        return list(
            self.paginar(
                f"actions/runs/{id_ejecucion}/jobs", {"filter": "latest"}, clave="jobs"
            )
        )

    def alertas(self, herramienta: str | None = None) -> list[dict]:
        params = {"tool_name": herramienta} if herramienta else {}
        return list(self.paginar("code-scanning/alerts", params))


# --------------------------------------------------------------------------
# Líneas de código (KLOC)
# --------------------------------------------------------------------------


class ContadorLineas:
    """Cuenta líneas no vacías de código, hoy o en una fecha pasada.

    Con un clon completo de Git usa la versión del repositorio vigente en cada
    fecha, así la densidad de hallazgos de cada semana usa el tamaño real del
    código de esa semana. Sin Git (o con un clon superficial) usa el tamaño
    actual del directorio para todas las semanas.
    """

    def __init__(
        self,
        raiz: Path,
        extensiones: Iterable[str] = EXTENSIONES_POR_DEFECTO,
        excluidos: Iterable[str] = DIRECTORIOS_EXCLUIDOS,
    ) -> None:
        self.raiz = raiz
        self.extensiones = tuple(e.lower() for e in extensiones)
        self.excluidos = frozenset(excluidos)
        self.aviso: str | None = None
        self._cache: dict[str, int] = {}
        superficial = self._git("rev-parse", "--is-shallow-repository")
        self.usa_git = superficial == "false"
        if superficial == "true":
            self.aviso = (
                "El repositorio es un clon superficial: se usa el tamaño actual del "
                "código para todas las semanas (use fetch-depth: 0 en actions/checkout)."
            )

    def _git(self, *argumentos: str) -> str | None:
        """Ejecuta un comando de Git de solo lectura sin shell; None si falla."""
        try:
            resultado = subprocess.run(
                ["git", "-C", str(self.raiz), *argumentos],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        if resultado.returncode not in (0, 1):
            return None
        return resultado.stdout.strip()

    def _incluido(self, ruta: str) -> bool:
        partes = Path(ruta).parts
        return ruta.lower().endswith(self.extensiones) and not any(
            p in self.excluidos for p in partes
        )

    def lineas_directorio(self) -> int:
        total = 0
        for carpeta, subcarpetas, archivos in os.walk(self.raiz):
            subcarpetas[:] = [s for s in subcarpetas if s not in self.excluidos]
            for nombre in archivos:
                if not nombre.lower().endswith(self.extensiones):
                    continue
                ruta = Path(carpeta) / nombre
                try:
                    with ruta.open(encoding="utf-8", errors="ignore") as archivo:
                        total += sum(1 for linea in archivo if linea.strip())
                except OSError:
                    continue
        return total

    def _lineas_revision(self, revision: str) -> int:
        if revision not in self._cache:
            salida = self._git(
                "grep",
                "-I",
                "-c",
                "-E",
                "[^[:space:]]",
                revision,
                "--",
                *(f"*{extension}" for extension in self.extensiones),
            )
            total = 0
            for linea in (salida or "").splitlines():
                ruta_con_revision, _, cantidad = linea.rpartition(":")
                ruta = ruta_con_revision[len(revision) + 1 :]
                if cantidad.isdigit() and self._incluido(ruta):
                    total += int(cantidad)
            self._cache[revision] = total
        return self._cache[revision]

    def lineas_en(self, momento: datetime) -> int:
        if not self.usa_git:
            return self._cache.setdefault("directorio", self.lineas_directorio())
        revision = self._git(
            "rev-list", "-1", f"--before={momento.isoformat()}", "HEAD"
        )
        if not revision:
            return 0  # el repositorio aún no tenía commits en esa fecha
        return self._lineas_revision(revision)


# --------------------------------------------------------------------------
# Cálculo de indicadores (funciones puras, probadas sin red)
# --------------------------------------------------------------------------


def porcentaje(parte: int, total: int) -> float | None:
    return round(100 * parte / total, 2) if total else None


def ejecucion_completa(ejecucion: dict) -> bool:
    return (
        ejecucion.get("status") == "completed"
        and ejecucion.get("conclusion") in CONCLUSIONES_COMPLETAS
    )


def pr_escaneado(pr: dict, ejecuciones: Iterable[dict]) -> bool:
    """Un PR está escaneado si una ejecución completa del CI corresponde a su rama o commit."""
    numero = pr["number"]
    sha = pr.get("head", {}).get("sha")
    rama = pr.get("head", {}).get("ref")
    for ejecucion in ejecuciones:
        if not ejecucion_completa(ejecucion):
            continue
        numeros = {p.get("number") for p in ejecucion.get("pull_requests") or []}
        mismo_pr = numero in numeros or (sha and ejecucion.get("head_sha") == sha)
        misma_rama = (
            ejecucion.get("event", "").startswith("pull_request")
            and rama
            and ejecucion.get("head_branch") == rama
        )
        if mismo_pr or misma_rama:
            return True
    return False


def calcular_prs_escaneados(
    prs: list[dict], ejecuciones: list[dict], periodo: Periodo
) -> dict:
    del_periodo = [pr for pr in prs if periodo.contiene(a_fecha(pr["created_at"]))]
    escaneados = {pr["number"] for pr in del_periodo if pr_escaneado(pr, ejecuciones)}
    no_escaneados = sorted(
        pr["number"] for pr in del_periodo if pr["number"] not in escaneados
    )
    return {
        "prs_total": len(del_periodo),
        "prs_escaneados": len(escaneados),
        "pct_prs_escaneados": porcentaje(len(escaneados), len(del_periodo)),
        "prs_no_escaneados": no_escaneados,
    }


def cierre_alerta(alerta: dict) -> datetime | None:
    """Momento en que la alerta dejó de estar abierta (None si sigue abierta)."""
    estado = alerta.get("state")
    if estado == "fixed":
        return a_fecha(alerta.get("fixed_at") or alerta.get("updated_at"))
    if estado == "dismissed":
        return a_fecha(alerta.get("dismissed_at") or alerta.get("updated_at"))
    return None


def calcular_mttr(alertas: list[dict], periodo: Periodo) -> dict:
    """MTTR (horas) de las alertas corregidas dentro del periodo.

    Solo cuenta las alertas corregidas ("fixed"); las descartadas ("dismissed")
    no son una corrección.
    """
    duraciones = []
    for alerta in alertas:
        if alerta.get("state") != "fixed":
            continue
        corregida = cierre_alerta(alerta)
        creada = a_fecha(alerta.get("created_at"))
        if creada and periodo.contiene(corregida):
            duraciones.append((corregida - creada).total_seconds() / 3600)
    return {
        "alertas_corregidas": len(duraciones),
        "mttr_horas": round(mean(duraciones), 2) if duraciones else None,
    }


def alertas_abiertas_en(alertas: list[dict], momento: datetime) -> list[dict]:
    abiertas = []
    for alerta in alertas:
        creada = a_fecha(alerta.get("created_at"))
        cierre = cierre_alerta(alerta)
        if creada and creada <= momento and (cierre is None or cierre > momento):
            abiertas.append(alerta)
    return abiertas


def calcular_hallazgos_kloc(
    alertas: list[dict], momento: datetime, lineas: int
) -> dict:
    abiertas = len(alertas_abiertas_en(alertas, momento))
    kloc = lineas / 1000
    return {
        "hallazgos_abiertos": abiertas,
        "kloc": round(kloc, 3),
        "hallazgos_por_kloc": round(abiertas / kloc, 2) if kloc else None,
    }


def motivo_bloqueo(trabajos: list[dict], patron: re.Pattern | None) -> str | None:
    """Devuelve el job o paso fallido que pertenece al quality gate, o None.

    Sin patrón, cualquier job fallido cuenta como bloqueo del quality gate.
    """
    for trabajo in trabajos:
        if trabajo.get("conclusion") != "failure":
            continue
        nombre = trabajo.get("name", "")
        if patron is None or patron.search(nombre):
            return nombre
        for paso in trabajo.get("steps") or []:
            if paso.get("conclusion") == "failure" and patron.search(
                paso.get("name", "")
            ):
                return f"{nombre} / {paso['name']}"
    return None


def calcular_builds(
    ejecuciones: list[dict], bloqueos: dict[int, str], periodo: Periodo
) -> dict:
    completas = [
        e
        for e in ejecuciones
        if ejecucion_completa(e) and periodo.contiene(a_fecha(e.get("created_at")))
    ]
    bloqueadas = [e for e in completas if e["id"] in bloqueos]
    return {
        "builds_total": len(completas),
        "builds_bloqueados": len(bloqueadas),
        "pct_builds_bloqueados": porcentaje(len(bloqueadas), len(completas)),
    }


def calcular_periodo(
    periodo: Periodo,
    prs: list[dict] | None,
    ejecuciones: list[dict] | None,
    bloqueos: dict[int, str],
    alertas: list[dict] | None,
    lineas: int,
) -> dict:
    """Los cuatro indicadores de un periodo. Un dato faltante deja su indicador en None."""
    resultado: dict = {
        "inicio": periodo.inicio.isoformat(),
        "fin": periodo.fin.isoformat(),
    }
    vacio_prs = {"prs_total": None, "prs_escaneados": None, "pct_prs_escaneados": None}
    vacio_builds = {
        "builds_total": None,
        "builds_bloqueados": None,
        "pct_builds_bloqueados": None,
    }
    if prs is not None and ejecuciones is not None:
        resultado.update(calcular_prs_escaneados(prs, ejecuciones, periodo))
    else:
        resultado.update(vacio_prs)
    if alertas is not None:
        resultado.update(calcular_mttr(alertas, periodo))
        resultado.update(calcular_hallazgos_kloc(alertas, periodo.fin, lineas))
    else:
        resultado.update(
            {
                "alertas_corregidas": None,
                "mttr_horas": None,
                "hallazgos_abiertos": None,
                "kloc": round(lineas / 1000, 3),
                "hallazgos_por_kloc": None,
            }
        )
    if ejecuciones is not None:
        resultado.update(calcular_builds(ejecuciones, bloqueos, periodo))
    else:
        resultado.update(vacio_builds)
    return resultado


def evaluar_meta(clave: str, valor: float | None) -> bool | None:
    if valor is None:
        return None
    _, sentido, meta, _ = INDICADORES[clave]
    return valor >= meta if sentido == ">=" else valor <= meta


def severidad(alerta: dict) -> str:
    regla = alerta.get("rule") or {}
    return (
        regla.get("security_severity_level") or regla.get("severity") or "sin severidad"
    )


# --------------------------------------------------------------------------
# Recolección de datos y armado del resultado
# --------------------------------------------------------------------------


def recolectar(
    cliente: ClienteGitHub,
    workflow: str,
    desde: datetime,
    hasta: datetime,
    herramienta: str | None,
    patron: re.Pattern | None,
) -> dict:
    """Descarga los datos de la API. Cada fuente que falla queda en None con un aviso."""
    avisos: list[str] = []
    datos: dict = {"avisos": avisos, "bloqueos": {}}

    try:
        datos["prs"] = cliente.pull_requests(desde)
    except ErrorAPI as exc:
        datos["prs"] = None
        avisos.append(f"No se pudieron leer los pull requests ({exc}).")

    try:
        datos["ejecuciones"] = [
            e
            for e in cliente.ejecuciones(workflow, desde)
            if a_fecha(e.get("created_at")) <= hasta
        ]
    except ErrorAPI as exc:
        datos["ejecuciones"] = None
        if exc.estado == 404:
            # Sin workflow de CI ningún PR pudo ser escaneado: cuenta como 0 ejecuciones.
            datos["ejecuciones"] = []
            avisos.append(
                f"El workflow '{workflow}' no existe en el repositorio: ningún PR del periodo "
                "fue escaneado y no hay builds que medir."
            )
        else:
            avisos.append(
                f"No se pudieron leer las ejecuciones de '{workflow}' ({exc})."
            )

    for ejecucion in datos["ejecuciones"] or []:
        if ejecucion_completa(ejecucion) and ejecucion["conclusion"] == "failure":
            try:
                motivo = motivo_bloqueo(cliente.trabajos(ejecucion["id"]), patron)
            except ErrorAPI as exc:
                motivo = None
                avisos.append(
                    f"No se pudieron leer los jobs de la ejecución {ejecucion['id']} ({exc})."
                )
            if motivo:
                datos["bloqueos"][ejecucion["id"]] = motivo

    try:
        datos["alertas"] = cliente.alertas(herramienta)
    except ErrorAPI as exc:
        datos["alertas"] = None
        if exc.estado == 404 and "no analysis found" in exc.mensaje.lower():
            avisos.append(
                "Code Scanning todavía no tiene análisis (falta subir el SARIF de Semgrep "
                "desde el CI): sin datos de MTTR ni de hallazgos."
            )
        elif exc.estado in (403, 404):
            avisos.append(
                "No hay acceso a las alertas de Code Scanning: verifique que Code Scanning "
                f"esté habilitado y que el token tenga el permiso security-events: read ({exc})."
            )
        else:
            avisos.append(f"No se pudieron leer las alertas de Code Scanning ({exc}).")
    return datos


def construir_resultado(
    datos: dict,
    contador: ContadorLineas,
    repo: str,
    workflow: str,
    hasta: datetime,
    semanas: int,
) -> dict:
    total = Periodo(hasta - timedelta(weeks=semanas), hasta)
    argumentos = (
        datos["prs"],
        datos["ejecuciones"],
        datos["bloqueos"],
        datos["alertas"],
    )
    evolucion = [
        {
            "periodo": f"semana {i}",
            **calcular_periodo(p, *argumentos, contador.lineas_en(p.fin)),
        }
        for i, p in enumerate(periodos_semanales(hasta, semanas), start=1)
    ]
    resumen = {
        "periodo": "total",
        **calcular_periodo(total, *argumentos, contador.lineas_en(hasta)),
    }

    kpis = {}
    for clave, (nombre, sentido, meta, unidad) in INDICADORES.items():
        kpis[clave] = {
            "nombre": nombre,
            "valor": resumen[clave],
            "meta": f"{sentido} {meta:g}{unidad and ' ' + unidad}",
            "cumple": evaluar_meta(clave, resumen[clave]),
        }

    avisos = list(datos["avisos"])
    if contador.aviso:
        avisos.append(contador.aviso)
    abiertas = alertas_abiertas_en(datos["alertas"] or [], hasta)
    por_severidad: dict[str, int] = {}
    for alerta in abiertas:
        por_severidad[severidad(alerta)] = por_severidad.get(severidad(alerta), 0) + 1

    return {
        "generado": datetime.now(UTC).isoformat(timespec="seconds"),
        "repositorio": repo,
        "workflow": workflow,
        "periodo": {
            "desde": total.inicio.isoformat(),
            "hasta": hasta.isoformat(),
            "semanas": semanas,
        },
        "kpis": kpis,
        "resumen": resumen,
        "evolucion_semanal": evolucion,
        "detalle": {
            "prs_no_escaneados": resumen.get("prs_no_escaneados", []),
            "builds_bloqueados": [
                {"id_ejecucion": id_ejecucion, "motivo": motivo}
                for id_ejecucion, motivo in sorted(datos["bloqueos"].items())
            ],
            "hallazgos_abiertos_por_severidad": por_severidad,
            "kloc_metodo": "historial de git"
            if contador.usa_git
            else "directorio actual",
        },
        "avisos": avisos,
    }


# --------------------------------------------------------------------------
# Exportación
# --------------------------------------------------------------------------


def exportar_json(resultado: dict, ruta: Path) -> None:
    with ruta.open("w", encoding="utf-8") as archivo:
        json.dump(resultado, archivo, ensure_ascii=False, indent=2)
        archivo.write("\n")


def exportar_csv(resultado: dict, ruta: Path) -> None:
    """Una fila por semana y una fila final con el total del periodo."""
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(
            archivo, fieldnames=COLUMNAS_CSV, extrasaction="ignore"
        )
        escritor.writeheader()
        for fila in [*resultado["evolucion_semanal"], resultado["resumen"]]:
            escritor.writerow(
                {c: "" if fila.get(c) is None else fila[c] for c in COLUMNAS_CSV}
            )


def sparkline(valores: list[float | None]) -> str:
    """Mini gráfico de texto; '·' marca las semanas sin datos."""
    numeros = [v for v in valores if v is not None]
    if not numeros:
        return "sin datos"
    minimo, maximo = min(numeros), max(numeros)
    tramos = len(BLOQUES_SPARKLINE) - 1
    caracteres = []
    for valor in valores:
        if valor is None:
            caracteres.append("·")
        elif maximo == minimo:
            caracteres.append(BLOQUES_SPARKLINE[tramos // 2])
        else:
            caracteres.append(
                BLOQUES_SPARKLINE[round((valor - minimo) / (maximo - minimo) * tramos)]
            )
    return "".join(caracteres)


def _formatear(clave: str, fila: dict) -> str:
    valor = fila.get(clave)
    if valor is None:
        return "—"
    if clave == "pct_prs_escaneados":
        return f"{valor:.1f} % ({fila['prs_escaneados']}/{fila['prs_total']})"
    if clave == "pct_builds_bloqueados":
        return f"{valor:.1f} % ({fila['builds_bloqueados']}/{fila['builds_total']})"
    if clave == "mttr_horas":
        return f"{valor / 24:.1f} días ({fila['alertas_corregidas']} corregidas)"
    return f"{valor:.2f} ({fila['hallazgos_abiertos']} en {fila['kloc']:.2f} KLOC)"


def _estado(cumple: bool | None) -> str:
    return {True: "✅ Cumple", False: "⚠️ No cumple"}.get(cumple, "➖ Sin datos")


def generar_markdown(resultado: dict) -> str:
    periodo = resultado["periodo"]
    desde = a_fecha(periodo["desde"])
    hasta = a_fecha(periodo["hasta"])
    evolucion = resultado["evolucion_semanal"]
    lineas = [
        f"## KPIs de seguridad: {resultado['repositorio']}",
        "",
        (
            f"Periodo: **{desde:%Y-%m-%d} → {hasta:%Y-%m-%d}** ({periodo['semanas']} semanas)"
            f" · Workflow analizado: `{resultado['workflow']}`"
            f" · Generado: {resultado['generado']}"
        ),
        "",
        "| Indicador | Valor del periodo | Meta | Estado | Evolución semanal |",
        "|---|---|---|---|---|",
    ]
    for clave, kpi in resultado["kpis"].items():
        meta = (
            kpi["meta"].replace(" h", " h (7 días)")
            if clave == "mttr_horas"
            else kpi["meta"]
        )
        lineas.append(
            f"| {kpi['nombre']} | {_formatear(clave, resultado['resumen'])} | {meta} | "
            f"{_estado(kpi['cumple'])} | `{sparkline([s[clave] for s in evolucion])}` |"
        )
    lineas += [
        "",
        "### Evolución semanal",
        "",
        "| Semana | PRs escaneados | MTTR | Hallazgos por KLOC | Builds bloqueados |",
        "|---|---|---|---|---|",
    ]
    for semana in evolucion:
        periodo_semana = Periodo(a_fecha(semana["inicio"]), a_fecha(semana["fin"]))
        celdas = " | ".join(_formatear(clave, semana) for clave in INDICADORES)
        lineas.append(f"| {periodo_semana.etiqueta()} | {celdas} |")

    detalle = resultado["detalle"]
    if detalle["hallazgos_abiertos_por_severidad"]:
        severidades = ", ".join(
            f"{nombre}: {cantidad}"
            for nombre, cantidad in sorted(
                detalle["hallazgos_abiertos_por_severidad"].items()
            )
        )
        lineas += ["", f"**Hallazgos abiertos por severidad:** {severidades}"]
    if detalle["prs_no_escaneados"]:
        lineas += [
            "",
            "**PRs sin escaneo:** "
            + ", ".join(f"#{n}" for n in detalle["prs_no_escaneados"]),
        ]
    if resultado["avisos"]:
        lineas += ["", "### Avisos", ""] + [
            f"- {aviso}" for aviso in resultado["avisos"]
        ]
    lineas += [
        "",
        "<details><summary>Cómo se calcula cada indicador</summary>",
        "",
        (
            "- **PRs escaneados:** PRs creados en el periodo con al menos una ejecución"
            " completada (éxito o fallo) del workflow de CI sobre su rama o commit."
        ),
        (
            "- **MTTR:** promedio del tiempo entre la creación y la corrección de las alertas"
            " de Code Scanning corregidas en el periodo. Las alertas descartadas no cuentan."
        ),
        (
            "- **Hallazgos por KLOC:** alertas abiertas al cierre del periodo por cada 1000"
            f" líneas no vacías de código (método: {detalle['kloc_metodo']})."
        ),
        (
            "- **Builds bloqueados:** ejecuciones completadas del workflow de CI que fallaron"
            " en un job o paso del quality gate, sobre el total de ejecuciones completadas."
        ),
        "",
        "</details>",
        "",
    ]
    return "\n".join(lineas)


# --------------------------------------------------------------------------
# Línea de comandos
# --------------------------------------------------------------------------


def _fecha_limite(texto: str | None) -> datetime:
    if not texto:
        return datetime.now(UTC).replace(microsecond=0)
    if len(texto) == 10:  # YYYY-MM-DD: fin de ese día en UTC
        dia = datetime.strptime(texto, "%Y-%m-%d").date()
        return datetime.combine(dia, time(23, 59, 59), tzinfo=UTC)
    return a_fecha(texto)


def construir_parser() -> argparse.ArgumentParser:
    entorno = os.environ.get
    parser = argparse.ArgumentParser(
        description="Calcula los KPIs de seguridad de MediTurno con la API de GitHub."
    )
    parser.add_argument(
        "--repo", default=entorno("GITHUB_REPOSITORY"), help="dueño/repositorio"
    )
    parser.add_argument("--api", default=entorno("GITHUB_API_URL", API_POR_DEFECTO))
    parser.add_argument(
        "--workflow",
        default=entorno("KPI_WORKFLOW", WORKFLOW_POR_DEFECTO),
        help="Archivo o id del workflow de CI (por defecto, ci.yml).",
    )
    parser.add_argument(
        "--semanas",
        type=int,
        default=entorno("KPI_SEMANAS") or SEMANAS_POR_DEFECTO,  # argparse aplica int()
        help="Semanas a analizar (por defecto, 8).",
    )
    parser.add_argument(
        "--hasta", help="Fin del periodo: YYYY-MM-DD o ISO 8601 (por defecto, ahora)."
    )
    parser.add_argument(
        "--patron-quality-gate",
        default=entorno("KPI_PATRON_QUALITY_GATE", PATRON_QUALITY_GATE_POR_DEFECTO),
        help="Expresión regular de los jobs o pasos del quality gate; vacía = cualquier fallo.",
    )
    parser.add_argument(
        "--herramienta",
        default=entorno("KPI_HERRAMIENTA") or None,
        help="Solo alertas de esta herramienta de Code Scanning (por ejemplo, Semgrep OSS).",
    )
    parser.add_argument(
        "--codigo",
        type=Path,
        default=Path("."),
        help="Raíz del código para contar KLOC.",
    )
    parser.add_argument(
        "--extensiones",
        default=",".join(EXTENSIONES_POR_DEFECTO),
        help="Extensiones contadas como código, separadas por comas.",
    )
    parser.add_argument("--salida", type=Path, default=SALIDA_POR_DEFECTO)
    parser.add_argument(
        "--markdown", action="store_true", help="Genera también kpis.md."
    )
    return parser


def main(argumentos: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argumentos)
    if not args.repo or "/" not in args.repo:
        print(
            "Error: indique --repo dueño/repositorio o defina GITHUB_REPOSITORY.",
            file=sys.stderr,
        )
        return 1
    if args.semanas < 1:
        print("Error: --semanas debe ser al menos 1.", file=sys.stderr)
        return 1
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print(
            "Aviso: sin GITHUB_TOKEN la API limita las consultas y no muestra las alertas "
            "de Code Scanning.",
            file=sys.stderr,
        )
    patron = re.compile(args.patron_quality_gate) if args.patron_quality_gate else None
    hasta = _fecha_limite(args.hasta)
    desde = hasta - timedelta(weeks=args.semanas)

    cliente = ClienteGitHub(args.repo, token, args.api)
    try:
        datos = recolectar(
            cliente, args.workflow, desde, hasta, args.herramienta, patron
        )
    except requests.RequestException as exc:
        print(f"Error de red al consultar la API de GitHub: {exc}", file=sys.stderr)
        return 1
    if datos["prs"] is None:
        print(f"Error: {datos['avisos'][0]}", file=sys.stderr)
        return 1

    extensiones = [
        e if e.startswith(".") else f".{e}" for e in args.extensiones.split(",") if e
    ]
    contador = ContadorLineas(args.codigo.resolve(), extensiones)
    resultado = construir_resultado(
        datos, contador, args.repo, args.workflow, hasta, args.semanas
    )

    args.salida.mkdir(parents=True, exist_ok=True)
    archivos = [args.salida / "kpis.json", args.salida / "kpis.csv"]
    exportar_json(resultado, archivos[0])
    exportar_csv(resultado, archivos[1])
    if args.markdown:
        archivos.append(args.salida / "kpis.md")
        archivos[-1].write_text(generar_markdown(resultado), encoding="utf-8")

    for kpi in resultado["kpis"].values():
        valor = "sin datos" if kpi["valor"] is None else f"{kpi['valor']:g}"
        print(f"{kpi['nombre']}: {valor} (meta {kpi['meta']})")
    for aviso in resultado["avisos"]:
        print(f"Aviso: {aviso}")
    for archivo in archivos:
        print(f"Generado: {archivo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
