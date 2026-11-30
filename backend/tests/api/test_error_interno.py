from fastapi.testclient import TestClient

from backend.api import bootstrap
from backend.main import app


def test_un_error_inesperado_responde_500_con_detail(client, monkeypatch):
    def fallar():
        raise RuntimeError("boom")

    monkeypatch.setattr(bootstrap, "hoy_bogota", fallar)
    suelto = TestClient(app, raise_server_exceptions=False, cookies=client.cookies)
    r = suelto.get("/api/bootstrap")
    assert (r.status_code, r.json()) == (500, {"detail": "Error interno del servidor"})
