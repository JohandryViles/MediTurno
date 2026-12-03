# Capacitación y cultura de seguridad

## Diagnóstico de brechas

La evaluación SAMM del caso registra Educación y orientación (G-EG) en **0,00** al inicio y un objetivo de **1,50**; la formación y concienciación (G-EG-A) pasa de 0,00 a 1,75 y organización y cultura (G-EG-B) de 0,00 a 1,25. Son resultados y objetivos de la evaluación SAMM, no resultados de una encuesta de personas ni prueba de ejecución. El caso describe un equipo de cuatro personas y una aplicación Flask/SQLite todavía en construcción. Las lecciones LA-001 y LA-002 señalan, respectivamente, autorización por objeto y consultas SQL; LA-003 y LA-005 tratan secretos y datos sensibles. Estas lecciones sirven como contexto del caso, no como conteos de un escaneo Semgrep.

### Encuesta inicial: 10 preguntas

Aplicar anónimamente a todas las personas que participan en el proyecto antes de la capacitación; una persona puede desempeñar más de un rol. Preguntas 1–9: escala 1 = nada de acuerdo, 2 = poco, 3 = parcialmente, 4 = de acuerdo, 5 = totalmente de acuerdo. La pregunta 10 permite respuesta libre. Registrar la fecha, el número de participantes y el rol sin nombres. No recoger contraseñas ni datos de pacientes.

1. Conozco los riesgos de los datos personales y de salud que maneja MediTurno.
2. Sé expresar requisitos y criterios de aceptación de seguridad para una historia.
3. Sé evitar inyección SQL mediante consultas parametrizadas.
4. Sé evitar XSS al mostrar datos no confiables.
5. Sé almacenar y verificar contraseñas de forma segura.
6. Sé comprobar que cada usuario accede únicamente a los objetos autorizados.
7. Sé interpretar hallazgos de Semgrep y distinguir posibles falsos positivos.
8. Sé manejar secretos y reducir los permisos del pipeline.
9. Sé a quién consultar o cómo reportar una duda o defecto de seguridad sin temor a represalias.
10. ¿Qué tema o práctica de seguridad necesitas aprender o mejorar?

### Tabulación de resultados

**Estado: pendiente de aplicación.** No se han recibido respuestas y no se calculan porcentajes ni se presentan resultados simulados. Para cada pregunta 1–9, registrar el número de respuestas válidas, la frecuencia de cada opción y el promedio (suma de valores / respuestas válidas). Señalar como brecha prioritaria una media inferior a 3; revisar también temas con respuestas 1 o 2 y agrupar la pregunta 10 por tema, sin reproducir datos personales. Al ser un equipo pequeño, interpretar los porcentajes con cautela y evitar desgloses que identifiquen personas.

| Pregunta | n | 1 | 2 | 3 | 4 | 5 | Promedio | Brecha / acción |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | Pendiente | ? | ? | ? | ? | ? | ? | Completar con respuestas |
| 2 | Pendiente | ? | ? | ? | ? | ? | ? | Completar con respuestas |
| 3 | Pendiente | ? | ? | ? | ? | ? | ? | Completar con respuestas |
| 4 | Pendiente | ? | ? | ? | ? | ? | ? | Completar con respuestas |
| 5 | Pendiente | ? | ? | ? | ? | ? | ? | Completar con respuestas |
| 6 | Pendiente | ? | ? | ? | ? | ? | ? | Completar con respuestas |
| 7 | Pendiente | ? | ? | ? | ? | ? | ? | Completar con respuestas |
| 8 | Pendiente | ? | ? | ? | ? | ? | ? | Completar con respuestas |
| 9 | Pendiente | ? | ? | ? | ? | ? | ? | Completar con respuestas |

## Plan por rol

| Rol | Contenido y práctica | Evidencia | Frecuencia |
|---|---|---|---|
| Desarrollador | SQL parametrizado, XSS, contraseñas, autorización y manejo de datos; realizar las tres katas. | Tests de katas y revisión de un PR con controles. | Inducción de 90 min; microlección mensual de 20 min. |
| QA | Casos de abuso, pruebas negativas de acceso, SQLi y XSS; verificar criterios de seguridad. | Casos de prueba y resultados de regresión. | Inducción de 60 min; microlección mensual. |
| DevOps | Lectura SARIF, reglas Semgrep, secretos, mínimos permisos y revisión de resultados del pipeline. | Análisis de un SARIF y revisión de permisos. | Inducción de 60 min; microlección mensual. |
| Product Owner | Datos sensibles, historias de abuso, criterios de aceptación y priorización según riesgo. | Historia con criterios verificables y priorización. | Inducción de 45 min; microlección mensual. |

### Security Champions

Designar una persona voluntaria del equipo por semestre y una suplente; ambos pueden asumir otro rol. El Champion facilita una conversación de 15 minutos por sprint, ayuda a interpretar hallazgos, acompaña revisiones y propone una microlección mensual. Los defectos y dudas se registran sin culpabilizar a las personas. El equipo conserva la responsabilidad de corregir; los casos que superen su capacidad se elevan al responsable del proyecto. Revisar mensualmente participación, dudas resueltas y acciones abiertas; rotar el rol al cierre del semestre.

## Evaluación de efectividad: Kirkpatrick

| Nivel | Qué medir y cómo | Momento / responsable | Meta inicial propuesta |
|---|---|---|---|
| 1. Reacción | Encuesta anónima de utilidad y claridad, escala 1–5 y comentario opcional. | Tras cada sesión; Champion. | Media ≥ 4/5; registrar n. |
| 2. Aprendizaje | Mismo quiz previo y posterior; diferencia posterior − previo en puntos porcentuales, media de participantes emparejados. | Antes y después; responsable de capacitación. | Mejora media ≥ 15 puntos; registrar pares y puntajes. |
| 3. Conducta | Revisión de PR: proporción de cambios aplicables que incluyen evidencia de pruebas o revisión de seguridad. | Mensual durante tres meses; Champion. | ≥ 80 % de PR aplicables revisados. |
| 4. Resultados | Número de hallazgos recurrentes por módulo y proporción de PR con análisis; comparar periodos con alcance y reglas equivalentes. | Mensual y cierre semestral; DevOps y PO. | Reducir recurrencia respecto a la línea base; ≥ 95 % de PR analizados. |

Estas metas son propuestas, no resultados. La frecuencia de hallazgos depende de cambios en reglas, código y alcance; no atribuir una variación exclusivamente a la capacitación. Sin datos suficientes, informar «sin línea base» y fijarla antes de comparar.

## Calendario semestral de microlecciones

Una sesión de 20 minutos por mes, con ejemplo del caso, práctica breve y retroalimentación. **Prioridad basada en Semgrep pendiente:** aún no hay SARIF real disponible en el repositorio. El siguiente calendario es provisional, basado en riesgos del caso y las katas, no en un top de hallazgos medido.

| Mes | Tema provisional | Actividad / evidencia |
|---|---|---|
| 1 | SQL parametrizado | Kata SQL; verificar entrada maliciosa. |
| 2 | XSS y salida segura | Kata XSS; revisar escape HTML. |
| 3 | Contraseñas y secretos | Kata de contraseñas; identificar datos que no deben registrarse. |
| 4 | Autorización por objeto | Diseñar prueba de acceso a cita ajena (LA-001). |
| 5 | Lectura de Semgrep y SARIF | Clasificar hallazgos reales y revisar reglas sin mapeo. |
| 6 | Revisión de PR y aprendizaje | Revisar indicadores, practicar con un PR y ajustar el semestre siguiente. |

Cuando exista SARIF real, ejecutar el recomendador sobre el periodo acordado, conservar fecha, configuración y alcance del análisis, y sustituir las prioridades provisionales de los primeros meses por el top 3 obtenido. Si hay menos de tres módulos con hallazgos, dejar constancia y completar los espacios con riesgos conocidos; si no hay hallazgos, no inventar un top.

## Conclusiones

MediTurno cuenta con una línea base SAMM que identifica la educación y orientación como área prioritaria, y con lecciones del caso que orientan los primeros ejercicios. El programa propuesto conecta el aprendizaje por rol con las prácticas de revisión y los resultados de Semgrep, y proporciona un mecanismo para medir conocimiento antes y después. La encuesta, la asistencia, la mejora de puntaje y los efectos en PR permanecen pendientes de recolección; por ello todavía no es posible afirmar que la formación haya reducido defectos o alcanzado sus metas. La siguiente acción es aplicar el diagnóstico, ejecutar el escaneo en un entorno compatible y actualizar las prioridades con evidencia real.
