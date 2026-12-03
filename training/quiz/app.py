"""Evaluación local antes y después de la capacitación."""
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
CAMPOS = ["participante", "fase", "fecha", "aciertos", "total", "porcentaje"]


def registrar(ruta, participante, fase, aciertos, total):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    existe = ruta.exists() and ruta.stat().st_size > 0
    with ruta.open("a", encoding="utf-8", newline="") as archivo:
        writer = csv.DictWriter(archivo, fieldnames=CAMPOS)
        if not existe:
            writer.writeheader()
        writer.writerow(dict(participante=participante, fase=fase,
                             fecha=datetime.now(timezone.utc).isoformat(),
                             aciertos=aciertos, total=total,
                             porcentaje=round(aciertos * 100 / total, 2)))


def mejora(ruta):
    """Empareja el último previo con posteriores registrados después de él."""
    registros = {}
    with Path(ruta).open(encoding="utf-8", newline="") as archivo:
        for fila in csv.DictReader(archivo):
            participante = fila["participante"]
            if fila["fase"] == "previo":
                registros[participante] = {"previo": float(fila["porcentaje"])}
            elif fila["fase"] == "posterior" and participante in registros:
                registros[participante]["posterior"] = float(fila["porcentaje"])
    diferencias = [f["posterior"] - f["previo"] for f in registros.values()
                   if "previo" in f and "posterior" in f]
    return (sum(diferencias) / len(diferencias), len(diferencias)) if diferencias else (None, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=BASE / "resultados.csv")
    parser.add_argument("--resumen", action="store_true")
    args = parser.parse_args()
    if args.resumen:
        if not args.csv.exists():
            print("Todavía no hay resultados.")
            return
        valor, n = mejora(args.csv)
        print(f"Mejora promedio: {valor:+.2f} puntos porcentuales ({n} participantes)." if n else "Sin participantes con ambas fases.")
        return
    participante = input("Identificador anónimo del participante: ").strip()
    if not participante:
        parser.error("el identificador no puede estar vacío")
    fase = input("Fase (previo/posterior): ").strip().lower()
    if fase not in ("previo", "posterior"):
        parser.error("la fase debe ser previo o posterior")
    preguntas = json.loads((BASE / "preguntas.json").read_text(encoding="utf-8"))
    aciertos = 0
    for pregunta in preguntas:
        print("\n" + pregunta["pregunta"])
        for i, opcion in enumerate(pregunta["opciones"], 1):
            print(f"  {i}. {opcion}")
        while True:
            respuesta = input("Respuesta: ").strip()
            if respuesta.isdigit() and 1 <= int(respuesta) <= len(pregunta["opciones"]):
                break
            print("Ingresa el número de una opción válida.")
        aciertos += int(int(respuesta) - 1 == pregunta["correcta"])
    registrar(args.csv, participante, fase, aciertos, len(preguntas))
    print(f"Puntaje: {aciertos}/{len(preguntas)} ({aciertos * 100 / len(preguntas):.2f} %).")


if __name__ == "__main__":
    main()
