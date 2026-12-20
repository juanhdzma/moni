import datetime
import time
from types import SimpleNamespace

import pytest

from backend.core import reloj

AHORA_REAL = reloj.ahora_bogota


@pytest.fixture
def reloj_real(monkeypatch):
    monkeypatch.setattr(reloj, "ahora_bogota", AHORA_REAL)


def test_ahora_bogota_es_gmt_menos_5_aunque_el_proceso_este_en_utc(monkeypatch, reloj_real):
    monkeypatch.setenv("TZ", "UTC")
    time.tzset()
    try:
        ahora = reloj.ahora_bogota()
        assert ahora.utcoffset() == datetime.timedelta(hours=-5)
        assert reloj.hoy_bogota() == ahora.date()
    finally:
        monkeypatch.undo()
        time.tzset()


def test_hoy_y_ahora_siguen_a_bogota_cruzando_medianoche_utc(monkeypatch, reloj_real):
    class Falso(datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.datetime(2026, 1, 1, 3, 5, tzinfo=datetime.timezone.utc).astimezone(tz)

    monkeypatch.setattr(reloj, "datetime", SimpleNamespace(**{**vars(datetime), "datetime": Falso}))
    assert reloj.ahora_bogota().isoformat() == "2025-12-31T22:05:00-05:00"
    assert reloj.hoy_bogota() == datetime.date(2025, 12, 31)


def test_fecha_o_hoy_usa_la_fecha_dada_o_el_hoy_recibido():
    hoy = datetime.date(2025, 12, 31)
    assert reloj.fecha_o_hoy("2026-02-02", hoy) == "2026-02-02"
    assert reloj.fecha_o_hoy(None, hoy) == "2025-12-31"
    assert reloj.fecha_o_hoy("", hoy) == "2025-12-31"


def test_el_reloj_fijo_de_los_tests_es_el_15_de_julio_de_2026():
    assert reloj.hoy_bogota() == datetime.date(2026, 7, 15)


def test_texto_bogota_convierte_utc():
    assert reloj.texto_bogota("2026-03-10T15:30:45") == "2026-03-10 10:30"


def test_texto_bogota_cruza_dia():
    assert reloj.texto_bogota("2026-03-10T03:00:00") == "2026-03-09 22:00"


def test_texto_bogota_nunca():
    assert reloj.texto_bogota(None) == "nunca"


def test_texto_bogota_no_depende_de_la_zona_del_proceso(monkeypatch):
    import time

    monkeypatch.setenv("TZ", "Asia/Tokyo")
    time.tzset()
    try:
        assert reloj.texto_bogota("2026-03-10T15:30:45") == "2026-03-10 10:30"
    finally:
        monkeypatch.undo()
        time.tzset()
