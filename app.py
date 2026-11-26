"""Punto de partida de MediTurno."""

import sqlite3
from pathlib import Path

from flask import Flask, g

app = Flask(__name__)
app.config["DATABASE"] = Path(app.instance_path) / "mediturno.sqlite3"


def get_db():
    """Abre una conexión SQLite para la solicitud actual cuando se necesita."""
    if "db" not in g:
        Path(app.instance_path).mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.get("/")
def index():
    return "MediTurno: proyecto en construcción."


if __name__ == "__main__":
    app.run()
