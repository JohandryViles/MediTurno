# OWASP SAMM y métricas

Responsable: **Johandry**. Esta carpeta contiene la evaluación de madurez OWASP SAMM v2 de MediTurno, la hoja de ruta de mejora y el motor de KPIs de seguridad que alimenta el ciclo de mejora continua.

## Contenido

| Ruta | Qué es |
|---|---|
| `analisis/01_caso_mediturno.md` | Descripción del caso: clínica, aplicación, perfil de riesgo, equipo, roles, alcance y tecnología |
| `analisis/02_samm_v2.md` | Explicación de SAMM v2: 5 funciones, 15 prácticas con 2 streams, 3 niveles y puntuación |
| `analisis/03_evaluacion_as_is_to_be.md` | Evaluación actual y objetivo, prácticas priorizadas y su justificación |
| `analisis/04_hoja_de_ruta.md` | Hoja de ruta en 3 fases vinculada al trabajo de cada integrante, con metas de KPI |
| `datos/evaluacion_mediturno.json` | **Fuente única** de la evaluación: las 90 preguntas con su respuesta actual, de Fase 1, de Fase 2 y objetivo, y su justificación |
| `samm_score.py` | Calculadora SAMM: puntajes por stream, práctica y función, y gráfico radar |
| `exportar_toolbox.py` | Vuelca la evaluación en la SAMM Toolbox oficial (Excel) |
| `kpis.py` | Motor de KPIs: consulta la API de GitHub y exporta JSON, CSV y Markdown |
| `toolbox/SAMM_Toolbox_v2.2_oficial.xlsx` | Plantilla oficial de OWASP, sin modificar ([owaspsamm/core v2.2.0](https://github.com/owaspsamm/core/releases/tag/v2.2.0)) |
| `toolbox/MediTurno_SAMM_Toolbox_v2.2.xlsx` | **Anexo:** la Toolbox llena con la evaluación de MediTurno |
| `salida/` | Resultados generados: `puntajes_samm.json`, `puntajes_samm.csv`, `radar_samm.png` y `reporte_samm.md` |
| `tests/` | Pruebas de las tres herramientas (`python -m pytest samm/tests`) |

El workflow programado está en `.github/workflows/kpis.yml`.

## Uso

Instala las dependencias desde la raíz del repositorio:

```bash
pip install -r requirements.txt
```

### Calculadora SAMM

```bash
python samm/samm_score.py --markdown
```

Lee `samm/datos/evaluacion_mediturno.json` y escribe en `samm/salida/` los puntajes (JSON y CSV), el radar `radar_samm.png` y el reporte `reporte_samm.md`. Opciones:

- `--entrada respuestas.csv`: lee otra evaluación en JSON o CSV.
- `--salida carpeta/`: cambia la carpeta de resultados.
- `--sin-grafico`: no genera el radar.

**Formato de las respuestas.** Un registro por pregunta con las columnas `id`, `actual` y `objetivo` (obligatorias), `fase1` y `fase2` (opcionales) y cualquier columna de texto, como `justificacion_actual`. El `id` usa el formato de la Toolbox (`G-SM-A-1-1`: función, práctica, stream, nivel y número de pregunta). Los valores son 0, 0.25, 0.5 o 1. El CSV puede venir de Excel con `;` como separador y coma decimal.

**Fórmula (SAMM v2):** stream = suma de sus 3 niveles; práctica = promedio de sus 2 streams; función = promedio de sus 3 prácticas; global = promedio de las 5 funciones. Los resultados coinciden con la hoja *Scorecard* de la Toolbox abierta en Excel.

### Toolbox oficial (anexo en Excel)

```bash
python samm/exportar_toolbox.py
```

Escribe la respuesta actual y su justificación en la hoja *Interview* y las respuestas de Fase 1, Fase 2 y objetivo en la hoja *Roadmap*. Excel recalcula los puntajes y los gráficos al abrir el archivo.

La plantilla v2.2.0 publicada por OWASP trae un vínculo externo roto: apunta a una copia local del autor y su relación interna no coincide. Por eso Excel no la abre por automatización y puede pedir "reparar" el archivo. El exportador quita ese vínculo y los nombres que dependen de él, sin afectar las listas desplegables ni los cálculos.

### KPIs de seguridad

```bash
# Bash
GITHUB_TOKEN=$(gh auth token) python samm/kpis.py --repo JohandryViles/MediTurno --markdown
```

```powershell
# PowerShell
$env:GITHUB_TOKEN = gh auth token
python samm/kpis.py --repo JohandryViles/MediTurno --markdown
```

Calcula, para las últimas 8 semanas (`--semanas`) y para cada semana:

| KPI | Cómo se calcula | Meta |
|---|---|---|
| % de PRs escaneados | PRs creados en el periodo con al menos una ejecución completada del workflow de CI | ≥ 95 % |
| MTTR | Tiempo medio entre la apertura y la corrección de las alertas de Code Scanning corregidas en el periodo | ≤ 7 días |
| Hallazgos por KLOC | Alertas abiertas al cierre del periodo por cada 1000 líneas no vacías de código (`.py`, `.html`, `.js`) | ≤ 2 |
| % de builds bloqueados | Ejecuciones del CI que fallaron en un job o paso del quality gate, sobre las ejecuciones completadas | ≤ 20 % |

Con un clon completo de Git, las KLOC de cada semana se miden sobre la versión del código de esa semana. Si falta una fuente de datos (por ejemplo, todavía no existe `ci.yml` o Code Scanning no tiene análisis), el KPI aparece como "sin datos" y el motivo se explica en los avisos.

Variables de entorno: `GITHUB_TOKEN` (o `GH_TOKEN`), `GITHUB_REPOSITORY`, `KPI_WORKFLOW` (por defecto `ci.yml`), `KPI_SEMANAS`, `KPI_PATRON_QUALITY_GATE` (expresión regular con los nombres de jobs o pasos del quality gate; vacía = cualquier fallo) y `KPI_HERRAMIENTA` (para filtrar las alertas de una sola herramienta).

### Workflow semanal

`.github/workflows/kpis.yml` se ejecuta **cada lunes a las 13:00 UTC** (08:00 en Ecuador) y también a mano desde la pestaña *Actions* (*Run workflow*). Corre `kpis.py`, publica el reporte en Markdown en el resumen del job y guarda JSON, CSV y Markdown como artefacto durante 90 días. Solo tiene permisos de lectura.

Para que los cuatro KPI tengan datos, el pipeline de CI debe cumplir lo que indica la sección 4.8 de la hoja de ruta: llamarse `ci.yml`, subir el SARIF de Semgrep a Code Scanning y nombrar el job o paso del quality gate.

## Pruebas

```bash
python -m pytest samm/tests
```

Cubren la fórmula de SAMM, la lectura de JSON y CSV, las validaciones, el radar, el reporte, la exportación a la Toolbox (incluida la conversión de textos a puntajes con las tablas de la propia Toolbox), el cálculo de los cuatro KPI y la paginación de la API sin conexión a la red. También verifican que la evaluación de MediTurno sea coherente: ninguna respuesta sin justificar, ninguna fase que retroceda y entre 4 y 5 prácticas priorizadas.

## Licencia de la Toolbox

OWASP SAMM y su Toolbox se distribuyen bajo la licencia [Creative Commons Attribution-ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/). La hoja *Attribution and License* de ambos archivos Excel conserva la atribución original.
