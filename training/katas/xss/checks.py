from html.parser import HTMLParser
from vulnerable import saludo


class Etiquetas(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.texto = ""

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)

    def handle_data(self, data):
        self.texto += data


def test_nombre_normal():
    assert saludo("Ana") == "<p>Hola, Ana</p>"


def test_nombre_no_crea_html_ejecutable():
    parser = Etiquetas()
    parser.feed(saludo('<script>alert("x")</script>'))
    assert parser.tags == ["p"]
    assert '<script>alert("x")</script>' in parser.texto
