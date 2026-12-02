# 2. OWASP SAMM v2

## 2.1 Qué es

**OWASP SAMM** (*Software Assurance Maturity Model*) es un modelo abierto de la fundación OWASP para **analizar y mejorar la postura de seguridad del desarrollo de software** de una organización. No depende de una tecnología ni de una metodología de desarrollo (sirve para equipos ágiles, en cascada o DevOps) y está pensado para mejorar de forma gradual: primero se mide el estado actual, luego se fija un objetivo realista y por último se planifica el camino por fases.

La versión 2 se publicó en 2020. Este proyecto usa el modelo **v2.2** (publicado en julio de 2026) y su **SAMM Toolbox** oficial en Excel.

## 2.2 Estructura del modelo

SAMM v2 se organiza en cuatro niveles anidados:

```
5 funciones de negocio
└── 3 prácticas de seguridad por función  (15 prácticas)
    └── 2 streams por práctica             (30 streams)
        └── 3 niveles de madurez por stream (90 actividades, cada una con su pregunta de evaluación)
```

### Las 5 funciones de negocio

| Función | En qué se enfoca |
|---|---|
| **Gobernanza** (*Governance*) | Cómo la organización dirige el desarrollo de software: estrategia, métricas, políticas, cumplimiento y formación. |
| **Diseño** (*Design*) | Cómo se definen los objetivos y requisitos del software y cómo se diseña: riesgos, amenazas, requisitos y arquitectura. |
| **Implementación** (*Implementation*) | Cómo se construye y despliega el software y cómo se gestionan sus defectos. |
| **Verificación** (*Verification*) | Cómo se comprueba, con revisiones y pruebas, que el software cumple sus objetivos de seguridad. |
| **Operaciones** (*Operations*) | Cómo se mantienen la confidencialidad, la integridad y la disponibilidad del software ya en operación. |

### Las 15 prácticas y sus 2 streams

Cada práctica tiene dos **streams** (líneas de trabajo) que agrupan actividades complementarias y se pueden mejorar por separado.

| Función | Práctica | Stream A | Stream B |
|---|---|---|---|
| Gobernanza | Estrategia y métricas (*Strategy & Metrics*) | Crear y promover (*Create and Promote*) | Medir y mejorar (*Measure and Improve*) |
| Gobernanza | Políticas y cumplimiento (*Policy & Compliance*) | Políticas y estándares (*Policy and Standards*) | Gestión del cumplimiento (*Compliance Management*) |
| Gobernanza | Educación y orientación (*Education & Guidance*) | Formación y concienciación (*Training and Awareness*) | Organización y cultura (*Organization and Culture*) |
| Diseño | Evaluación de amenazas (*Threat Assessment*) | Perfil de riesgo de la aplicación (*Application Risk Profile*) | Modelado de amenazas (*Threat Modeling*) |
| Diseño | Requisitos de seguridad (*Security Requirements*) | Requisitos del software (*Software Requirements*) | Seguridad de proveedores (*Supplier Security*) |
| Diseño | Arquitectura segura (*Secure Architecture*) | Diseño de la arquitectura (*Architecture Design*) | Gestión de tecnologías (*Technology Management*) |
| Implementación | Construcción segura (*Secure Build*) | Proceso de build (*Build Process*) | Dependencias de software (*Software Dependencies*) |
| Implementación | Despliegue seguro (*Secure Deployment*) | Proceso de despliegue (*Deployment Process*) | Gestión de secretos (*Secret Management*) |
| Implementación | Gestión de defectos (*Defect Management*) | Seguimiento de defectos (*Defect Tracking*) | Métricas y retroalimentación (*Metrics and Feedback*) |
| Verificación | Evaluación de la arquitectura (*Architecture Assessment*) | Validación de la arquitectura (*Architecture Validation*) | Mitigación en la arquitectura (*Architecture Mitigation*) |
| Verificación | Pruebas guiadas por requisitos (*Requirements-driven Testing*) | Verificación de controles (*Control Verification*) | Pruebas de abuso (*Misuse/Abuse Testing*) |
| Verificación | Pruebas de seguridad (*Security Testing*) | Línea base escalable (*Scalable Baseline*) | Comprensión profunda (*Deep Understanding*) |
| Operaciones | Gestión de incidentes (*Incident Management*) | Detección de incidentes (*Incident Detection*) | Respuesta a incidentes (*Incident Response*) |
| Operaciones | Gestión del entorno (*Environment Management*) | Endurecimiento de la configuración (*Configuration Hardening*) | Parches y actualizaciones (*Patching and Updating*) |
| Operaciones | Gestión operativa (*Operational Management*) | Protección de datos (*Data Protection*) | Retiro de sistemas y legado (*System Decommissioning / Legacy Management*) |

### Los 3 niveles de madurez

| Nivel | Objetivo según SAMM | Ejemplo en *Pruebas de seguridad*, stream A |
|---|---|---|
| **1** | Implementación inicial, ad hoc y de mejor esfuerzo de la actividad. | Se analizan las aplicaciones con una herramienta automática. |
| **2** | Proceso consistente y repetible en el que se puede confiar. | Las herramientas se adaptan a la aplicación y al stack (reglas propias). |
| **3** | Máxima eficacia mediante mejora continua basada en retroalimentación oportuna. | El análisis está integrado en el build y en el despliegue. |

El nivel 0 indica que la práctica no se realiza.

## 2.3 Cómo se puntúa

La evaluación responde **una pregunta por actividad** (90 en total). Cada pregunta tiene cuatro respuestas posibles y unos **criterios de calidad** que indican cuándo una respuesta afirmativa es válida:

| Respuesta (ejemplo) | Valor |
|---|---|
| No | 0 |
| Sí, para algunas aplicaciones | 0.25 |
| Sí, para al menos la mitad | 0.5 |
| Sí, para la mayoría o todas | 1 |

A partir de esas respuestas, la SAMM Toolbox calcula:

- **Puntaje del stream** = suma de las respuestas de sus niveles 1, 2 y 3 (de 0 a 3).
- **Puntaje de la práctica** = promedio de sus dos streams (de 0 a 3).
- **Puntaje de la función de negocio** = promedio de sus tres prácticas (de 0 a 3).
- **Puntaje global** = promedio de las cinco funciones.

Ejemplo: si en *Estrategia y métricas* el stream A suma 1 + 0.5 + 0.25 = 1.75 y el stream B suma 0.25, la práctica vale (1.75 + 0.25) / 2 = **1.0**.

Este cálculo es el que implementa `samm/samm_score.py`. Se comprobó que da los mismos valores que la hoja *Scorecard* de la Toolbox oficial abierta en Excel.

## 2.4 Cómo se aplica: el ciclo de SAMM

SAMM propone un ciclo iterativo que este proyecto sigue:

1. **Preparar:** definir el alcance (una aplicación y un equipo) y a los participantes.
2. **Evaluar:** responder las 90 preguntas y obtener el estado actual (*as-is*).
3. **Fijar el objetivo:** decidir qué nivel alcanzar en cada práctica (*to-be*) según el riesgo y la capacidad del equipo.
4. **Definir el plan:** repartir las mejoras en fases dentro de una hoja de ruta.
5. **Implementar:** ejecutar las actividades de cada fase.
6. **Desplegar y medir:** difundir las mejoras y medir su efecto con métricas y KPI para volver a evaluar.

En MediTurno, el paso 6 lo automatiza el workflow `kpis.yml`, y la reevaluación al final de la Fase 3 abre el siguiente ciclo.
