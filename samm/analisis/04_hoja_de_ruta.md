# 4. Hoja de ruta en tres fases

La hoja de ruta lleva a MediTurno del estado actual (0.03) al objetivo (0.69) en **12 semanas**, repartidas en tres fases de cuatro semanas. Cada fase tiene actividades con un responsable, entregables en el repositorio, criterios de salida medibles y el puntaje SAMM esperado. Este puntaje lo calcula `samm_score.py` y coincide con la hoja *Roadmap* de la Toolbox.

## 4.1 Resumen

| Fase | Semanas | Enfoque | Puntaje global esperado |
|---|---|---|---:|
| Situación inicial | 0 | Desarrollo nuevo, sin prácticas de seguridad | 0.03 |
| **Fase 1: Fundamentos Shift-Left** | 1 a 4 | Controles locales, CI inicial, concienciación y plan | 0.24 |
| **Fase 2: Automatización y medición** | 5 a 8 | Quality gate bloqueante, reglas propias, KPI semanales y capacitación completa | 0.58 |
| **Fase 3: Mejora continua** | 9 a 12 | SLA de corrección, retroalimentación regular y reevaluación SAMM | 0.69 |

Evolución de las prácticas priorizadas:

| Práctica priorizada | Actual | Fase 1 | Fase 2 | Fase 3 (objetivo) |
|---|---:|---:|---:|---:|
| Estrategia y métricas (G-SM) | 0.13 | 0.25 | 0.88 | 1.50 |
| Educación y orientación (G-EG) | 0.00 | 0.50 | 1.38 | 1.50 |
| Construcción segura (I-SB) | 0.25 | 0.88 | 1.75 | 1.88 |
| Gestión de defectos (I-DM) | 0.00 | 0.25 | 1.00 | 1.50 |
| Pruebas de seguridad (V-ST) | 0.00 | 0.63 | 1.63 | 1.75 |

## 4.2 Cómo el trabajo de cada integrante mueve SAMM

| Integrante | Entregable | Práctica y stream SAMM que mejora |
|---|---|---|
| **Alejo** | Pipeline `ci.yml` con Semgrep, Gitleaks, pruebas y quality gate; `Dockerfile` | **Implementación:** Construcción segura, *Proceso de build* (I-SB-A-1, A-2 y A-3) |
| | Semgrep en cada PR, reglas propias en `semgrep-rules/`, SARIF con `sarif_summary.py` | **Verificación:** Pruebas de seguridad, *Línea base escalable* (V-ST-A-1, A-2 y A-3) |
| **Elkin** | Plan de capacitación en `training/`: concienciación, módulos por rol y registro de asistencia | **Gobernanza:** Educación y orientación, *Formación y concienciación* (G-EG-A-1, A-2 y A-3) |
| | Security Champion por fase y espacio de conocimiento compartido | Educación y orientación, *Organización y cultura* (G-EG-B-1 y B-3) |
| **Andy** | Registro de lecciones aprendidas, plantilla de issue y `lecciones_to_issues.py` | **Implementación:** Gestión de defectos, *Seguimiento de defectos* (I-DM-A-1) |
| | Lecciones que se convierten en reglas, pruebas o temas de capacitación | Pruebas de seguridad, *Comprensión profunda* (V-ST-B-3) |
| | `pre-commit`, plantilla de PR y pruebas en `tests/security/` | Construcción segura (I-SB-A-3); efecto colateral en Pruebas guiadas por requisitos (V-RT) y Evaluación de amenazas (D-TA-B-1) |
| **Johandry** | Evaluación SAMM, apetito de riesgo y esta hoja de ruta | **Gobernanza:** Estrategia y métricas, *Crear y promover* (G-SM-A-1, A-2 y A-3) |
| | `kpis.py` y el workflow semanal `kpis.yml` | Estrategia y métricas, *Medir y mejorar* (G-SM-B-1, B-2 y B-3); Gestión de defectos (I-DM-A-2, A-3, B-1 y B-2) |

## 4.3 Fase 1: Fundamentos Shift-Left (semanas 1 a 4)

**Objetivo:** que ningún cambio llegue al repositorio sin controles locales mínimos, y que todo PR pase por un pipeline que analice el código, aunque todavía sin bloquear.

| Actividad | Responsable | SAMM |
|---|---|---|
| Hooks de `pre-commit`: Gitleaks, Semgrep, Ruff y detect-private-key | Andy | I-SB-A-3, V-ST-A-1, I-SD-B-1 |
| Plantilla de PR con checklist de seguridad y Definition of Done | Andy | V-ST-B-1, G-PC-A-1, D-SR-A-1 |
| Registro de lecciones aprendidas y plantilla de issue | Andy | I-DM-A-1 |
| Pruebas de seguridad derivadas de STRIDE en `tests/security/` | Andy | V-RT-A-1, V-RT-B-2, D-TA-B-1 |
| `ci.yml` inicial: instalar, pytest, Semgrep y Gitleaks en cada PR (modo informativo) | Alejo | I-SB-A-1, I-SB-A-2, V-ST-A-1, V-ST-A-3, V-RT-A-3 |
| Sesión de concienciación (OWASP Top 10 y principios de diseño seguro) y primer Security Champion | Elkin | G-EG-A-1, G-EG-B-1 |
| Evaluación SAMM actual y objetivo, perfil de riesgo y hoja de ruta | Johandry | G-SM-A-2, D-TA-A-1 |

**Criterios de salida**

- Los cuatro integrantes tienen `pre-commit` instalado.
- El pipeline corre en todos los PR nuevos.
- La primera sesión de capacitación se realizó.
- La evaluación SAMM y la hoja de ruta están publicadas en `samm/`.

**Puntaje esperado:** 0.24.

## 4.4 Fase 2: Automatización y medición (semanas 5 a 8)

**Objetivo:** que el pipeline bloquee lo inseguro, que las herramientas se ajusten al stack de MediTurno y que empiecen a medirse los resultados.

| Actividad | Responsable | SAMM |
|---|---|---|
| Quality gate bloqueante y protección de `main` (el PR no se integra si el pipeline falla) | Alejo | I-SB-A-3, V-ST-A-3 |
| Reglas Semgrep propias para Flask y SQLite, derivadas de LA-001 y LA-002 | Alejo | V-ST-A-2 |
| Resultados SARIF en Code Scanning y resumen con `sarif_summary.py` | Alejo | V-ST-A-1, I-DM-A-1 |
| `Dockerfile` para un build reproducible | Alejo | I-SB-A-1, I-SB-A-2, I-SD-A-1 |
| Lecciones convertidas en issues con `lecciones_to_issues.py` | Andy | I-DM-A-1, V-ST-B-3 |
| Capacitación completa con registro de asistencia y módulo para desarrolladores | Elkin | G-EG-A-1, G-EG-A-2, G-EG-A-3, G-EG-B-3 |
| `kpis.py` y el workflow semanal `kpis.yml` con reporte en el resumen del job | Johandry | G-SM-B-1, G-SM-B-2, I-DM-A-2, I-DM-B-1 |
| Activar las alertas de Dependabot del repositorio | A acordar | I-SB-B-1, O-EM-B-1 |
| Cabeceras de seguridad HTTP y expiración de sesión (lecciones LA-006 y LA-007) | Alejo | O-EM-A-1 |
| Las pruebas de `tests/security/` pasan a medida que se implementan los módulos, y la DoD exige agregar pruebas | Andy y Alejo | V-RT-A-1, V-RT-A-2, V-RT-A-3 |
| El Security Champion tiene tiempo asignado y revisa los PR con foco en el inicio de sesión, el control de acceso y la agenda | Champion de turno | G-EG-B-1, V-ST-B-1 |
| Apetito de riesgo validado con la dirección, obligaciones de la LOPDP identificadas y hoja de ruta consultada antes de cada decisión | Johandry | G-SM-A-1, G-SM-A-2, G-PC-B-1 |

**Criterios de salida**

- El quality gate es bloqueante y `main` está protegida.
- PRs escaneados ≥ 95 %.
- Existe el primer reporte semanal de KPI.
- Todo el equipo completó la capacitación.

**Puntaje esperado:** 0.58.

## 4.5 Fase 3: Mejora continua (semanas 9 a 12)

**Objetivo:** cerrar el ciclo. Lo que se mide cambia lo que se hace, y lo que se aprende vuelve a la capacitación y a las reglas.

| Actividad | Responsable | SAMM |
|---|---|---|
| SLA de corrección: MTTR de 7 días o menos, medido cada semana | Johandry | I-DM-A-3 |
| Métricas documentadas en sus tres categorías (incluida la de entorno, KLOC) y KPI con meta y responsable | Johandry | G-SM-B-1, G-SM-B-2 |
| Las pruebas de seguridad cubren la mayoría de los controles estándar de los cuatro módulos | Andy | V-RT-A-1 |
| Cada hallazgo recurrente se convierte en una regla Semgrep, una prueba o un tema de capacitación | Andy y Alejo | V-ST-B-3, I-DM-B-1 |
| Módulos de capacitación para revisores de PR y para quien mantiene el pipeline, actualizados con las lecciones | Elkin | G-EG-A-2 |
| Revisión de las alertas de dependencias en el PR | Equipo | I-SB-B-2 |
| Reevaluación SAMM y ajuste de la hoja de ruta con los KPI | Johandry | G-SM-A-3, G-SM-B-3, I-DM-B-2 |

**Criterios de salida**

- MTTR de 7 días o menos.
- Hallazgos por KLOC de 2 o menos.
- Reevaluación SAMM hecha, con la nueva hoja de ruta para el siguiente ciclo.

**Puntaje esperado:** 0.69.

## 4.6 Metas de los KPI por fase

Los KPI los calcula `samm/kpis.py` y el workflow `kpis.yml` los publica cada lunes.

| KPI | Categoría SAMM | Línea base | Fase 1 | Fase 2 | Fase 3 |
|---|---|---|---|---|---|
| % de PRs escaneados | Esfuerzo | 0 % (no hay CI) | ≥ 50 % | ≥ 95 % | ≥ 95 % |
| MTTR de alertas | Resultado | Sin datos | Se mide | ≤ 14 días | ≤ 7 días |
| Hallazgos por KLOC | Resultado y entorno | Sin datos | Línea base | Tendencia a la baja | ≤ 2 |
| % de builds bloqueados por el quality gate | Resultado | Sin datos | Informativo (gate no bloqueante) | Se mide | ≤ 20 % |

Un porcentaje alto de builds bloqueados en la Fase 2 es normal: el quality gate empieza a detener código que antes pasaba. La meta de la Fase 3 refleja que, con capacitación y `pre-commit`, los problemas se corrigen antes de llegar al pipeline.

## 4.7 El ciclo de mejora continua

```mermaid
flowchart LR
    SAMM["OWASP SAMM<br/>evaluar y priorizar<br/>(Johandry)"] --> CAP["Capacitación<br/>(Elkin)"]
    CAP --> SL["Shift-Left<br/>pre-commit y pruebas<br/>(Andy)"]
    SL --> CI["CI/CD con Semgrep<br/>quality gate<br/>(Alejo)"]
    CI --> LEC["Lecciones aprendidas<br/>(Andy)"]
    LEC -->|nuevas reglas y pruebas| CI
    LEC -->|nuevos temas| CAP
    CI --> KPI["KPI semanales<br/>kpis.yml<br/>(Johandry)"]
    KPI -->|reevaluación| SAMM
```

## 4.8 Dependencias para que los KPI funcionen

`kpis.py` lee datos que producen otras piezas del proyecto. Para que los cuatro KPI tengan datos:

| Necesita | Para el KPI | Pieza |
|---|---|---|
| Que el workflow de CI se llame `ci.yml` (o configurar `KPI_WORKFLOW` en `kpis.yml`) y se ejecute en los `pull_request` | % de PRs escaneados y % de builds bloqueados | `ci.yml` (Alejo) |
| Que el pipeline suba el SARIF de Semgrep a Code Scanning (por ejemplo, con `github/codeql-action/upload-sarif`) | MTTR y hallazgos por KLOC | `ci.yml` (Alejo) |
| Que el job o paso del quality gate tenga en su nombre "quality gate", "semgrep", "gitleaks" o "seguridad" (o ajustar `KPI_PATRON_QUALITY_GATE`) | % de builds bloqueados | `ci.yml` (Alejo) |
| Proteger `main` y exigir que el pipeline pase | Criterio de salida de la Fase 2 | Configuración del repositorio |

Mientras falte alguna de estas piezas, el reporte semanal muestra "Sin datos" en el KPI correspondiente y explica la causa en la sección de avisos, sin fallar.

## 4.9 Reevaluación

Al cierre de la Fase 3 se repite la evaluación con la Toolbox: se cambian las respuestas actuales en `samm/datos/evaluacion_mediturno.json`, se ejecutan `samm_score.py` y `exportar_toolbox.py`, y se comparan con el objetivo. Las brechas que queden, junto con las prácticas recomendadas en la sección 3.5, forman la hoja de ruta del siguiente ciclo.
