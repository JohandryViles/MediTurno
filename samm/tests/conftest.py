import sys
from pathlib import Path

# Los scripts de samm/ se ejecutan como archivos sueltos (python samm/samm_score.py),
# así que las pruebas los importan agregando la carpeta samm/ al path.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
