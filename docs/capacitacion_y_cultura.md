# Capacitaci?n y cultura de seguridad

## Diagn?stico de brechas

La evaluaci?n SAMM del caso registra Educaci?n y orientaci?n (G-EG) en **0,00** al inicio y un objetivo de **1,50**; la formaci?n y concienciaci?n (G-EG-A) pasa de 0,00 a 1,75 y organizaci?n y cultura (G-EG-B) de 0,00 a 1,25. Son resultados y objetivos de la evaluaci?n SAMM, no resultados de una encuesta de personas ni prueba de ejecuci?n. El caso describe un equipo de cuatro personas y una aplicaci?n Flask/SQLite todav?a en construcci?n. Las lecciones LA-001 y LA-002 se?alan, respectivamente, autorizaci?n por objeto y consultas SQL; LA-003 y LA-005 tratan secretos y datos sensibles. Estas lecciones sirven como contexto del caso, no como conteos de un escaneo Semgrep.

### Encuesta inicial: 10 preguntas

Aplicar an?nimamente a todas las personas que participan en el proyecto antes de la capacitaci?n; una persona puede desempe?ar m?s de un rol. Preguntas 1?9: escala 1 = nada de acuerdo, 2 = poco, 3 = parcialmente, 4 = de acuerdo, 5 = totalmente de acuerdo. La pregunta 10 permite respuesta libre. Registrar la fecha, el n?mero de participantes y el rol sin nombres. No recoger contrase?as ni datos de pacientes.

1. Conozco los riesgos de los datos personales y de salud que maneja MediTurno.
2. S? expresar requisitos y criterios de aceptaci?n de seguridad para una historia.
3. S? evitar inyecci?n SQL mediante consultas parametrizadas.
4. S? evitar XSS al mostrar datos no confiables.
5. S? almacenar y verificar contrase?as de forma segura.
6. S? comprobar que cada usuario accede ?nicamente a los objetos autorizados.
7. S? interpretar hallazgos de Semgrep y distinguir posibles falsos positivos.
8. S? manejar secretos y reducir los permisos del pipeline.
9. S? a qui?n consultar o c?mo reportar una duda o defecto de seguridad sin temor a represalias.
10. ?Qu? tema o pr?ctica de seguridad necesitas aprender o mejorar?

### Tabulaci?n de resultados

**Estado: pendiente de aplicaci?n.** No se han recibido respuestas y no se calculan porcentajes ni se presentan resultados simulados. Para cada pregunta 1?9, registrar el n?mero de respuestas v?lidas, la frecuencia de cada opci?n y el promedio (suma de valores / respuestas v?lidas). Se?alar como brecha prioritaria una media inferior a 3; revisar tambi?n temas con respuestas 1 o 2 y agrupar la pregunta 10 por tema, sin reproducir datos personales. Al ser un equipo peque?o, interpretar los porcentajes con cautela y evitar desgloses que identifiquen personas.

| Pregunta | n | 1 | 2 | 3 | 4 | 5 | Promedio | Brecha / acci?n |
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

| Rol | Contenido y pr?ctica | Evidencia | Frecuencia |
|---|---|---|---|
| Desarrollador | SQL parametrizado, XSS, contrase?as, autorizaci?n y manejo de datos; realizar las tres katas. | Tests de katas y revisi?n de un PR con controles. | Inducci?n de 90 min; microlecci?n mensual de 20 min. |
| QA | Casos de abuso, pruebas negativas de acceso, SQLi y XSS; verificar criterios de seguridad. | Casos de prueba y resultados de regresi?n. | Inducci?n de 60 min; microlecci?n mensual. |
| DevOps | Lectura SARIF, reglas Semgrep, secretos, m?nimos permisos y revisi?n de resultados del pipeline. | An?lisis de un SARIF y revisi?n de permisos. | Inducci?n de 60 min; microlecci?n mensual. |
| Product Owner | Datos sensibles, historias de abuso, criterios de aceptaci?n y priorizaci?n seg?n riesgo. | Historia con criterios verificables y priorizaci?n. | Inducci?n de 45 min; microlecci?n mensual. |

### Security Champions

Designar una persona voluntaria del equipo por semestre y una suplente; ambos pueden asumir otro rol. El Champion facilita una conversaci?n de 15 minutos por sprint, ayuda a interpretar hallazgos, acompa?a revisiones y propone una microlecci?n mensual. Los defectos y dudas se registran sin culpabilizar a las personas. El equipo conserva la responsabilidad de corregir; los casos que superen su capacidad se elevan al responsable del proyecto. Revisar mensualmente participaci?n, dudas resueltas y acciones abiertas; rotar el rol al cierre del semestre.

## Evaluaci?n de efectividad: Kirkpatrick

| Nivel | Qu? medir y c?mo | Momento / responsable | Meta inicial propuesta |
|---|---|---|---|
| 1. Reacci?n | Encuesta an?nima de utilidad y claridad, escala 1?5 y comentario opcional. | Tras cada sesi?n; Champion. | Media ? 4/5; registrar n. |
| 2. Aprendizaje | Mismo quiz previo y posterior; diferencia posterior ? previo en puntos porcentuales, media de participantes emparejados. | Antes y despu?s; responsable de capacitaci?n. | Mejora media ? 15 puntos; registrar pares y puntajes. |
| 3. Conducta | Revisi?n de PR: proporci?n de cambios aplicables que incluyen evidencia de pruebas o revisi?n de seguridad. | Mensual durante tres meses; Champion. | ? 80 % de PR aplicables revisados. |
| 4. Resultados | N?mero de hallazgos recurrentes por m?dulo y proporci?n de PR con an?lisis; comparar periodos con alcance y reglas equivalentes. | Mensual y cierre semestral; DevOps y PO. | Reducir recurrencia respecto a la l?nea base; ? 95 % de PR analizados. |

Estas metas son propuestas, no resultados. La frecuencia de hallazgos depende de cambios en reglas, c?digo y alcance; no atribuir una variaci?n exclusivamente a la capacitaci?n. Sin datos suficientes, informar ?sin l?nea base? y fijarla antes de comparar.

## Calendario semestral de microlecciones

Una sesi?n de 20 minutos por mes, con ejemplo del caso, pr?ctica breve y retroalimentaci?n. **Prioridad basada en Semgrep pendiente:** a?n no hay SARIF real disponible en el repositorio. El siguiente calendario es provisional, basado en riesgos del caso y las katas, no en un top de hallazgos medido.

| Mes | Tema provisional | Actividad / evidencia |
|---|---|---|
| 1 | SQL parametrizado | Kata SQL; verificar entrada maliciosa. |
| 2 | XSS y salida segura | Kata XSS; revisar escape HTML. |
| 3 | Contrase?as y secretos | Kata de contrase?as; identificar datos que no deben registrarse. |
| 4 | Autorizaci?n por objeto | Dise?ar prueba de acceso a cita ajena (LA-001). |
| 5 | Lectura de Semgrep y SARIF | Clasificar hallazgos reales y revisar reglas sin mapeo. |
| 6 | Revisi?n de PR y aprendizaje | Revisar indicadores, practicar con un PR y ajustar el semestre siguiente. |

Cuando exista SARIF real, ejecutar el recomendador sobre el periodo acordado, conservar fecha, configuraci?n y alcance del an?lisis, y sustituir las prioridades provisionales de los primeros meses por el top 3 obtenido. Si hay menos de tres m?dulos con hallazgos, dejar constancia y completar los espacios con riesgos conocidos; si no hay hallazgos, no inventar un top.

## Conclusiones

MediTurno cuenta con una l?nea base SAMM que identifica la educaci?n y orientaci?n como ?rea prioritaria, y con lecciones del caso que orientan los primeros ejercicios. El programa propuesto conecta el aprendizaje por rol con las pr?cticas de revisi?n y los resultados de Semgrep, y proporciona un mecanismo para medir conocimiento antes y despu?s. La encuesta, la asistencia, la mejora de puntaje y los efectos en PR permanecen pendientes de recolecci?n; por ello todav?a no es posible afirmar que la formaci?n haya reducido defectos o alcanzado sus metas. La siguiente acci?n es aplicar el diagn?stico, ejecutar el escaneo en un entorno compatible y actualizar las prioridades con evidencia real.
