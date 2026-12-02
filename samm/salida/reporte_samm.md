# Resultados OWASP SAMM v2: MediTurno (agenda de citas web)

Archivo generado por `samm/samm_score.py`; no editar a mano.

- **Organización:** Clínica MediTurno (caso ficticio)
- **Versión de SAMM:** 2.2 (OWASP SAMM Toolbox v2.2.0)
- **Fecha de la evaluación:** 2026-12-02
- **Evaluador:** Johandry (OWASP SAMM y métricas)
- **Alcance:** Una sola aplicación (MediTurno) y un solo equipo de desarrollo de cuatro personas.
- **Escala:** Cada pregunta vale 0, 0.25, 0.5 o 1, como en la Toolbox oficial. Como el alcance es una sola aplicación, las opciones 'algunas / al menos la mitad / la mayoría de las aplicaciones' se interpretan como la cobertura de los cuatro módulos de MediTurno (registro e inicio de sesión, agenda, panel del médico y panel del administrador) o el grado de implementación de la actividad.
- **Actual:** As-is: estado al iniciar el proyecto (semana 0)
- **Fase 1:** Fase 1: fundamentos Shift-Left (semanas 1 a 4)
- **Fase 2:** Fase 2: automatización y medición (semanas 5 a 8)
- **Objetivo:** To-be: fin de la Fase 3, mejora continua (semanas 9 a 12)

**Fórmula:** Stream = suma de las respuestas de los niveles 1 a 3; práctica = promedio de sus 2 streams; función = promedio de sus 3 prácticas; global = promedio de las 5 funciones. Escala de 0 a 3.

## Puntaje global

| Actual | Fase 1 | Fase 2 | Objetivo | Brecha |
|---:|---:|---:|---:|---:|
| 0.03 | 0.24 | 0.58 | 0.69 | +0.66 |

## Por función de negocio

| Función | Actual | Fase 1 | Fase 2 | Objetivo | Brecha |
|---|---:|---:|---:|---:|---:|
| Gobernanza (Governance) | 0.04 | 0.29 | 0.83 | 1.08 | +1.04 |
| Diseño (Design) | 0.04 | 0.17 | 0.17 | 0.17 | +0.13 |
| Implementación (Implementation) | 0.08 | 0.42 | 1.00 | 1.21 | +1.13 |
| Verificación (Verification) | 0.00 | 0.33 | 0.79 | 0.92 | +0.92 |
| Operaciones (Operations) | 0.00 | 0.00 | 0.08 | 0.08 | +0.08 |

## Por práctica

Las prácticas priorizadas aparecen marcadas con ★.

| Función | Práctica | Actual | Fase 1 | Fase 2 | Objetivo | Brecha |
|---|---|---:|---:|---:|---:|---:|
| Gobernanza | Estrategia y métricas (G-SM) ★ | 0.13 | 0.25 | 0.88 | 1.50 | +1.38 |
| Gobernanza | Políticas y cumplimiento (G-PC) | 0.00 | 0.13 | 0.25 | 0.25 | +0.25 |
| Gobernanza | Educación y orientación (G-EG) ★ | 0.00 | 0.50 | 1.38 | 1.50 | +1.50 |
| Diseño | Evaluación de amenazas (D-TA) | 0.00 | 0.25 | 0.25 | 0.25 | +0.25 |
| Diseño | Requisitos de seguridad (D-SR) | 0.00 | 0.13 | 0.13 | 0.13 | +0.13 |
| Diseño | Arquitectura segura (D-SA) | 0.13 | 0.13 | 0.13 | 0.13 | +0.00 |
| Implementación | Construcción segura (I-SB) ★ | 0.25 | 0.88 | 1.75 | 1.88 | +1.63 |
| Implementación | Despliegue seguro (I-SD) | 0.00 | 0.13 | 0.25 | 0.25 | +0.25 |
| Implementación | Gestión de defectos (I-DM) ★ | 0.00 | 0.25 | 1.00 | 1.50 | +1.50 |
| Verificación | Evaluación de la arquitectura (V-AA) | 0.00 | 0.00 | 0.00 | 0.00 | +0.00 |
| Verificación | Pruebas guiadas por requisitos (V-RT) | 0.00 | 0.38 | 0.75 | 1.00 | +1.00 |
| Verificación | Pruebas de seguridad (V-ST) ★ | 0.00 | 0.63 | 1.63 | 1.75 | +1.75 |
| Operaciones | Gestión de incidentes (O-IM) | 0.00 | 0.00 | 0.00 | 0.00 | +0.00 |
| Operaciones | Gestión del entorno (O-EM) | 0.00 | 0.00 | 0.25 | 0.25 | +0.25 |
| Operaciones | Gestión operativa (O-OM) | 0.00 | 0.00 | 0.00 | 0.00 | +0.00 |

## Por stream

| Stream | Actual | Fase 1 | Fase 2 | Objetivo | Brecha |
|---|---:|---:|---:|---:|---:|
| G-SM-A Crear y promover (Create and Promote) | 0.25 | 0.50 | 1.00 | 1.25 | +1.00 |
| G-SM-B Medir y mejorar (Measure and Improve) | 0.00 | 0.00 | 0.75 | 1.75 | +1.75 |
| G-PC-A Políticas y estándares (Policy and Standards) | 0.00 | 0.25 | 0.25 | 0.25 | +0.25 |
| G-PC-B Gestión del cumplimiento (Compliance Management) | 0.00 | 0.00 | 0.25 | 0.25 | +0.25 |
| G-EG-A Formación y concienciación (Training and Awareness) | 0.00 | 0.50 | 1.50 | 1.75 | +1.75 |
| G-EG-B Organización y cultura (Organization and Culture) | 0.00 | 0.50 | 1.25 | 1.25 | +1.25 |
| D-TA-A Perfil de riesgo de la aplicación (Application Risk Profile) | 0.00 | 0.25 | 0.25 | 0.25 | +0.25 |
| D-TA-B Modelado de amenazas (Threat Modeling) | 0.00 | 0.25 | 0.25 | 0.25 | +0.25 |
| D-SR-A Requisitos del software (Software Requirements) | 0.00 | 0.25 | 0.25 | 0.25 | +0.25 |
| D-SR-B Seguridad de proveedores (Supplier Security) | 0.00 | 0.00 | 0.00 | 0.00 | +0.00 |
| D-SA-A Diseño de la arquitectura (Architecture Design) | 0.00 | 0.00 | 0.00 | 0.00 | +0.00 |
| D-SA-B Gestión de tecnologías (Technology Management) | 0.25 | 0.25 | 0.25 | 0.25 | +0.00 |
| I-SB-A Proceso de build (Build Process) | 0.25 | 1.50 | 3.00 | 3.00 | +2.75 |
| I-SB-B Dependencias de software (Software Dependencies) | 0.25 | 0.25 | 0.50 | 0.75 | +0.50 |
| I-SD-A Proceso de despliegue (Deployment Process) | 0.00 | 0.00 | 0.25 | 0.25 | +0.25 |
| I-SD-B Gestión de secretos (Secret Management) | 0.00 | 0.25 | 0.25 | 0.25 | +0.25 |
| I-DM-A Seguimiento de defectos (Defect Tracking) | 0.00 | 0.50 | 1.50 | 1.75 | +1.75 |
| I-DM-B Métricas y retroalimentación (Metrics and Feedback) | 0.00 | 0.00 | 0.50 | 1.25 | +1.25 |
| V-AA-A Validación de la arquitectura (Architecture Validation) | 0.00 | 0.00 | 0.00 | 0.00 | +0.00 |
| V-AA-B Mitigación en la arquitectura (Architecture Mitigation) | 0.00 | 0.00 | 0.00 | 0.00 | +0.00 |
| V-RT-A Verificación de controles (Control Verification) | 0.00 | 0.50 | 1.25 | 1.75 | +1.75 |
| V-RT-B Pruebas de abuso (Misuse/Abuse Testing) | 0.00 | 0.25 | 0.25 | 0.25 | +0.25 |
| V-ST-A Línea base escalable (Scalable Baseline) | 0.00 | 1.00 | 2.50 | 2.50 | +2.50 |
| V-ST-B Comprensión profunda (Deep Understanding) | 0.00 | 0.25 | 0.75 | 1.00 | +1.00 |
| O-IM-A Detección de incidentes (Incident Detection) | 0.00 | 0.00 | 0.00 | 0.00 | +0.00 |
| O-IM-B Respuesta a incidentes (Incident Response) | 0.00 | 0.00 | 0.00 | 0.00 | +0.00 |
| O-EM-A Endurecimiento de la configuración (Configuration Hardening) | 0.00 | 0.00 | 0.25 | 0.25 | +0.25 |
| O-EM-B Parches y actualizaciones (Patching and Updating) | 0.00 | 0.00 | 0.25 | 0.25 | +0.25 |
| O-OM-A Protección de datos (Data Protection) | 0.00 | 0.00 | 0.00 | 0.00 | +0.00 |
| O-OM-B Retiro de sistemas y legado (System Decommissioning / Legacy Management) | 0.00 | 0.00 | 0.00 | 0.00 | +0.00 |

## Respuestas y justificaciones

### G-SM Estrategia y métricas (Strategy & Metrics) ★

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **G-SM-A-1-1** ¿Conoce el apetito de riesgo de la organización para sus aplicaciones? | 0.25 | 0.25 | 0.5 | 0.5 | El equipo sabe, en términos generales, que MediTurno maneja datos personales y de salud y que una fuga sería grave. Ese apetito de riesgo no está escrito ni aprobado por la dirección de la clínica. | En la Fase 2 el apetito de riesgo propio de la clínica (datos sensibles de salud, LOPDP, disponibilidad de la agenda) queda documentado en la descripción del caso y se usa para priorizar. Cubre riesgos propios de la organización, no oportunidades. |
| **G-SM-A-2-1** ¿Tiene un plan estratégico de seguridad de aplicaciones y lo usa para tomar decisiones? | 0 | 0.25 | 0.5 | 0.5 | No existe un plan de seguridad. Las decisiones se toman sobre la marcha. | La hoja de ruta SAMM de tres fases funciona como plan estratégico. En la Fase 1 ya existe; desde la Fase 2 se consulta antes de las decisiones relevantes (por ejemplo, volver bloqueante el quality gate). |
| **G-SM-A-3-1** ¿Revisa y actualiza con regularidad el plan estratégico de seguridad de aplicaciones? | 0 | 0 | 0 | 0.25 | Sin plan no hay nada que revisar. | Al cerrar la Fase 3 se repite la evaluación SAMM y se ajusta la hoja de ruta. Es una revisión puntual (ad hoc), todavía no periódica. |
| **G-SM-B-1-1** ¿Usa un conjunto de métricas para medir la eficacia y la eficiencia del programa de seguridad de aplicaciones? | 0 | 0 | 0.5 | 1 | No se mide ningún aspecto del programa de seguridad. | kpis.py mide las tres categorías de SAMM. Fase 2: esfuerzo (% de PRs escaneados) y resultado (MTTR, % de builds bloqueados). Fase 3: se agrega el entorno (KLOC, para normalizar los hallazgos) y cada métrica queda documentada con su definición y frecuencia. |
| **G-SM-B-2-1** ¿Ha definido indicadores clave (KPI) a partir de las métricas de seguridad disponibles? | 0 | 0 | 0.25 | 0.5 | No hay KPI. | Se definen cuatro KPI con meta (% de PRs escaneados ≥ 95 %, MTTR ≤ 7 días, hallazgos/KLOC ≤ 2, % de builds bloqueados ≤ 20 %). En la Fase 2 algunos ya tienen datos reales; en la Fase 3 al menos la mitad de las métricas tiene KPI con meta y responsable. |
| **G-SM-B-3-1** ¿Actualiza la estrategia y la hoja de ruta de seguridad en función de las métricas y los KPI? | 0 | 0 | 0 | 0.25 | No aplica: no hay métricas. | En la Fase 3 el reporte semanal del workflow kpis.yml alimenta la reevaluación SAMM y el ajuste de la hoja de ruta, todavía de forma ad hoc. |

### G-PC Políticas y cumplimiento (Policy & Compliance)

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **G-PC-A-1-1** ¿Tiene y aplica un conjunto común de políticas y estándares en toda la organización? | 0 | 0.25 | 0.25 | 0.25 | No hay políticas ni estándares de seguridad, solo el stack tecnológico acordado. | Mejora colateral: la plantilla de Pull Request con checklist de seguridad y la Definition of Done con criterios de seguridad (Andy, lección LA-010) son un estándar mínimo para todo cambio. No es una práctica priorizada. |
| **G-PC-A-2-1** ¿Publica las políticas como scripts de prueba o guías operativas fáciles de interpretar por los equipos? | 0 | 0 | 0 | 0 | No hay políticas que publicar. | Sin cambio en este ciclo (práctica no priorizada). En un ciclo futuro, las reglas Semgrep propias podrían servir como estándares ejecutables. |
| **G-PC-A-3-1** ¿Informa con regularidad sobre el cumplimiento de políticas y estándares y usa esa información para mejorar? | 0 | 0 | 0 | 0 | No se reporta cumplimiento de políticas. | Sin cambio en este ciclo (práctica no priorizada). |
| **G-PC-B-1-1** ¿Tiene una visión completa de sus obligaciones externas de cumplimiento? | 0 | 0 | 0.25 | 0.25 | No hay inventario de obligaciones legales ni sectoriales. | La descripción del caso identifica la Ley Orgánica de Protección de Datos Personales (LOPDP) de Ecuador, que trata los datos de salud como sensibles, como la obligación principal. Falta un inventario completo (práctica no priorizada). |
| **G-PC-B-2-1** ¿Tiene requisitos de seguridad y procedimientos de verificación estándar para sus obligaciones externas? | 0 | 0 | 0 | 0 | No existen. | Sin cambio en este ciclo. Se propone derivar requisitos de la LOPDP en el siguiente ciclo. |
| **G-PC-B-3-1** ¿Informa con regularidad sobre el cumplimiento de obligaciones externas y lo usa para cerrar brechas? | 0 | 0 | 0 | 0 | No se reporta. | Sin cambio en este ciclo (práctica no priorizada). |

### G-EG Educación y orientación (Education & Guidance) ★

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **G-EG-A-1-1** ¿Exige capacitación en desarrollo seguro (SDLC) a quienes participan en el desarrollo? | 0 | 0.5 | 1 | 1 | No hay capacitación obligatoria. Cada integrante depende de lo visto en clase. | Plan de capacitación de Elkin (training/). Fase 1: sesión de concienciación (OWASP Top 10 y principios de diseño seguro) para parte del equipo. Fase 2: todos la completan y queda registro de asistencia. |
| **G-EG-A-2-1** ¿La capacitación se adapta a cada rol (desarrolladores, testers, security champions)? | 0 | 0 | 0.25 | 0.5 | No hay contenido por rol. | Fase 2: módulo para desarrolladores (Flask y SQLite seguros). Fase 3: módulos para revisores de PR y para quien mantiene el pipeline (escribir reglas Semgrep y leer reportes SARIF). |
| **G-EG-A-3-1** ¿Tiene un LMS o equivalente para registrar la capacitación y las certificaciones? | 0 | 0 | 0.25 | 0.25 | No se registra quién se capacita. | Un registro versionado de asistencia y evaluaciones en training/ hace las veces de LMS. Alcanza para un equipo de cuatro personas, pero no cubre toda la capacitación. |
| **G-EG-B-1-1** ¿Ha designado un Security Champion en cada equipo de desarrollo? | 0 | 0.5 | 1 | 1 | No hay Security Champion. | Fase 1: se designa un Security Champion que rota en cada fase. Fase 2: el rol tiene tiempo asignado y revisa los PR con la plantilla de seguridad. Como hay un solo equipo, eso cubre a 'todos los equipos'. |
| **G-EG-B-2-1** ¿La organización tiene un Centro de Excelencia de Software Seguro (SSCE)? | 0 | 0 | 0 | 0 | No existe. | No se busca: un centro de excelencia no es proporcional a una clínica pequeña con un equipo de cuatro personas. |
| **G-EG-B-3-1** ¿Hay un portal central donde desarrolladores y especialistas en seguridad comparten información? | 0 | 0 | 0.25 | 0.25 | No hay un espacio común de conocimiento de seguridad. | En la Fase 2 se crea un espacio compartido: la carpeta training/ y los issues con la etiqueta 'leccion-aprendida' en GitHub, donde se publican guías y lecciones. |

### D-TA Evaluación de amenazas (Threat Assessment)

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **D-TA-A-1-1** ¿Clasifica las aplicaciones según el riesgo de negocio con un cuestionario simple y predefinido? | 0 | 0.25 | 0.25 | 0.25 | No se usa ningún cuestionario de riesgo. | Mejora colateral: la descripción del caso clasifica a MediTurno como de riesgo alto con un cuestionario simple (tipo de datos, exposición e impacto). |
| **D-TA-A-2-1** ¿Usa perfiles de riesgo centralizados y cuantificados para evaluar el riesgo de negocio? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **D-TA-A-3-1** ¿Revisa y actualiza con regularidad los perfiles de riesgo? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **D-TA-B-1-1** ¿Identifica y gestiona fallas de diseño con modelado de amenazas? | 0 | 0.25 | 0.25 | 0.25 | No se modelan amenazas. | Mejora colateral: Andy derivó las pruebas de tests/security/ de un análisis STRIDE ligero (IDOR, SQLi, fuerza bruta, fuga de datos en logs, escalada de privilegios). |
| **D-TA-B-2-1** ¿Usa una metodología estándar de modelado de amenazas alineada con el nivel de riesgo? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **D-TA-B-3-1** ¿Revisa y actualiza con regularidad la metodología de modelado de amenazas? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |

### D-SR Requisitos de seguridad (Security Requirements)

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **D-SR-A-1-1** ¿Los equipos especifican requisitos de seguridad durante el desarrollo? | 0 | 0.25 | 0.25 | 0.25 | Las historias de usuario solo describen el flujo funcional (lección LA-010). | Mejora colateral: la Definition of Done y el checklist del PR exigen requisitos mínimos (consultas parametrizadas, verificar la propiedad del recurso, validar entradas). |
| **D-SR-A-2-1** ¿Define, estructura y prioriza los artefactos del levantamiento de requisitos de seguridad? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **D-SR-A-3-1** ¿Usa un marco estándar de requisitos para agilizar la obtención de requisitos de seguridad? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo. Se propone OWASP ASVS para el siguiente ciclo. |
| **D-SR-B-1-1** ¿Se revisan los requisitos y la metodología de seguridad al colaborar con proveedores? | 0 | 0 | 0 | 0 | No hay proveedores de desarrollo: el equipo construye todo. | No aplica en este ciclo. |
| **D-SR-B-2-1** ¿Los proveedores cumplen las responsabilidades de seguridad y los acuerdos de nivel de servicio? | 0 | 0 | 0 | 0 | No hay proveedores de desarrollo. | No aplica en este ciclo. |
| **D-SR-B-3-1** ¿Los proveedores usan los mismos controles, herramientas y procesos de seguridad que la organización? | 0 | 0 | 0 | 0 | No hay proveedores de desarrollo. | No aplica en este ciclo. |

### D-SA Arquitectura segura (Secure Architecture)

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **D-SA-A-1-1** ¿Los equipos aplican principios de seguridad al diseñar? | 0 | 0 | 0 | 0 | No hay un checklist de principios de diseño seguro. | Sin cambio en este ciclo (práctica no priorizada). La capacitación presenta los principios, pero todavía no se aplican como checklist de diseño. |
| **D-SA-A-2-1** ¿Usa servicios de seguridad compartidos al diseñar? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **D-SA-A-3-1** ¿Basa el diseño en arquitecturas de referencia? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **D-SA-B-1-1** ¿Evalúa la calidad de seguridad de las tecnologías importantes que usa? | 0 | 0 | 0 | 0 | El stack se eligió por conveniencia académica, sin evaluar su seguridad. | Sin cambio en este ciclo (práctica no priorizada). |
| **D-SA-B-2-1** ¿Tiene una lista de tecnologías recomendadas? | 0.25 | 0.25 | 0.25 | 0.25 | El stack común (Python 3.12, Flask, SQLite, pytest, GitHub Actions, Semgrep y Gitleaks) es una lista de tecnologías acordada, aunque no se eligió con criterios de seguridad documentados ni se revisa con periodicidad. | Sin cambio en este ciclo (práctica no priorizada). |
| **D-SA-B-3-1** ¿Hace cumplir el uso de las tecnologías recomendadas? | 0 | 0 | 0 | 0 | No se controla. | Sin cambio en este ciclo (práctica no priorizada). |

### I-SB Construcción segura (Secure Build) ★

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **I-SB-A-1-1** ¿El proceso completo de construcción (build) está descrito formalmente? | 0.25 | 0.5 | 1 | 1 | El README explica cómo crear el entorno virtual, instalar dependencias y ejecutar la aplicación, pero el build no está definido formalmente. | Fase 1: ci.yml describe el build como código. Fase 2: el Dockerfile (Alejo) completa una definición reproducible. |
| **I-SB-A-2-1** ¿El proceso de build está totalmente automatizado? | 0 | 0.5 | 1 | 1 | No hay automatización: todo se ejecuta a mano en cada computador. | Fase 1: GitHub Actions instala, prueba y analiza en cada PR. Fase 2: también construye la imagen Docker. |
| **I-SB-A-3-1** ¿Exige controles de seguridad automáticos en el build? | 0 | 0.5 | 1 | 1 | El build no tiene controles de seguridad. | Fase 1: pre-commit con Gitleaks, Semgrep y Ruff (Andy), y Semgrep en CI en modo informativo. Fase 2: quality gate bloqueante y protección de la rama main: nada se integra si el pipeline falla. |
| **I-SB-B-1-1** ¿Conoce bien las dependencias de las que depende? | 0.25 | 0.25 | 0.5 | 0.5 | requirements.txt lista las dependencias directas con rangos de versión, pero no se conocen las transitivas ni sus vulnerabilidades. | Fase 2: se activan el grafo de dependencias y las alertas de Dependabot del repositorio. Es un ajuste de configuración de GitHub y el responsable se acuerda en el equipo. |
| **I-SB-B-2-1** ¿Gestiona el riesgo de las dependencias de terceros con un proceso formal? | 0 | 0 | 0 | 0.25 | No hay un proceso para evaluar el riesgo de terceros. | Fase 3: las alertas de dependencias se revisan en el PR con la misma plantilla de seguridad. Es un proceso inicial. |
| **I-SB-B-3-1** ¿Impide el build si hay vulnerabilidades en las dependencias? | 0 | 0 | 0 | 0 | No. | No se busca en este ciclo. Se propone para el siguiente, por ejemplo con pip-audit como paso del quality gate. |

### I-SD Despliegue seguro (Secure Deployment)

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **I-SD-A-1-1** ¿Usa procesos de despliegue repetibles? | 0 | 0 | 0.25 | 0.25 | No hay despliegue: la aplicación se ejecuta con python app.py. | Mejora colateral: el Dockerfile (Alejo) hace repetible el empaquetado. El despliegue a un entorno real queda fuera del alcance académico. |
| **I-SD-A-2-1** ¿Los despliegues están automatizados e incluyen controles de seguridad? | 0 | 0 | 0 | 0 | No hay despliegue automatizado. | Sin cambio en este ciclo (práctica no priorizada). |
| **I-SD-A-3-1** ¿Valida siempre la integridad de los artefactos desplegados? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **I-SD-B-1-1** ¿Limita el acceso a los secretos de la aplicación según el principio de mínimo privilegio? | 0 | 0.25 | 0.25 | 0.25 | No hay gestión de secretos y existe el riesgo de dejar la SECRET_KEY en el código (lección LA-003). | Mejora colateral: Gitleaks y detect-private-key en pre-commit y en CI impiden subir secretos al repositorio, y los workflows usan el GITHUB_TOKEN con permisos mínimos. |
| **I-SD-B-2-1** ¿Inyecta los secretos de producción en la configuración durante el despliegue? | 0 | 0 | 0 | 0 | No hay despliegue a producción. | Sin cambio en este ciclo (práctica no priorizada). |
| **I-SD-B-3-1** ¿Gestiona el ciclo de vida de los secretos (rotación, revocación)? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |

### I-DM Gestión de defectos (Defect Management) ★

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **I-DM-A-1-1** ¿Registra todos los defectos de seguridad conocidos en un lugar accesible? | 0 | 0.5 | 1 | 1 | Los fallos de seguridad no se registran en ningún lugar accesible. | Fase 1: registro de lecciones aprendidas (docs/lecciones_aprendidas.csv) y plantilla de issue (Andy). Fase 2: lecciones_to_issues.py convierte las lecciones en issues etiquetados, y las alertas de Semgrep quedan centralizadas en Code Scanning. |
| **I-DM-A-2-1** ¿Mantiene una visión global del estado de los defectos de seguridad? | 0 | 0 | 0.5 | 0.5 | No hay visión del estado de los defectos. | Fase 2: el reporte semanal de kpis.yml resume los hallazgos abiertos y corregidos, y la vista de Code Scanning muestra su estado. Todavía no clasifica por severidad ni por módulo. |
| **I-DM-A-3-1** ¿Hace cumplir acuerdos de nivel de servicio (SLA) para corregir defectos de seguridad? | 0 | 0 | 0 | 0.25 | No hay SLA. | Fase 3: se fija un SLA de corrección (MTTR de 7 días o menos) que kpis.py mide, aunque todavía no se hace cumplir de forma automática. |
| **I-DM-B-1-1** ¿Usa métricas básicas de los defectos registrados para lograr mejoras rápidas? | 0 | 0 | 0.5 | 1 | No hay métricas de defectos. | Fase 2: el MTTR y los hallazgos por KLOC de cada semana muestran qué reglas o módulos concentran hallazgos. Fase 3: cada reporte genera al menos una mejora rápida (una regla Semgrep, una prueba o un tema de capacitación). |
| **I-DM-B-2-1** ¿Mejora el programa de aseguramiento a partir de métricas estandarizadas? | 0 | 0 | 0 | 0.25 | No. | Fase 3: los KPI estandarizados alimentan la reevaluación SAMM, de forma inicial. |
| **I-DM-B-3-1** ¿Evalúa con regularidad la eficacia de sus métricas para orientar la estrategia? | 0 | 0 | 0 | 0 | No. | No se busca en este ciclo: antes hay que acumular historial de métricas. |

### V-AA Evaluación de la arquitectura (Architecture Assessment)

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **V-AA-A-1-1** ¿Revisa de forma puntual la arquitectura frente a los objetivos de seguridad clave? | 0 | 0 | 0 | 0 | No hay revisión de arquitectura. | Sin cambio en este ciclo (práctica no priorizada). |
| **V-AA-A-2-1** ¿Revisa con regularidad los mecanismos de seguridad de la arquitectura? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **V-AA-A-3-1** ¿Revisa con regularidad la eficacia de los controles de seguridad? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **V-AA-B-1-1** ¿Revisa de forma puntual si la arquitectura mitiga las amenazas típicas? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **V-AA-B-2-1** ¿Evalúa con regularidad las amenazas a la arquitectura? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **V-AA-B-3-1** ¿Actualiza las arquitecturas de referencia con los hallazgos de las evaluaciones? | 0 | 0 | 0 | 0 | No hay arquitecturas de referencia. | Sin cambio en este ciclo (práctica no priorizada). |

### V-RT Pruebas guiadas por requisitos (Requirements-driven Testing)

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **V-RT-A-1-1** ¿Prueba que los controles de seguridad estándar funcionen correctamente? | 0 | 0.25 | 0.5 | 1 | No hay pruebas de seguridad. | Mejora colateral de las pruebas de Andy (tests/security/): autenticación, control de acceso por rol, sesión, cabeceras, validación de entradas y logs. Pasan a medida que se implementan los módulos; en la Fase 3 cubren la mayoría de los controles. |
| **V-RT-A-2-1** ¿Escribe y ejecuta siempre pruebas que verifiquen los requisitos de seguridad? | 0 | 0 | 0.25 | 0.25 | No. | La Definition of Done pide agregar pruebas en tests/security/ cuando el cambio lo amerita, pero todavía no hay un requisito por cada prueba. |
| **V-RT-A-3-1** ¿Prueba automáticamente las regresiones de seguridad? | 0 | 0.25 | 0.5 | 0.5 | No. | Las pruebas de tests/security/ corren en el pipeline de CI en cada PR. |
| **V-RT-B-1-1** ¿Prueba las aplicaciones con técnicas de aleatorización o fuzzing? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **V-RT-B-2-1** ¿Crea casos de abuso a partir de los requisitos funcionales y los usa para diseñar pruebas? | 0 | 0.25 | 0.25 | 0.25 | No. | Mejora colateral: los casos de abuso del análisis STRIDE de Andy (paciente que ve o cancela la cita de otro, paciente o médico que entra a paneles ajenos) guían las pruebas. |
| **V-RT-B-3-1** ¿Hace pruebas de denegación de servicio y de estrés? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |

### V-ST Pruebas de seguridad (Security Testing) ★

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **V-ST-A-1-1** ¿Analiza las aplicaciones con herramientas automáticas de pruebas de seguridad? | 0 | 0.5 | 1 | 1 | No se ejecuta ninguna herramienta automática de seguridad. | Fase 1: Semgrep y Gitleaks en pre-commit (Andy) y en CI (Alejo). Fase 2: analizan todo el código en cada PR y publican sus resultados SARIF en Code Scanning. |
| **V-ST-A-2-1** ¿Adapta las herramientas automáticas a su aplicación y a su stack? | 0 | 0 | 0.5 | 0.5 | No hay herramientas que adaptar. | Fase 2: reglas Semgrep propias para Flask y SQLite en semgrep-rules/ (Alejo), derivadas de las lecciones LA-001 y LA-002. Gitleaks sigue con su configuración por defecto, por eso la respuesta es 'al menos la mitad'. |
| **V-ST-A-3-1** ¿Integra las pruebas automáticas de seguridad en el build y el despliegue? | 0 | 0.5 | 1 | 1 | No. | Fase 1: el análisis corre en el workflow de CI sin bloquear. Fase 2: el quality gate bloquea el pipeline y la protección de main. |
| **V-ST-B-1-1** ¿Revisa manualmente la seguridad de los componentes de alto riesgo? | 0 | 0.25 | 0.5 | 0.5 | No se revisa código manualmente con foco en seguridad. | Otro integrante revisa cada PR con la plantilla de seguridad. Desde la Fase 2 la revisión se enfoca en el inicio de sesión, el control de acceso y la agenda, que son los componentes de mayor riesgo. |
| **V-ST-B-2-1** ¿Hace pruebas de penetración a intervalos regulares? | 0 | 0 | 0 | 0 | No. | No se contempla en este ciclo. Se propone un escaneo DAST (por ejemplo, OWASP ZAP baseline) para el siguiente. |
| **V-ST-B-3-1** ¿Usa los resultados de las pruebas de seguridad para mejorar el ciclo de desarrollo? | 0 | 0 | 0.25 | 0.5 | No hay retroalimentación. | Fase 2: los hallazgos alimentan el registro de lecciones de Andy de forma ad hoc. Fase 3: cada hallazgo recurrente genera, como rutina, una regla Semgrep, una prueba o un tema de capacitación. |

### O-IM Gestión de incidentes (Incident Management)

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **O-IM-A-1-1** ¿Analiza periódicamente los logs en busca de incidentes de seguridad? | 0 | 0 | 0 | 0 | La aplicación no está en producción y no hay monitoreo. | Sin cambio en este ciclo. Se recomienda para el siguiente, cuando haya despliegue. |
| **O-IM-A-2-1** ¿Sigue un proceso documentado de detección de incidentes? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **O-IM-A-3-1** ¿Revisa y actualiza con regularidad el proceso de detección de incidentes? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **O-IM-B-1-1** ¿Responde a los incidentes detectados? | 0 | 0 | 0 | 0 | No hay incidentes detectados porque no hay operación. | Sin cambio en este ciclo (práctica no priorizada). |
| **O-IM-B-2-1** ¿Usa un proceso repetible para manejar incidentes? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **O-IM-B-3-1** ¿Cuenta con un equipo dedicado de respuesta a incidentes? | 0 | 0 | 0 | 0 | No. | No es proporcional al tamaño de la clínica en este ciclo. |

### O-EM Gestión del entorno (Environment Management)

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **O-EM-A-1-1** ¿Endurece (hardening) la configuración de los componentes clave del stack? | 0 | 0 | 0.25 | 0.25 | Flask se usa con su configuración por defecto. | Mejora colateral: las cabeceras de seguridad HTTP y la expiración de sesión (lecciones LA-006 y LA-007) endurecen la configuración de Flask. |
| **O-EM-A-2-1** ¿Tiene líneas base de hardening para sus componentes? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **O-EM-A-3-1** ¿Monitorea y hace cumplir esas líneas base? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **O-EM-B-1-1** ¿Identifica y parchea los componentes vulnerables? | 0 | 0 | 0.25 | 0.25 | No se revisa si las dependencias tienen vulnerabilidades. | Mejora colateral: las alertas de Dependabot (Fase 2) permiten detectar y actualizar dependencias vulnerables. |
| **O-EM-B-2-1** ¿Sigue un proceso establecido para actualizar los componentes del stack? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **O-EM-B-3-1** ¿Evalúa con regularidad los componentes y su nivel de parches? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |

### O-OM Gestión operativa (Operational Management)

| Pregunta | Actual | Fase 1 | Fase 2 | Objetivo | Justificación actual | Justificación objetivo |
|---|---:|---:|---:|---:|---|---|
| **O-OM-A-1-1** ¿Protege la información según los requisitos de protección de los datos que guarda y procesa cada aplicación? | 0 | 0 | 0 | 0 | Se sabe que los datos de salud son sensibles, pero no hay requisitos de protección definidos. | Sin cambio en este ciclo (práctica no priorizada). Por la LOPDP, es prioridad para el siguiente ciclo. |
| **O-OM-A-2-1** ¿Mantiene un catálogo de datos con tipos, sensibilidad y lugares de procesamiento y almacenamiento? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **O-OM-A-3-1** ¿Revisa y actualiza con regularidad el catálogo de datos y las políticas de protección? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **O-OM-B-1-1** ¿Identifica y retira sistemas, dependencias o servicios en desuso o sin soporte? | 0 | 0 | 0 | 0 | El sistema es nuevo y no tiene componentes heredados. | Sin cambio en este ciclo (práctica no priorizada). |
| **O-OM-B-2-1** ¿Sigue un proceso establecido para retirar todos los recursos asociados al dar de baja un sistema? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
| **O-OM-B-3-1** ¿Evalúa con regularidad el ciclo de vida y el soporte de cada activo de software e infraestructura? | 0 | 0 | 0 | 0 | No. | Sin cambio en este ciclo (práctica no priorizada). |
