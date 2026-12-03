# Kata: passwords

Sustituye el texto plano por un hash de contraseñas con sal y verificación segura. Usa Werkzeug, dependencia de Flask.

1. Ejecuta `python -m pytest training/katas/passwords/checks.py` desde la raíz; inicialmente debe fallar.
2. Modifica únicamente `vulnerable.py` hasta que pasen las pruebas.
3. Compara con `solucion/vulnerable.py`. Para comprobar la solución sin sobrescribir tu trabajo, copia `checks.py` y `solucion/vulnerable.py` a un directorio temporal y ejecuta allí `python -m pytest checks.py`.

No uses el código vulnerable en la aplicación real. Los tests no se recogen en la ejecución general porque son ejercicios deliberadamente incompletos.
