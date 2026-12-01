import pytest
from fastapi import HTTPException

from backend.seguridad import limite


def test_la_ventana_incluye_su_borde_exacto(monkeypatch):
    reloj = [100.0]
    monkeypatch.setattr(limite.time, "monotonic", lambda: reloj[0])
    lock, registro = limite.nuevo_registro()

    def intentar():
        limite.limitar(lock, registro, "ip", 1, 60, "Demasiados intentos")

    intentar()
    reloj[0] = 160.0
    with pytest.raises(HTTPException) as e:
        intentar()
    assert (e.value.status_code, e.value.detail, e.value.headers) == (429, "Demasiados intentos", {"Retry-After": "60"})
    reloj[0] = 160.001
    intentar()
    assert list(registro["ip"]) == [160.001]
