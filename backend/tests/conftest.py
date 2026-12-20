import datetime

import pytest
from fastapi.testclient import TestClient


AHORA_FIJA = datetime.datetime(2026, 7, 15, 10, 30, tzinfo=datetime.timezone(datetime.timedelta(hours=-5)))
CLAVE_TEST = "clave-de-prueba-123"
IP_TEST = ("198.51.100.7", 50000)
_HASH_TEST = []


def hash_test():
    if not _HASH_TEST:
        from backend.seguridad import password

        _HASH_TEST.append(password.hash_clave(CLAVE_TEST))
    return _HASH_TEST[0]


class Reloj:
    def __init__(self):
        self.t = datetime.datetime(2026, 1, 1, 12, 0, 0, tzinfo=datetime.timezone.utc)

    def __call__(self):
        return self.t

    def avanzar(self, **kw):
        self.t += datetime.timedelta(**kw)


@pytest.fixture(autouse=True)
def reloj_fijo(monkeypatch):
    from backend.core import reloj as reloj_bogota

    monkeypatch.setattr(reloj_bogota, "ahora_bogota", lambda: AHORA_FIJA)


@pytest.fixture
def reloj(monkeypatch):
    from backend.core import reloj as reloj_mod

    r = Reloj()
    monkeypatch.setattr(reloj_mod, "ahora", r)
    return r


@pytest.fixture
def entorno(monkeypatch, tmp_path):
    from backend.core import db
    from backend.seguridad import bloqueo
    from backend.seguridad.passkeys import rutas as rutas_passkeys

    rutas_passkeys._opciones.clear()
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setenv("MONI_PASSWORD_HASH", hash_test())
    for nombre in ("MONI_TRUSTED_PROXIES", "MONI_BLOCK_HOURS", "MONI_PUSH_TOKEN"):
        monkeypatch.delenv(nombre, raising=False)
    monkeypatch.setattr(bloqueo, "RETRASO_FALLO", 0)
    db.init_db()


@pytest.fixture
def anon_client(entorno):
    from backend import main
    from backend.core.csrf import CSRF_HEADER

    with TestClient(main.app, client=IP_TEST) as c:
        c.headers.update({CSRF_HEADER: "1"})
        yield c


@pytest.fixture
def client(anon_client):
    from backend.core import db
    from backend.core import reloj as reloj_mod
    from backend.seguridad import sesiones

    token = "token-de-prueba-" + "x" * 32
    t = reloj_mod.ahora()
    conn = db.get_conn()
    try:
        conn.execute(
            "INSERT INTO sesiones (token_hash, creada, expira, ultimo_uso, ip, user_agent, metodo) VALUES (?, ?, ?, ?, '', '', 'clave')",
            (sesiones.hash_token(token), reloj_mod.iso(t), reloj_mod.iso(t + datetime.timedelta(days=365)), reloj_mod.iso(t)),
        )
        conn.commit()
    finally:
        conn.close()
    anon_client.cookies.set(sesiones.COOKIE, token)
    return anon_client


@pytest.fixture
def tarjeta(client):
    return client.post(
        "/api/pasivo",
        json={"nombre": "Visa", "monto_inicial": 0, "saldo_actual": 0, "clase_pasivo": "tarjeta", "cupo": 1_000_000},
    ).json()


@pytest.fixture
def prestamo(client):
    return client.post(
        "/api/pasivo",
        json={
            "nombre": "Credito",
            "monto_inicial": 1_000_000,
            "saldo_actual": 1_000_000,
            "tasa_ea": 24,
            "cuota_mensual": 100_000,
        },
    ).json()
