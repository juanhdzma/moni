import datetime

import pytest

from backend.calculos.base.errores import ErrorDeDominio

from backend.calculos.base import fechas as F

D = datetime.date


@pytest.mark.parametrize("entrada,esperado", [
    (None, ""), ("", ""), ("2026-08-03", "2026-08-03"), ("  2026-08-03  ", "2026-08-03"),
    ("2026-08-03T14:05", "2026-08-03T14:05"), ("2026-08-03 14:05", "2026-08-03T14:05"),
    ("2026-08-03T14:05:59", "2026-08-03T14:05"), ("3/8/2026", "3/8/2026"), ("basura", "basura"),
])
def test_normalizar_fecha(entrada, esperado):
    assert F.normalizar_fecha(entrada) == esperado


def test_parse_fecha():
    assert F.parse_fecha("2026-08-03T14:05") == D(2026, 8, 3)
    assert F.parse_fecha("3/8/2026") is None
    assert F.parse_fecha("2026-13-45") is None and F.parse_fecha("") is None and F.parse_fecha(None) is None


def test_parse_fecha_hora():
    assert F.parse_fecha_hora("2026-08-03") == datetime.datetime(2026, 8, 3, 0, 0)
    assert F.parse_fecha_hora("2026-08-03T14:05") == datetime.datetime(2026, 8, 3, 14, 5)
    assert F.parse_fecha_hora("2026-08-03T14:05:59") == datetime.datetime(2026, 8, 3, 14, 5)
    assert F.parse_fecha_hora("3/8/2026 09:07") is None
    assert F.parse_fecha_hora("2026-08-03T25:00") is None
    assert F.parse_fecha_hora("2026-08-03T14:61") is None
    assert F.parse_fecha_hora("nope") is None


@pytest.mark.parametrize("s,ok", [
    ("2026-08-03", True), ("2026-08-03T14:05", True), ("2026-08-03 14:05", True), ("2026-08-03T14:05:59", True),
    ("2026-08-03T14:05:59.1", False), ("2026-08-0", False), ("2026-08-03T14", False), ("2026-08-03T14:0", False),
    ("2026-13-45", False), ("2026-08-03T24:00", False), ("3/8/2026", False), ("", False), ("2026-08-03Z", False),
])
def test_es_fecha_iso(s, ok):
    assert F.es_fecha_iso(s) is ok


def test_mes_de():
    assert F.mes_de("2026-08-03T10:00") == "2026-08" and F.mes_de(None) == ""


def test_sumar_meses_ancla_y_recorta_el_dia():
    assert F.sumar_meses(D(2026, 1, 31), 1, 31) == D(2026, 2, 28)
    assert F.sumar_meses(D(2024, 1, 31), 1, 31) == D(2024, 2, 29)
    assert F.sumar_meses(D(2026, 12, 15), 1, 15) == D(2027, 1, 15)
    assert F.sumar_meses(D(2026, 1, 15), -1, 15) == D(2025, 12, 15)
    assert F.sumar_meses(D(2026, 8, 15), 0, 31) == D(2026, 8, 31)
    assert F.sumar_meses(D(2026, 8, 15), 12, 5) == D(2027, 8, 5)


def test_nombres_de_mes():
    assert [F.mes_corto(m) for m in (1, 9, 12)] == ["ene.", "sept.", "dic."]
    assert [F.nombre_mes(m) for m in (1, 9, 12)] == ["Enero", "Septiembre", "Diciembre"]


def test_texto_dias():
    assert [F.texto_dias(d) for d in (0, 1, 2, -1, -5)] == ["hoy", "mañana", "en 2d", "vencido 1d", "vencido 5d"]
    assert [F.texto_dias_corto(d) for d in (0, 1, 7)] == ["hoy", "en 1d", "en 7d"]


@pytest.mark.parametrize("valor", ["2026-08-03T24:00", "2026-08-03T25:10", "2026-08-03T23:60"])
def test_es_fecha_iso_rechaza_horas_fuera_de_rango_sin_depender_de_la_stdlib(valor):
    assert F.es_fecha_iso(valor) is False
    assert F.parse_fecha_hora(valor) is None


def test_es_fecha_iso_rechaza_hora_de_un_digito():
    assert F.es_fecha_iso("2026-08-03T9:5") is False


def test_es_fecha_iso_acepta_los_bordes_de_la_hora():
    assert F.es_fecha_iso("2026-08-03T00:00") and F.es_fecha_iso("2026-08-03T23:59")


def test_sumar_un_mes_recorta_fin_de_mes():
    assert F.sumar_un_mes("2025-01-31") == "2025-02-28"
    assert F.sumar_un_mes("2024-01-31") == "2024-02-29"
    assert F.sumar_un_mes("2025-12-15") == "2026-01-15"
    assert F.sumar_un_mes("2025-03-10T08:30") == "2025-04-10"
    assert F.sumar_un_mes("2025-02-28", 31) == "2025-03-31"


@pytest.mark.parametrize("mala", ["", "nope", "2026-13-45"])
def test_sumar_un_mes_con_fecha_invalida_es_error_de_dominio(mala):
    with pytest.raises(ErrorDeDominio) as e:
        F.sumar_un_mes(mala)
    assert str(e.value) == f"Fecha inválida: {mala}" and e.value.status == 400


def test_parse_fecha_hora_con_hora_imposible_es_none():
    assert F.parse_fecha_hora("2026-07-01T25:99") is None


def test_fecha_dma_formatea_y_tolera_basura_legacy():
    assert F.fecha_dma("2026-07-01") == "01/07/2026"
    assert F.fecha_dma("2026-07-01T14:30") == "01/07/2026"
    assert F.fecha_dma("basura") == "basura"
    assert F.fecha_dma("") == ""
    assert F.fecha_dma(None) == ""
