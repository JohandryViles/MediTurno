from html import escape


def saludo(nombre):
    return f"<p>Hola, {escape(nombre, quote=True)}</p>"
