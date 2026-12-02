# 3. Evaluación inicial (as-is) y objetivo (to-be)

## 3.1 Cómo se hizo la evaluación

| Aspecto | Decisión |
|---|---|
| Herramienta | **OWASP SAMM Toolbox v2.2** (Excel oficial) con sus 90 preguntas y opciones de respuesta. El archivo lleno es `samm/toolbox/MediTurno_SAMM_Toolbox_v2.2.xlsx`. |
| Alcance | Una aplicación (MediTurno) y un equipo de cuatro personas. |
| Participantes | Los cuatro integrantes. Johandry condujo la evaluación; las respuestas de cada pieza se basan en los entregables que planificó su responsable. |
| Momento del *as-is* | Inicio del proyecto: el repositorio solo tenía `app.py`, `README.md` y `requirements.txt` (commit *Inicializar proyecto MediTurno*). |
| Evidencia | El estado del repositorio, las reglas de trabajo y los entregables planificados por cada integrante. |
| Escala | 0, 0.25, 0.5 o 1 por pregunta. Como hay una sola aplicación, "algunas / la mitad / la mayoría de las aplicaciones" se interpreta como la cobertura de los cuatro módulos de MediTurno o el grado de implementación de la actividad. |
| Cálculo | `samm/samm_score.py` con la fórmula de SAMM v2. Los resultados coinciden con la hoja *Scorecard* de la Toolbox abierta en Excel. |
| Fuente única | `samm/datos/evaluacion_mediturno.json`: cada respuesta (actual, Fase 1, Fase 2 y objetivo) con su justificación. La Toolbox y los reportes se generan desde este archivo. |

## 3.2 Estado actual (as-is)

**Puntaje global: 0.03 de 3.**

| Función de negocio | Actual | Objetivo | Brecha |
|---|---:|---:|---:|
| Gobernanza | 0.04 | 1.08 | +1.04 |
| Diseño | 0.04 | 0.17 | +0.13 |
| Implementación | 0.08 | 1.21 | +1.13 |
| Verificación | 0.00 | 0.92 | +0.92 |
| Operaciones | 0.00 | 0.08 | +0.08 |
| **Global** | **0.03** | **0.69** | **+0.66** |

El resultado es el esperado en un desarrollo que recién empieza: **casi todas las prácticas están en 0**. Solo hay tres puntos con algo de madurez, todos informales:

- **Estrategia y métricas (0.125):** el equipo entiende en términos generales que maneja datos de salud y que el riesgo es alto, pero no hay plan ni métricas.
- **Arquitectura segura (0.125):** existe un stack tecnológico acordado, aunque no se eligió con criterios de seguridad.
- **Construcción segura (0.25):** el README describe a mano cómo preparar y ejecutar el proyecto y `requirements.txt` lista las dependencias directas. No hay automatización ni controles de seguridad en el build.

No hay capacitación, ni pruebas ni análisis de seguridad, ni registro de defectos. Tampoco hay operación, porque la aplicación aún no está en producción.

## 3.3 Objetivo (to-be)

El objetivo es el estado esperado **al terminar la Fase 3 de la hoja de ruta (12 semanas)**. Es realista para un equipo de cuatro personas: no busca subir todo, sino llevar cinco prácticas priorizadas a un nivel entre 1.5 y 2.

![Radar SAMM: actual frente a objetivo](../salida/radar_samm.png)

| Función | Práctica | Actual | Objetivo | Brecha |
|---|---|---:|---:|---:|
| Gobernanza | **Estrategia y métricas ★** | 0.125 | 1.500 | +1.375 |
| Gobernanza | Políticas y cumplimiento | 0.000 | 0.250 | +0.250 |
| Gobernanza | **Educación y orientación ★** | 0.000 | 1.500 | +1.500 |
| Diseño | Evaluación de amenazas | 0.000 | 0.250 | +0.250 |
| Diseño | Requisitos de seguridad | 0.000 | 0.125 | +0.125 |
| Diseño | Arquitectura segura | 0.125 | 0.125 | 0.000 |
| Implementación | **Construcción segura ★** | 0.250 | 1.875 | +1.625 |
| Implementación | Despliegue seguro | 0.000 | 0.250 | +0.250 |
| Implementación | **Gestión de defectos ★** | 0.000 | 1.500 | +1.500 |
| Verificación | Evaluación de la arquitectura | 0.000 | 0.000 | 0.000 |
| Verificación | Pruebas guiadas por requisitos | 0.000 | 1.000 | +1.000 |
| Verificación | **Pruebas de seguridad ★** | 0.000 | 1.750 | +1.750 |
| Operaciones | Gestión de incidentes | 0.000 | 0.000 | 0.000 |
| Operaciones | Gestión del entorno | 0.000 | 0.250 | +0.250 |
| Operaciones | Gestión operativa | 0.000 | 0.000 | 0.000 |

★ Práctica priorizada.

## 3.4 Prácticas priorizadas

Se priorizaron **cinco prácticas** con estos criterios:

1. **Riesgo:** las amenazas principales del perfil de riesgo (fuga de datos de salud, IDOR, SQLi y secretos expuestos) se previenen mejor mientras se construye y se verifica el código, antes de llegar a producción.
2. **Ciclo de mejora continua:** sin métricas ni registro de defectos no hay retroalimentación, y sin capacitación los mismos errores se repiten. Estas prácticas cierran el ciclo.
3. **Responsable y entregable:** cada práctica priorizada depende del trabajo concreto de un integrante, que deja evidencia en el repositorio.
4. **Costo:** todo se logra con herramientas gratuitas (GitHub Actions, Semgrep, Gitleaks y Code Scanning en un repositorio público).

| Práctica priorizada | Actual → Objetivo | Por qué | Quién la mueve |
|---|---|---|---|
| Construcción segura (I-SB) | 0.25 → 1.88 | Un build automatizado con un quality gate impide que el código inseguro llegue a `main`. | Alejo (pipeline y Dockerfile), Andy (pre-commit) |
| Pruebas de seguridad (V-ST) | 0.00 → 1.75 | El análisis automático (SAST y secretos) en cada PR es la defensa más barata contra SQLi, XSS y secretos. | Alejo (Semgrep, reglas propias y SARIF) |
| Educación y orientación (G-EG) | 0.00 → 1.50 | El equipo no ha recibido formación en desarrollo seguro; capacitar previene los errores en su origen. | Elkin (plan de capacitación) |
| Gestión de defectos (I-DM) | 0.00 → 1.50 | Lo que no se registra no se corrige ni se aprende; las lecciones convierten cada fallo en una mejora. | Andy (lecciones e issues), Johandry (MTTR y hallazgos) |
| Estrategia y métricas (G-SM) | 0.13 → 1.50 | Sin plan ni KPI no se puede saber si el programa funciona ni decidir el siguiente paso. | Johandry (SAMM, hoja de ruta y KPI) |

### Detalle por práctica priorizada

**Construcción segura (I-SB): 0.25 → 1.875.** El stream *Proceso de build* pasa de 0.25 a 3: en la Fase 1, `ci.yml` describe y automatiza el build; en la Fase 2 se suman el Dockerfile y un quality gate bloqueante con la protección de `main`. El stream *Dependencias de software* solo sube de 0.25 a 0.75 (Dependabot y revisión de alertas en el PR). Bloquear el build por dependencias vulnerables queda para el siguiente ciclo.

**Pruebas de seguridad (V-ST): 0 → 1.75.** *Línea base escalable* llega a 2.5: Semgrep y Gitleaks corren en cada PR (nivel 1), con reglas Semgrep propias derivadas de las lecciones LA-001 y LA-002 (nivel 2, a medias porque Gitleaks queda con su configuración por defecto), e integrados en el pipeline (nivel 3). *Comprensión profunda* llega a 1.0 gracias a la revisión manual de los PR enfocada en los módulos de mayor riesgo y a que los hallazgos alimentan el ciclo de desarrollo. No se hacen pruebas de penetración en este ciclo.

**Educación y orientación (G-EG): 0 → 1.5.** *Formación y concienciación* llega a 1.75: capacitación obligatoria para todo el equipo con registro de asistencia, módulos por rol y un registro de capacitación en `training/`. *Organización y cultura* llega a 1.25 con el Security Champion (uno por fase) y un espacio compartido de conocimiento. No se busca un centro de excelencia (SSCE) porque no es proporcional a una clínica pequeña.

**Gestión de defectos (I-DM): 0 → 1.5.** *Seguimiento de defectos* llega a 1.75: las lecciones aprendidas y las alertas de Code Scanning quedan registradas en GitHub, el reporte semanal da una visión del estado y en la Fase 3 se fija un SLA de corrección (MTTR de 7 días o menos). *Métricas y retroalimentación* llega a 1.25: el MTTR y los hallazgos por KLOC se usan cada semana para hacer mejoras rápidas.

**Estrategia y métricas (G-SM): 0.125 → 1.5.** *Crear y promover* llega a 1.25: apetito de riesgo documentado, la hoja de ruta como plan estratégico y una reevaluación al cierre de la Fase 3. *Medir y mejorar* llega a 1.75: `kpis.py` cubre las tres categorías de métricas de SAMM (esfuerzo, resultado y entorno), con cuatro KPI con meta que se usan para ajustar la hoja de ruta.

## 3.5 Prácticas no priorizadas

- **Pruebas guiadas por requisitos (0 → 1.0)** y **Evaluación de amenazas (0 → 0.25)** suben como efecto colateral de las pruebas de Andy en `tests/security/`, derivadas de un análisis STRIDE ligero. No se priorizan porque no requieren inversión adicional en este ciclo.
- **Políticas y cumplimiento**, **Requisitos de seguridad**, **Despliegue seguro** y **Gestión del entorno** suben levemente (0.125 a 0.25) por la plantilla de PR, la Definition of Done, Gitleaks y las cabeceras de seguridad.
- **Operaciones** casi no cambia porque la aplicación no está en producción dentro del alcance.
- **Recomendadas para el siguiente ciclo:** *Políticas y cumplimiento* y *Gestión operativa* (protección de datos), por la LOPDP; *Evaluación de amenazas* con una metodología formal; y *Requisitos de seguridad* con OWASP ASVS.

## 3.6 Justificación de cada respuesta

Las 90 respuestas están justificadas en tres lugares que se generan desde la misma fuente:

- `samm/salida/reporte_samm.md`: tablas por práctica con la pregunta, las respuestas de cada fase y las justificaciones actual y objetivo.
- `samm/toolbox/MediTurno_SAMM_Toolbox_v2.2.xlsx`: hoja *Interview*, columna *Interview Notes*.
- `samm/datos/evaluacion_mediturno.json`: los campos `justificacion_actual` y `justificacion_objetivo`.

Una prueba automática (`samm/tests/test_samm_score.py`) verifica que ninguna respuesta quede sin justificar y que ninguna fase retroceda respecto de la anterior.
