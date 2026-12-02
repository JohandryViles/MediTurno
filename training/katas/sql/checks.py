import sqlite3
from vulnerable import buscar


def test_busqueda_normal():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE pacientes (nombre TEXT)")
    conn.executemany("INSERT INTO pacientes VALUES (?)", [("Ana",), ("Luis",)])
    assert buscar(conn, "Ana") == [("Ana",)]


def test_inyeccion_no_devuelve_otros_pacientes():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE pacientes (nombre TEXT)")
    conn.executemany("INSERT INTO pacientes VALUES (?)", [("Ana",), ("Luis",)])
    assert buscar(conn, "Ana' OR '1'='1") == []
