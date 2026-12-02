def buscar(conn, nombre):
    return conn.execute("SELECT nombre FROM pacientes WHERE nombre = ?", (nombre,)).fetchall()
