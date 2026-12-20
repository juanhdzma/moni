from functools import partial

from backend.calculos.operaciones import listados as L
from backend.tests.calculos import helpers_calculos

tx = partial(helpers_calculos.tx, fecha="2026-08-01", notas="")


CATEGORIAS = {
    "ingreso": [{"nombre": "Salario", "sistema": False}, {"nombre": "Extra", "sistema": False}],
    "gasto": [{"nombre": "Comida", "sistema": False}, {"nombre": "Ocio", "sistema": False}],
}
PASIVOS = [
    {"id": 1, "nombre": "Visa", "es_tarjeta": 1},
    {"id": 2, "nombre": "Préstamo", "es_tarjeta": 0},
    {"id": 3, "nombre": "Master", "es_tarjeta": True},
]


def test_opciones_tx_nueva_ofrece_gasto_y_la_fecha_de_hoy():
    assert L.opciones_tx(CATEGORIAS, PASIVOS, None, "2026-08-20") == {
        "tarjetas": [{"id": 1, "nombre": "Visa"}, {"id": 3, "nombre": "Master"}],
        "categorias": {"ingreso": ["Salario", "Extra"], "gasto": ["Comida", "Ocio"]},
        "categoria_default": {"ingreso": "Salario", "gasto": "Comida"},
        "inicial": {"tipo": "gasto", "categoria": "Comida", "tarjeta_id": None, "fecha": "2026-08-20"},
    }


def test_opciones_tx_edicion_de_ingreso_conserva_categoria_y_fecha():
    r = L.opciones_tx(CATEGORIAS, PASIVOS, tx("ingreso", "Extra", 5, fecha="2026-03-04T08:15"), "ahora")
    assert r["inicial"] == {"tipo": "ingreso", "categoria": "Extra", "tarjeta_id": None, "fecha": "2026-03-04"}


def test_opciones_tx_edicion_de_gasto_con_tarjeta_conserva_la_tarjeta():
    r = L.opciones_tx(CATEGORIAS, PASIVOS, tx("gasto", "Ocio", 5, tarjeta_id=3, fecha="2026-03-04"), "ahora")
    assert r["inicial"] == {"tipo": "gasto", "categoria": "Ocio", "tarjeta_id": 3, "fecha": "2026-03-04"}


def test_opciones_tx_tarjeta_que_ya_no_existe_o_no_es_tarjeta_se_descarta():
    assert L.opciones_tx(CATEGORIAS, PASIVOS, tx("gasto", "Ocio", 5, tarjeta_id=99), "a")["inicial"]["tarjeta_id"] is None
    assert L.opciones_tx(CATEGORIAS, PASIVOS, tx("gasto", "Ocio", 5, tarjeta_id=2), "a")["inicial"]["tarjeta_id"] is None
    assert L.opciones_tx(CATEGORIAS, PASIVOS, tx("gasto", "Ocio", 5, tarjeta_id=1), "a")["inicial"]["tarjeta_id"] == 1


def test_opciones_tx_agrega_la_categoria_borrada_del_tx_solo_a_su_tipo():
    r = L.opciones_tx(CATEGORIAS, PASIVOS, tx("gasto", "Vieja", 5), "a")
    assert r["categorias"] == {"ingreso": ["Salario", "Extra"], "gasto": ["Comida", "Ocio", "Vieja"]}
    assert r["categoria_default"]["gasto"] == "Comida" and r["inicial"]["categoria"] == "Vieja"
    assert [c["nombre"] for c in CATEGORIAS["gasto"]] == ["Comida", "Ocio"]
    r = L.opciones_tx(CATEGORIAS, PASIVOS, tx("ingreso", "Vieja", 5), "a")
    assert r["categorias"]["ingreso"] == ["Salario", "Extra", "Vieja"] and r["categorias"]["gasto"] == ["Comida", "Ocio"]


def test_opciones_tx_sin_categorias_usa_cadena_vacia():
    r = L.opciones_tx({"ingreso": [], "gasto": []}, [], None, "a")
    assert r["categoria_default"] == {"ingreso": "", "gasto": ""} and r["inicial"]["categoria"] == "" and r["tarjetas"] == []
    r = L.opciones_tx({"ingreso": [], "gasto": []}, [], tx("gasto", "", 5), "a")
    assert r["inicial"]["categoria"] == ""


def test_opciones_tx_deja_solo_el_dia_del_tx():
    for fecha, esperado in [("2026-03-04", "2026-03-04"), ("2026-03-04T08:15", "2026-03-04"),
                            ("2026-03-04 08:15:30", "2026-03-04"), ("basura", ""), ("", "")]:
        assert L.opciones_tx(CATEGORIAS, [], tx("gasto", "Ocio", 1, fecha=fecha), "a")["inicial"]["fecha"] == esperado
