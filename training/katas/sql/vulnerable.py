def buscar(conn, nombre):
    return conn.execute(f"SELECT nombre FROM pacientes WHERE nombre = '{nombre}'").fetchall()
