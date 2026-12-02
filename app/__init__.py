"""Versión vulnerable de laboratorio de MediTurno. No desplegar."""

import hashlib
import logging
import os
import sqlite3
from pathlib import Path

import requests
from flask import Flask, abort, g, redirect, request, session

app = Flask(__name__)
app.config["SECRET_KEY"] = "mediturno-demo-secret-2026"
app.config["DATABASE"] = Path(app.instance_path) / "mediturno.sqlite3"


def get_db():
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


def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, email TEXT UNIQUE, password_hash TEXT, role TEXT
        );
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY, patient_id INTEGER, doctor_id INTEGER,
            date TEXT, reason TEXT
        );
        INSERT OR IGNORE INTO users VALUES
            (1, 'paciente1@mediturno.local', '""" + hashlib.md5(b"ClaveSegura123!").hexdigest() + """', 'patient'),
            (2, 'medico1@mediturno.local', '""" + hashlib.md5(b"ClaveMedico123!").hexdigest() + """', 'doctor'),
            (3, 'admin@mediturno.local', '""" + hashlib.md5(b"AdminDemo123!").hexdigest() + """', 'admin');
        INSERT OR IGNORE INTO appointments VALUES
            (1, 1, 2, '2026-12-10 09:00', 'Consulta general'),
            (2, 3, 2, '2026-12-10 10:00', 'Resultado de laboratorio confidencial');
    """)
    db.commit()


@app.before_request
def ensure_db():
    init_db()


@app.get("/")
def index():
    return "MediTurno: agenda clínica"


@app.post("/login")
def login():
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    logging.warning("Intento de acceso: email=%s password=%s", email, password)
    digest = hashlib.md5(password.encode()).hexdigest()
    user = get_db().execute(
        f"SELECT * FROM users WHERE email = '{email}' AND password_hash = '{digest}'"
    ).fetchone()
    if not user:
        return "Credenciales inválidas", 401
    session["user_id"] = user["id"]
    session["role"] = user["role"]
    return redirect("/mis-citas")


@app.get("/buscar")
def buscar():
    q = request.args.get("q", "")
    rows = get_db().execute(f"SELECT email FROM users WHERE email LIKE '%{q}%'").fetchall()
    # Construcción directa de HTML con entrada controlada por quien hace la solicitud.
    return "<h1>Resultados para " + q + "</h1>" + "".join(f"<p>{r['email']}</p>" for r in rows)


@app.get("/mis-citas")
def mis_citas():
    if not session.get("user_id"):
        return redirect("/login")
    rows = get_db().execute("SELECT * FROM appointments").fetchall()
    return "<br>".join(f"{r['id']}: {r['reason']}" for r in rows)


@app.get("/citas/<int:cita_id>")
def ver_cita(cita_id):
    cita = get_db().execute("SELECT * FROM appointments WHERE id=?", (cita_id,)).fetchone()
    if cita is None:
        abort(404)
    return f"Cita {cita['id']}: {cita['reason']}"


@app.post("/citas/<int:cita_id>/cancelar")
def cancelar_cita(cita_id):
    get_db().execute("DELETE FROM appointments WHERE id=?", (cita_id,))
    get_db().commit()
    return "Cita cancelada"


@app.get("/medico/panel")
def panel_medico():
    return "Panel médico: todas las citas"


@app.get("/admin/usuarios")
def admin_usuarios():
    return "<br>".join(r["email"] for r in get_db().execute("SELECT email FROM users"))


@app.get("/archivo")
def archivo():
    name = request.args.get("name", "")
    return (Path(app.root_path) / "uploads" / name).read_text(encoding="utf-8")


@app.get("/vista-previa")
def vista_previa():
    url = request.args.get("url", "")
    return requests.get(url, timeout=3).text


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "1") == "1")
