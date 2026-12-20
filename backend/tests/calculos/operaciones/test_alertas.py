import datetime

from backend.calculos.catalogo.constantes import DIAS_DESACTUALIZADO
from backend.calculos.operaciones.derivados import alertas, es_desactualizado

D = datetime.date
HOY = D(2026, 8, 20)


def test_alertas_combinan_activos_e_inversiones_en_la_pestana_activos():
    viejo, nuevo = "2026-06-01", "2026-08-15"
    texto = "(precios sin actualizar)"
    assert alertas([{"valor_actualizado_en": viejo}], [], HOY) == {"activos": True, "texto_activos": texto}
    inv = [{"tipo": "fija", "valor_actualizado_en": viejo}, {"tipo": "variable", "valor_actualizado_en": nuevo}]
    assert alertas([{"valor_actualizado_en": nuevo}], inv, HOY) == {"activos": False, "texto_activos": texto}
    inv.append({"tipo": "variable", "valor_actualizado_en": viejo})
    assert alertas([], inv, HOY)["activos"] is True
    assert alertas([{"valor_actualizado_en": nuevo}], inv, HOY)["activos"] is True


def test_es_desactualizado_en_el_borde_de_dias():
    hoy = D(2026, 8, 31)
    assert DIAS_DESACTUALIZADO == 30
    assert es_desactualizado("2026-08-01", hoy) is True
    assert es_desactualizado("2026-08-02", hoy) is False
    assert es_desactualizado("2026-08-31", hoy) is False
    assert es_desactualizado("2026-08-02T08:00", hoy) is False
    assert es_desactualizado("2026-08-30", hoy, dias=1) is True
    assert es_desactualizado("2026-08-31", hoy, dias=1) is False
    assert es_desactualizado("2026-08-31", hoy, dias=0) is True


def test_es_desactualizado_sin_fecha_o_invalida_no_alerta():
    assert es_desactualizado(None, D(2026, 8, 31)) is False
    assert es_desactualizado("", D(2026, 8, 31)) is False
    assert es_desactualizado("basura", D(2026, 8, 31)) is False
    assert es_desactualizado("2020-01-01", D(2026, 8, 31)) is True
