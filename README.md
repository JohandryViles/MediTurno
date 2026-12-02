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
   python -m flask --app app:app run
   ```

Abre <http://127.0.0.1:5000/> en el navegador. La rama `feature/alejo-secure-cicd` contiene un baseline vulnerable solo para la práctica; no debe desplegarse. Usa `fix/alejo-secure-cicd` para la versión corregida y la demostración de un quality gate aprobado.

La aplicación Flask está en `app/` y crea la base SQLite en `instance/` al recibir la primera solicitud. `data/usuarios_demo.csv` contiene credenciales ficticias solo para desarrollo y pruebas; reemplázalas y usa `FLASK_SECRET_KEY` desde un gestor de secretos en cualquier entorno compartido. Para ejecutar la suite usa `pytest -q`; para validar las reglas propias, `semgrep --test semgrep-rules/`.

Gitleaks se instala por separado; consulta sus [instrucciones oficiales de instalación](https://github.com/gitleaks/gitleaks#installing). Una vez instalado, puedes revisar los archivos con `gitleaks dir .`. El workflow `.github/workflows/ci.yml` ejecuta build, tests, Semgrep/SARIF, Gitleaks, revisión de dependencias y el job del recomendador de capacitación. El servidor debe tener el check `Quality gate requerido` configurado como obligatorio en `main`.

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
