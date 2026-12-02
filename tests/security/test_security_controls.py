import logging
import sys
from pathlib import Path
import pytest

# Asegurar que la raíz del proyecto esté en el path de Python
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app import app as flask_app


@pytest.fixture
def client(tmp_path):
    flask_app.config["TESTING"] = True
    flask_app.config["SECRET_KEY"] = "test-secret-key"
    # Cada caso obtiene una BD limpia para que el bloqueo probado en un test
    # no interfiera con autenticaciones de casos posteriores.
    flask_app.config["DATABASE"] = tmp_path / "mediturno.sqlite3"
    with flask_app.test_client() as client:
        yield client


def login(client, email, password):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=False,
    )


# 1. IDOR - Un paciente no puede ver la cita de otro paciente
def test_idor_paciente_no_accede_cita_ajena(client):
    login(client, "paciente1@mediturno.local", "ClaveSegura123!")
    resp = client.get("/citas/2")
    assert resp.status_code in (403, 404), "Vulnerable a IDOR: permitió ver cita ajena"


# 2. IDOR - Un paciente no puede cancelar ni modificar la cita de otro
def test_idor_paciente_no_cancela_cita_ajena(client):
    login(client, "paciente1@mediturno.local", "ClaveSegura123!")
    resp = client.post("/citas/2/cancelar")
    assert resp.status_code in (
        403,
        404,
    ), "Vulnerable a IDOR: permitió modificar cita ajena"


# 3. Inyección SQL en el buscador de médicos/especialidades
def test_sqli_en_buscador(client):
    login(client, "paciente1@mediturno.local", "ClaveSegura123!")
    payload_sqli = "' OR 1=1 --"
    resp = client.get(f"/buscar?q={payload_sqli}")
    assert resp.status_code == 200, "El endpoint /buscar no existe o falló"
    assert (
        b"admin@mediturno" not in resp.data
    ), "Vulnerable a SQLi: expuso registros no autorizados"


# 4. Bloqueo tras varios intentos fallidos de login
def test_bloqueo_fuerza_bruta_login(client):
    for _ in range(5):
        login(client, "paciente1@mediturno.local", "ClaveIncorrecta!")
    resp_bloqueado = login(client, "paciente1@mediturno.local", "ClaveSegura123!")
    assert resp_bloqueado.status_code in (
        403,
        429,
    ), "No bloqueó la cuenta tras 5 intentos fallidos"


# 5. Cabeceras de seguridad HTTP presentes
def test_cabeceras_seguridad_presentes(client):
    resp = client.get("/")
    headers = resp.headers
    assert headers.get("X-Content-Type-Options") == "nosniff"
    assert headers.get("X-Frame-Options") in ("DENY", "SAMEORIGIN")
    assert "Content-Security-Policy" in headers


# 6. Expiración de sesión por inactividad
def test_expiracion_sesion(client):
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["last_activity"] = 0
    resp = client.get("/mis-citas")
    assert resp.status_code in (302, 401), "La sesión expirada no redirigió al login"


# 7. La contraseña en texto plano nunca aparece en los logs
def test_contrasena_no_aparece_en_logs(client, caplog):
    secreto = "SuperSecretoPaciente2026!"
    with caplog.at_level(logging.DEBUG):
        login(client, "paciente1@mediturno.local", secreto)
    assert (
        secreto not in caplog.text
    ), "Fuga de información: contraseña registrada en logs"


# 8. Control de acceso: paciente no accede al panel de médico
def test_paciente_no_accede_panel_medico(client):
    login(client, "paciente1@mediturno.local", "ClaveSegura123!")
    resp = client.get("/medico/panel")
    assert resp.status_code == 403, "Se esperaba 403 Forbidden para rol paciente"


# 9. Control de acceso: médico no accede al panel de administrador
def test_medico_no_accede_panel_admin(client):
    login(client, "medico1@mediturno.local", "ClaveMedico123!")
    resp = client.get("/admin/usuarios")
    assert resp.status_code == 403, "Se esperaba 403 Forbidden para rol médico"


# 10. Prevención de XSS reflejado en parámetros de búsqueda
def test_xss_reflejado_buscador(client):
    login(client, "paciente1@mediturno.local", "ClaveSegura123!")
    payload_xss = "<script>alert('xss')</script>"
    resp = client.get(f"/buscar?q={payload_xss}")
    assert resp.status_code == 200
    assert (
        payload_xss.encode() not in resp.data
    ), "Vulnerable a XSS reflejado sin escapar"
