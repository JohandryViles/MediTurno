# Capacitación de seguridad de MediTurno

## Evaluación antes y después

Instala las dependencias con `pip install -r requirements.txt`. Ejecuta `python training/quiz/app.py` antes de la formación y de nuevo después, usando el mismo identificador seudónimo y seleccionando la fase adecuada. El banco y el orden son iguales para ambas fases; evita compartir las respuestas antes de la evaluación posterior. Los datos se guardan por defecto en `training/quiz/resultados.csv`, excluido de Git. Con `--csv ruta.csv` puedes elegir otro archivo; protégelo y no lo subas al repositorio. Usa `python training/quiz/app.py --resumen` para calcular el cambio medio en puntos porcentuales. Para cada identificador se usa el último intento previo y el último posterior registrado después de ese previo. Un nuevo previo inicia otro ciclo: hasta registrar su posterior, esa persona queda fuera del promedio. No se calcula una mejora cuando no hay parejas completas. No se solicita nombre ni datos clínicos.

## Ejercicios

Cada carpeta de `katas/` explica cómo ejecutar su prueba intencionalmente fallida y cómo comprobar la solución. El nombre `checks.py` evita que pytest recoja automáticamente los ejercicios sin completar. Las pruebas de las herramientas se ejecutan con `python -m pytest training/tests`.

Los demás temas del recomendador tienen actividades breves en [módulos de capacitación](modulos.md).

## Recomendaciones para Alejo

Genera SARIF con Semgrep en el entorno compatible del pipeline, por ejemplo `semgrep scan --config auto --sarif --output semgrep.sarif .`, y ejecuta:

```bash
python training/recomendar.py semgrep.sarif --salida recomendacion.md
```

La salida es Markdown para adjuntar o publicar como comentario del PR. Sin `--salida` se escribe en stdout. El recomendador procesa todos los `runs` y cuenta cada resultado una vez por módulo: usa primero el ID exacto en `reglas`, o el primer CWE reconocido en orden alfabético de los metadatos de la regla o del resultado. En `mapping.yml` agrega IDs observados bajo `reglas` o CWE bajo `cwes` con `modulo` y `titulo`; reglas desconocidas se enumeran para completar el mapeo. El top 3 agrupa por módulo y desempata por identificador. Los conteos reflejan los resultados del SARIF recibido: para recomendar solo hallazgos del PR, el pipeline debe suministrar un SARIF ya filtrado al PR. Para el calendario, usar un SARIF representativo del periodo, no asumir que un PR representa todo el semestre. El programa devuelve código 1 ante entrada o mapeo inválidos. No publica comentarios ni configura el pipeline.
