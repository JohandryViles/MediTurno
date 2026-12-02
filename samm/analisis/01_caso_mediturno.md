# 1. Descripción del caso: MediTurno

> Caso de estudio ficticio creado desde cero para el proyecto final 4.6, *Plan de mejora continua con seguridad integrada*.

## 1.1 La clínica

La **Clínica MediTurno** es una clínica ambulatoria pequeña y ficticia ubicada en Ecuador. Tiene seis médicos de consulta externa (medicina general, pediatría, ginecología y odontología), dos recepcionistas y una persona de administración. Atiende unas 150 citas por semana.

Hoy los pacientes piden turno por teléfono o por mensajería y la recepción anota las citas en una hoja de cálculo compartida. Ese proceso causa citas duplicadas, pacientes que no llegan sin aviso y poca trazabilidad de quién vio o cambió cada dato. Por eso la dirección decidió construir una aplicación web propia de agenda de citas: **MediTurno**.

## 1.2 La aplicación

MediTurno es una aplicación web con cuatro módulos:

| Módulo | Usuarios | Qué hace | Datos que maneja |
|---|---|---|---|
| Registro e inicio de sesión | Pacientes | Crear la cuenta, iniciar sesión y recuperar la contraseña | Cédula, nombres, fecha de nacimiento, teléfono, correo y contraseña (hash) |
| Agenda de citas | Pacientes y recepción | Buscar especialidad y médico, reservar, cancelar y reprogramar citas | Fecha y hora, especialidad, médico y **motivo de consulta** |
| Panel del médico | Médicos | Ver la agenda del día, marcar la asistencia y registrar observaciones breves | Lista de pacientes del día y **observaciones de la consulta** |
| Panel del administrador | Administración | Gestionar médicos, horarios, especialidades y cuentas; ver reportes | Todas las anteriores y los roles de usuario |

El motivo de consulta, la especialidad y las observaciones del médico revelan información sobre la salud del paciente. En Ecuador, la **Ley Orgánica de Protección de Datos Personales (LOPDP, 2021)** clasifica los datos relativos a la salud como **datos sensibles** y exige medidas de seguridad técnicas y organizativas adecuadas al riesgo. Por eso la seguridad es crítica en este caso y se puede justificar con facilidad.

## 1.3 Perfil de riesgo de la aplicación

Para clasificar la aplicación se usó un cuestionario simple, como pide la actividad 1 del stream *Application Risk Profile* de SAMM:

| Pregunta | Respuesta | Nivel |
|---|---|---|
| ¿Qué datos maneja? | Personales y de salud (sensibles según la LOPDP) | Alto |
| ¿Está expuesta a Internet? | Sí, los pacientes se registran desde cualquier lugar | Alto |
| ¿Quiénes la usan? | Pacientes externos y personal interno con tres roles | Medio |
| ¿Qué pasa si se filtran los datos? | Sanción legal, daño a la reputación y daño a los pacientes | Alto |
| ¿Qué pasa si deja de funcionar? | La recepción puede volver al teléfono por unas horas | Medio |
| ¿Qué pasa si alguien altera una cita? | Pacientes sin atención y médicos con la agenda equivocada | Medio |

**Clasificación: riesgo alto.** La confidencialidad de los datos de salud y el control de acceso entre roles son la prioridad.

### Apetito de riesgo

La dirección de la clínica (dueña del riesgo) define este apetito de riesgo:

- **Tolerancia muy baja** a la exposición de datos de salud o de identificación, y al acceso de un usuario a datos de otro (IDOR, escalada de privilegios).
- **Tolerancia baja** a los secretos expuestos y a las dependencias con vulnerabilidades conocidas en producción.
- **Tolerancia media** a la indisponibilidad breve de la agenda, porque existe el canal telefónico como respaldo.
- **Tolerancia alta** a los defectos visuales o de usabilidad que no afectan datos ni accesos.

## 1.4 El equipo de desarrollo y sus roles

El equipo tiene cuatro integrantes. Cada uno es responsable de una pieza del ciclo de mejora continua en seguridad y todos trabajan en un solo repositorio:

| Integrante | Rol en el proyecto | Pieza del ciclo | Responsable de |
|---|---|---|---|
| Alejo | DevSecOps: aplicación y pipeline | CI/CD con Semgrep | `app/`, `semgrep-rules/`, `tools/sarif_summary.py`, `.github/workflows/ci.yml`, `Dockerfile` |
| Andy | Calidad y seguridad Shift-Left | Shift-Left y lecciones aprendidas | `tests/security/`, `.pre-commit-config.yaml`, plantillas de PR e issues, `tools/lecciones_to_issues.py` |
| Elkin | Capacitación | Capacitación | `training/` |
| Johandry | Gobierno de seguridad | OWASP SAMM y métricas | `samm/`, `.github/workflows/kpis.yml` |

Además, en la hoja de ruta se crea el rol de **Security Champion**. Lo ocupa un integrante distinto en cada fase y se encarga de revisar los PR con la plantilla de seguridad y de llevar las lecciones a la capacitación.

En la organización ficticia también participan la **dirección de la clínica**, que aprueba el apetito de riesgo y la hoja de ruta, y la **administración**, que define los usuarios y roles del sistema.

### Reglas de trabajo

- Cada integrante trabaja en su propia rama (`feature/<nombre>-<tema>`).
- Todo cambio entra por Pull Request y lo revisa otro integrante.
- Nada se integra a `main` si el pipeline falla.

## 1.5 Alcance

**Dentro del alcance**

- La aplicación MediTurno (los cuatro módulos) y su ciclo de desarrollo: repositorio, revisiones, pipeline de CI/CD, pruebas, capacitación y métricas.
- La evaluación OWASP SAMM de **una aplicación y un equipo**.

**Fuera del alcance**

- La infraestructura de producción real (servidores, red y copias de seguridad). La aplicación se ejecuta localmente o en un contenedor.
- La integración con sistemas externos: historia clínica electrónica, facturación, pagos y mensajería.
- Aplicaciones móviles.

## 1.6 Tecnología

| Tecnología | Uso | Papel en la seguridad |
|---|---|---|
| Python 3.12 | Lenguaje de la aplicación y de las herramientas | Versión con soporte de seguridad vigente |
| Flask | Framework web | Sesiones firmadas y plantillas con escape automático |
| SQLite | Base de datos | Consultas parametrizadas para prevenir SQLi |
| pytest | Pruebas | Pruebas de seguridad en `tests/security/` (IDOR, SQLi, XSS, sesión, roles) |
| GitHub Actions | CI/CD | Pipeline que bloquea la integración si falla (`ci.yml`) y KPIs semanales (`kpis.yml`) |
| Semgrep | Análisis estático (SAST) | Reglas propias en `semgrep-rules/` y resultados SARIF en Code Scanning |
| Gitleaks | Detección de secretos | En pre-commit y en el pipeline |
| Docker | Empaquetado | Build reproducible de la aplicación |
| OWASP SAMM Toolbox v2.2 | Evaluación de madurez | Evaluación actual y objetivo (`samm/toolbox/`) |
