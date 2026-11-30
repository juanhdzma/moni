from fastapi.testclient import TestClient

from backend.api import bootstrap
from backend.main import app
from backend.seguridad.middleware import CSP


def test_un_error_inesperado_responde_500_con_detail(client, monkeypatch, caplog):
    def fallar():
        raise RuntimeError("boom")

    monkeypatch.setattr(bootstrap, "hoy_bogota", fallar)
    suelto = TestClient(app, raise_server_exceptions=False, cookies=client.cookies)
    r = suelto.get("/api/bootstrap")
    assert (r.status_code, r.json()) == (500, {"detail": "Error interno del servidor"})
    assert r.headers["content-security-policy"] == CSP
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert r.headers["cache-control"] == "no-store"
    (registro,) = [x for x in caplog.records if x.name == "moni" and x.levelname == "ERROR"]
    assert registro.getMessage() == "error no manejado method=GET path='/api/bootstrap'"
    assert registro.exc_info[0] is RuntimeError
