# Automatización CI/CD con Semgrep

## Diseño del pipeline

El flujo se ejecuta en cada Pull Request hacia `main` y en cada push a las ramas de integración. El job final `quality-gate` consolida los resultados y debe ser un check requerido en las reglas de `main`.

```mermaid
flowchart LR
  A[Pull Request] --> B[Build: Python 3.12 + Docker]
  B --> C[pytest: pruebas funcionales y suite de abuso]
  B --> D[Semgrep: reglas propias + p/python]
  B --> E[Gitleaks: secretos]
  A --> F[Dependency Review: dependencias nuevas]
  D --> G[SARIF en Security / Code scanning]
  D --> H[Recomendador Elkin: comentario del PR]
  C --> I{Quality gate}
  E --> I
  F --> I
  G --> I
  H --> I
  I -->|Checks requeridos exitosos| J[Merge permitido]
  I -->|Falla o severidad alta/crítica| K[Merge bloqueado]
```

| Etapa | Herramienta | Motivo |
|---|---|---|
| Build | Python 3.12, `compileall`, Docker | Reproduce el runtime fijado y detecta errores de sintaxis y empaquetado. |
| Tests | pytest y `tests/security/` | Comprueba comportamiento y abuso de controles antes de integrar. |
| SAST | Semgrep, reglas del proyecto y `p/python` | Detecta patrones inseguros con feedback por línea; el reporte SARIF queda en Security / Code scanning. |
| Secretos | Gitleaks | Busca credenciales expuestas tanto en los archivos como en el historial disponible. |
| Dependencias | Dependency Review | Bloquea PRs que agreguen dependencias con vulnerabilidades conocidas altas o críticas. |
| Capacitación | `training/recomendar.py` de Elkin | Traduce hallazgos SARIF a módulos de aprendizaje y los deja en el PR. |
| Gate | Job requerido | Impide el merge cuando una comprobación obligatoria falla o un hallazgo cruza el umbral. |

## Política del quality gate

- **Bloquean el merge:** vulnerabilidades críticas y altas (CVSS ≥ 7.0), reglas Semgrep con severidad `ERROR`, pruebas fallidas, secretos detectados y dependencias nuevas con severidad `high` o `critical`.
- **No bloquean automáticamente:** hallazgos medios/bajos; se registran en Code Scanning, se asignan al equipo y deben tener fecha de corrección. Se puede elevar el umbral tras revisar el volumen inicial.
- El job `quality-gate` es requerido junto con `build`, `tests`, `semgrep` y `gitleaks`. Un check omitido obligatorio también bloquea.
- Code Scanning debe estar habilitado para el repositorio. El upload usa `security-events: write` y publica SARIF bajo la categoría `semgrep`.

### Falsos positivos y `nosemgrep`

Primero se intenta corregir el código o acotar la regla. Si el hallazgo no es aplicable, se permite una supresión localizada con una justificación comprobable en la misma línea, por ejemplo:

```python
consulta = plantilla_fija  # nosemgrep: regla-ejemplo -- justificación: la plantilla proviene de una constante, no de entrada externa
```

`tools/check_nosemgrep.py` rechaza cualquier `nosemgrep` que no incluya `justificación: ...`. La revisión del PR debe confirmar alcance mínimo, contexto y, si procede, issue de seguimiento. No se aceptan supresiones globales de directorios o reglas.

## Protección de `main`

En GitHub: activar protección de rama (o ruleset) para `main`, exigir PR, al menos una aprobación distinta del autor, resolver conversaciones, exigir checks antes del merge y seleccionar `Quality gate requerido`, `Build de aplicación e imagen`, `Pruebas funcionales y suite de seguridad (Andy)`, `Semgrep y SARIF` y `Detección de secretos (Gitleaks)`. Desactivar force-push y borrado de la rama. Para este ejercicio, no permitir bypass de reglas a colaboradores ordinarios. La configuración del servidor debe revisarse porque no se almacena en el YAML del workflow.

## Evidencia antes y después

La columna «Antes» corresponde al baseline de laboratorio intencionalmente vulnerable; «Después» corresponde a la rama `fix/alejo-secure-cicd`. Son defectos sembrados para el ejercicio, no incidentes reales. Actualizar el estado y la ruta concreta con el SARIF de la ejecución que se adjunte al informe.

| Hallazgo | CWE | Severidad | Archivo | Antes | Después |
|---|---|---|---|---|---|
| SQL construido con f-string | CWE-89 | Alta | `app/__init__.py` | Abierto; `mediturno.sqlite-fstring-query` | Corregido: consulta parametrizada |
| HTML refleja búsqueda sin escape | CWE-79 | Alta | `app/__init__.py` | Abierto; salida HTML construida directamente | Corregido: autoescape de plantillas |
| Clave de sesión literal en código | CWE-798 | Alta | `app/__init__.py` | Abierto; secreto de demo embebido | Corregido: secreto obligatorio por entorno |
| Ruta de archivo controlada por usuario | CWE-22 | Alta | `app/__init__.py` | Abierto; recorrido de directorios posible | Corregido: resolución confinada a uploads |
| Contraseña con MD5 | CWE-327 | Alta | `app/__init__.py` | Abierto; `mediturno.md5-password` | Corregido: scrypt con hash seguro |
| URL de solicitud controlada por usuario | CWE-918 | Alta | `app/__init__.py` | Abierto; `mediturno.untrusted-requests-get` | Corregido: destino fijo/permitido |
| Acceso a citas y paneles sin rol/propiedad | CWE- broken access control (CWE-862/CWE-639) | Alta | `app/__init__.py` | Abierto; IDOR y falta de autorización | Corregido: sesión, rol y propiedad comprobados |
| Contraseña escrita en logs | CWE-532 | Alta | `app/__init__.py` | Abierto; el logger recibe la contraseña | Corregido: no se registran credenciales |

Evidencia ejecutable de reglas: los casos `# ruleid:` y `# ok:` están en `semgrep-rules/unsafe-sql_test.py` y se validan con `semgrep --test semgrep-rules/`. El SARIF de CI proporciona regla, CWE, severidad y ubicación para sustituir las referencias de baseline por líneas exactas.

## Anexo técnico: replicación

Requisitos: Python 3.12, Docker, Semgrep, Gitleaks y pytest. Desde la raíz:

```bash
python -m venv .venv
source .venv/bin/activate             # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
semgrep --test semgrep-rules/
python tools/check_nosemgrep.py
pytest -q
semgrep scan --config semgrep-rules/ --config p/python --sarif --output semgrep.sarif --metrics=off .
python tools/sarif_summary.py semgrep.sarif
python tools/quality_gate.py semgrep.sarif
gitleaks dir .
docker build -t med-turno:local .
docker run --rm -p 5000:5000 -e FLASK_SECRET_KEY='cambiar-por-secreto-seguro' med-turno:local
```

En GitHub Actions, `ci.yml` ejecuta esos controles en Linux y sube SARIF a la pestaña **Security → Code scanning**. Para hacer el gate obligatorio, seleccionar los checks indicados en Settings → Rules → Rulesets (o Branches → Branch protection rules). El token del recomendador debe ser `GITHUB_TOKEN` con permiso de escritura de comentarios en PR; el workflow limita dicho permiso al job de capacitación.
