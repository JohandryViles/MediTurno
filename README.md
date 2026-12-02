# Trabajo final de Ciclos de desarrollo de software seguro

## Nombres

- Johandry Viles
- Robert Garcia
- Andy Garcia
- Elkin Delgado

## Proyecto final 4.6: Plan de mejora continua con seguridad integrada

### Caso de estudio (creado desde cero)

MediTurno es una aplicación web ficticia para agendar citas en una clínica pequeña. Tiene estos módulos:

- Registro e inicio de sesión de pacientes.
- Agenda de citas.
- Panel del médico.
- Panel del administrador.

## Tecnologías

- Python 3.12
- Flask
- SQLite (incluido en Python)
- pytest
- GitHub Actions
- Semgrep
- Gitleaks

## Preparación y ejecución

1. Crea y activa un entorno virtual con Python 3.12:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

2. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

3. Inicia la aplicación:

   ```bash
   python app.py
   ```

Abre <http://127.0.0.1:5000/> en el navegador. La aplicación está en construcción; los módulos descritos todavía están pendientes de implementar.

La conexión a SQLite está preparada en `app.py` y la base de datos se creará en `instance/` cuando se necesite. Para ejecutar las pruebas que agregue el equipo, usa `pytest`. Para analizar el código, usa `semgrep scan --config auto`.

Gitleaks se instala por separado; consulta sus [instrucciones oficiales de instalación](https://github.com/gitleaks/gitleaks#installing). Una vez instalado, puedes revisar los archivos con `gitleaks dir .`. GitHub Actions está disponible en GitHub; los flujos de automatización quedan pendientes para el equipo.

## Configuración de Seguridad Local (Pre-commit)

Antes de realizar cualquier `commit`, cada integrante debe instalar los hooks de validación local (*Shift-Left*):

```bash
# 1. Instalar herramientas de desarrollo
pip install pre-commit

# 2. Activar los hooks en el repositorio local
pre-commit install

# 3. Ejecutar validación manual sobre todos los archivos
pre-commit run --all-files
Los hooks detectan llaves privadas y archivos grandes, aplican Ruff como linter y formatter, buscan secretos con Gitleaks y ejecutan Semgrep con `semgrep-rules/` si existe o con `p/python` como ruleset base. En Windows nativo, si Semgrep no est? instalado, el hook muestra un aviso visible; ejecuta el an?lisis en Linux o CI para obtener esa cobertura.
