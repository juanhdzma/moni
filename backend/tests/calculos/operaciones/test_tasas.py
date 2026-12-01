from backend.calculos.catalogo.constantes import TASA_MAX
from backend.calculos.operaciones.tasas import equivalencia_tasa, normalizar_tasa
from ..helpers_operaciones import mensaje_de_error


def test_normalizar_tasa_ea_se_redondea_a_dos_decimales():
    assert normalizar_tasa({"tasa_ea": 12.345, "tasa_tipo": "ea"}) == {"tasa_ea": 12.35}
    assert normalizar_tasa({"tasa_ea": 12.344}) == {"tasa_ea": 12.34}
    assert normalizar_tasa({"tasa_ea": 12.345, "otro": 1}) == {"tasa_ea": 12.35, "otro": 1}


def test_normalizar_tasa_mv_convierte_a_ea():
    assert normalizar_tasa({"tasa_ea": 1, "tasa_tipo": "mv"}) == {"tasa_ea": 12.68}
    assert normalizar_tasa({"tasa_ea": 2.5, "tasa_tipo": "mv"}) == {"tasa_ea": 34.49}


def test_normalizar_tasa_sin_tasa_solo_quita_el_tipo():
    assert normalizar_tasa({"tasa_ea": 0, "tasa_tipo": "mv"}) == {"tasa_ea": 0}
    assert normalizar_tasa({"tasa_ea": None, "tasa_tipo": "mv"}) == {"tasa_ea": None}
    assert normalizar_tasa({"nombre": "x"}) == {"nombre": "x"}


def test_equivalencia_tasa_ea_a_mv():
    assert equivalencia_tasa(12, "ea") == {"texto": "Equivale a 0,95% MV"}


def test_equivalencia_tasa_mv_a_ea():
    assert equivalencia_tasa(1, "mv") == {"texto": "Equivale a 12,68% EA"}


def test_equivalencia_tasa_invalida():
    assert equivalencia_tasa(0, "ea") == equivalencia_tasa(-1, "mv") == {"texto": None}


def test_una_tasa_justo_en_el_tope_se_admite_y_una_mayor_se_explica():
    assert normalizar_tasa({"tasa_ea": TASA_MAX, "tasa_tipo": "ea"})["tasa_ea"] == TASA_MAX
    assert mensaje_de_error(normalizar_tasa, {"tasa_ea": TASA_MAX + 1, "tasa_tipo": "ea"}) == (
        "La tasa efectiva anual no puede superar 1000%", 422
    )
