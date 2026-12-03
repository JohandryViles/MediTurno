from werkzeug.security import check_password_hash, generate_password_hash


def guardar(password):
    return generate_password_hash(password)


def verificar(guardado, password):
    return check_password_hash(guardado, password)
