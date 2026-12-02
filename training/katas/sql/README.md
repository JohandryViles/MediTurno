# Kata: sql

Evita que los datos alteren la consulta SQLite. Conserva la firma y devuelve las filas encontradas.

1. Ejecuta `python -m pytest training/katas/sql/checks.py` desde la ra?z; inicialmente debe fallar.
2. Modifica ?nicamente `vulnerable.py` hasta que pasen las pruebas.
3. Compara con `solucion/vulnerable.py`. Para comprobar la soluci?n sin sobrescribir tu trabajo, copia `checks.py` y `solucion/vulnerable.py` a un directorio temporal y ejecuta all? `python -m pytest checks.py`.

No uses el c?digo vulnerable en la aplicaci?n real. Los tests no se recogen en la ejecuci?n general porque son ejercicios deliberadamente incompletos.
