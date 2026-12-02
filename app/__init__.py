"""Aplicación de demostración MediTurno con controles de seguridad básicos."""

import csv
import os
import secrets
import sqlite3
import time
from pathlib import Path

from flask import Flask, abort, g, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32),
    DATABASE=Path(os.environ.get("MEDITURNO_DATABASE", Path(__file__).resolve().parents[1] / "instance" / "mediturno.sqlite3")),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
    PERMANENT_SESSION_LIFETIME=1200,
    MAX_LOGIN_ATTEMPTS=5,
    SESSION_IDLE_SECONDS=1200,
)

DEMO_USERS_FILE = Path(__file__).resolve().parents[1] / "data" / "usuarios_demo.csv"


def get_db():
    if "db" not in g:
        Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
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
            id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL, role TEXT NOT NULL,
            failed_attempts INTEGER NOT NULL DEFAULT 0, locked_until REAL NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY, patient_id INTEGER NOT NULL, doctor_id INTEGER NOT NULL,
            date TEXT NOT NULL, reason TEXT NOT NULL,
            FOREIGN KEY(patient_id) REFERENCES users(id),
            FOREIGN KEY(doctor_id) REFERENCES users(id)
        );
    """)
    with DEMO_USERS_FILE.open(encoding="utf-8", newline="") as demo_file:
        demo_users = list(csv.DictReader(demo_file))
    for user_id, demo_user in enumerate(demo_users, start=1):
        email = demo_user["email"].strip().lower()
        password = demo_user["contrasena"]
        role = demo_user["rol"]
        existing = db.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,)).fetchone()
        if existing is None:
            db.execute(
                "INSERT INTO users(id,email,password_hash,role) VALUES(?,?,?,?)",
                (user_id, email, generate_password_hash(password, method="scrypt"), role),
            )
        elif len(existing["password_hash"]) == 32:
            # Migra la base de datos de laboratorio anterior y retira los hashes MD5.
            db.execute(
                "UPDATE users SET password_hash=?, failed_attempts=0, locked_until=0 WHERE id=?",
                (generate_password_hash(password, method="scrypt"), user_id),
            )
    db.execute("""
        INSERT OR IGNORE INTO appointments(id,patient_id,doctor_id,date,reason)
        VALUES (1,1,2,'2026-12-10 09:00','Consulta general'),
               (2,3,2,'2026-12-10 10:00','Resultado de laboratorio confidencial')
    """)
    db.commit()


@app.before_request
def before_request():
    init_db()
    last_activity = session.get("last_activity")
    if session.get("user_id") and last_activity is not None and time.time() - last_activity > app.config["SESSION_IDLE_SECONDS"]:
        session.clear()
    elif session.get("user_id"):
        session["last_activity"] = time.time()


@app.after_request
def add_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Content-Security-Policy", "default-src 'self'; object-src 'none'; frame-ancestors 'none'")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Cache-Control", "no-store")
    return response


@app.get("/")
def index():
    return "MediTurno: agenda clínica"


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return "Iniciar sesión"
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    now = time.time()
    if user and user["locked_until"] > now:
        return "Cuenta temporalmente bloqueada", 429
    valid = bool(user and check_password_hash(user["password_hash"], password))
    if not valid:
        if user:
            attempts = user["failed_attempts"] + 1
            locked_until = now + 900 if attempts >= app.config["MAX_LOGIN_ATTEMPTS"] else 0
            db.execute("UPDATE users SET failed_attempts=?, locked_until=? WHERE id=?", (attempts, locked_until, user["id"]))
            db.commit()
        return "Credenciales inválidas", 401
    db.execute("UPDATE users SET failed_attempts=0, locked_until=0 WHERE id=?", (user["id"],))
    db.commit()
    session.clear()
    session.permanent = True
    session["user_id"] = user["id"]
    session["role"] = user["role"]
    session["last_activity"] = now
    return redirect("/mis-citas")


@app.post("/registro")
def registro():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    if not email or len(password) < 12:
        return "Correo y contraseña de al menos 12 caracteres requeridos", 400
    try:
        get_db().execute(
            "INSERT INTO users(email,password_hash,role) VALUES(?,?,?)",
            (email, generate_password_hash(password, method="scrypt"), "patient"),
        )
        get_db().commit()
    except sqlite3.IntegrityError:
        return "No se pudo crear la cuenta", 409
    return "Cuenta creada", 201


def require_user(*roles):
    user_id = session.get("user_id")
    if not user_id:
        abort(401)
    if roles and session.get("role") not in roles:
        abort(403)
    return user_id


@app.get("/buscar")
def buscar():
    require_user()
    q = request.args.get("q", "")[:100]
    rows = get_db().execute("SELECT email FROM users WHERE email LIKE ?", (f"%{q}%",)).fetchall()
    return render_template("buscar.html", query=q, users=rows)


@app.get("/mis-citas")
def mis_citas():
    user_id = require_user()
    role = session.get("role")
    db = get_db()
    if role == "admin":
        rows = db.execute("SELECT * FROM appointments ORDER BY date").fetchall()
    elif role == "doctor":
        rows = db.execute("SELECT * FROM appointments WHERE doctor_id=? ORDER BY date", (user_id,)).fetchall()
    else:
        rows = db.execute("SELECT * FROM appointments WHERE patient_id=? ORDER BY date", (user_id,)).fetchall()
    return render_template("citas.html", appointments=rows)


@app.get("/paciente/panel")
def panel_paciente():
    require_user("patient")
    return redirect("/mis-citas")


def get_authorized_appointment(cita_id):
    user_id = require_user()
    cita = get_db().execute("SELECT * FROM appointments WHERE id=?", (cita_id,)).fetchone()
    if cita is None:
        abort(404)
    role = session.get("role")
    if role == "admin" or (role == "doctor" and cita["doctor_id"] == user_id) or (role == "patient" and cita["patient_id"] == user_id):
        return cita
    abort(404)


@app.get("/citas/<int:cita_id>")
def ver_cita(cita_id):
    cita = get_authorized_appointment(cita_id)
    return render_template("cita.html", appointment=cita)


@app.post("/citas/<int:cita_id>/cancelar")
def cancelar_cita(cita_id):
    get_authorized_appointment(cita_id)
    db = get_db()
    db.execute("DELETE FROM appointments WHERE id=?", (cita_id,))
    db.commit()
    return "Cita cancelada"


@app.get("/medico/panel")
def panel_medico():
    user_id = require_user("doctor", "admin")
    if session.get("role") == "admin":
        rows = get_db().execute("SELECT * FROM appointments ORDER BY date").fetchall()
    else:
        rows = get_db().execute("SELECT * FROM appointments WHERE doctor_id=? ORDER BY date", (user_id,)).fetchall()
    return render_template("citas.html", appointments=rows)


@app.get("/admin/panel")
def panel_admin():
    require_user("admin")
    totals = get_db().execute("SELECT COUNT(*) AS appointments FROM appointments").fetchone()
    return f"Panel administrador: {totals['appointments']} citas"


@app.get("/admin/usuarios")
def admin_usuarios():
    require_user("admin")
    users = get_db().execute("SELECT email, role FROM users ORDER BY email").fetchall()
    return render_template("usuarios.html", users=users)


@app.get("/archivo")
def archivo():
    require_user("admin")
    upload_root = (Path(app.root_path) / "uploads").resolve()
    target = (upload_root / request.args.get("name", "")).resolve()
    if upload_root not in target.parents or not target.is_file():
        abort(404)
    return target.read_text(encoding="utf-8")


@app.get("/vista-previa")
def vista_previa():
    require_user("doctor", "admin")
    # El servicio de vista previa utiliza un destino fijo y nunca acepta una URL del cliente.
    return "Vista previa del directorio clínico disponible."


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
