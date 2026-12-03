from vulnerable import guardar, verificar


def test_se_verifica_la_clave_correcta():
    guardado = guardar("clave de ejemplo")
    assert verificar(guardado, "clave de ejemplo")
    assert not verificar(guardado, "otra")


def test_no_se_guarda_la_clave_y_se_usa_sal():
    primero = guardar("clave de ejemplo")
    segundo = guardar("clave de ejemplo")
    assert primero != "clave de ejemplo"
    assert primero != segundo
