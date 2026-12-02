# Capacitaci?n de seguridad de MediTurno

## Evaluaci?n antes y despu?s

Instala las dependencias con `pip install -r requirements.txt`. Ejecuta `python training/quiz/app.py` antes de la formaci?n y de nuevo despu?s, usando el mismo identificador seud?nimo y seleccionando la fase adecuada. El banco y el orden son iguales para ambas fases; evita compartir las respuestas antes de la evaluaci?n posterior. Los datos se guardan por defecto en `training/quiz/resultados.csv`, excluido de Git. Con `--csv ruta.csv` puedes elegir otro archivo; prot?gelo y no lo subas al repositorio. Usa `python training/quiz/app.py --resumen` para calcular el cambio medio en puntos porcentuales. Se usa el ?ltimo intento registrado de cada fase para cada identificador y se excluyen las personas sin pareja completa; no se calcula una mejora cuando no hay parejas. No se solicita nombre ni datos cl?nicos.

## Ejercicios

Cada carpeta de `katas/` explica c?mo ejecutar su prueba intencionalmente fallida y c?mo comprobar la soluci?n. El nombre `checks.py` evita que pytest recoja autom?ticamente los ejercicios sin completar. Las pruebas de las herramientas se ejecutan con `python -m pytest training/tests`.

## Recomendaciones para Alejo

Genera SARIF con Semgrep en el entorno compatible del pipeline, por ejemplo `semgrep scan --config auto --sarif --output semgrep.sarif .`, y ejecuta:

```bash
python training/recomendar.py semgrep.sarif --salida recomendacion.md
```

La salida es Markdown para adjuntar o publicar como comentario del PR. Sin `--salida` se escribe en stdout. El recomendador procesa todos los `runs` y cuenta cada resultado una vez por m?dulo: usa primero el ID exacto en `reglas`, o el primer CWE reconocido en orden alfab?tico de los metadatos de la regla o del resultado. En `mapping.yml` agrega IDs observados bajo `reglas` o CWE bajo `cwes` con `modulo` y `titulo`; reglas desconocidas se enumeran para completar el mapeo. El top 3 agrupa por m?dulo y desempata por identificador. Los conteos reflejan los resultados del SARIF recibido: para recomendar solo hallazgos del PR, el pipeline debe suministrar un SARIF ya filtrado al PR. Para el calendario, usar un SARIF representativo del periodo, no asumir que un PR representa todo el semestre. El programa devuelve c?digo 1 ante entrada o mapeo inv?lidos. No publica comentarios ni configura el pipeline.
