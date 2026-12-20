import contextlib
import datetime
import sqlite3
from types import SimpleNamespace

import pytest

from backend.core import db
from backend.core import reloj as reloj_mod
from backend.seguridad import sesiones
from backend.tests.seguridad.helpers_seguridad import login, sql


class ConexionOcupada:
    """Falla como una base bloqueada solo en las escrituras que empiezan con `prefijo`."""

    def __init__(self, real, prefijo):
        self.real = real
        self.prefijo = prefijo

    def execute(self, consulta, params=()):
        if consulta.lstrip().startswith(self.prefijo):
            raise sqlite3.OperationalError("database is locked")
        return self.real.execute(consulta, params)

    def __getattr__(self, nombre):
        return getattr(self.real, nombre)


@pytest.fixture
def base_ocupada(monkeypatch):
    def activar(prefijo):
        original = db.conexion

        @contextlib.contextmanager
        def conexion():
            with original() as conn:
                yield ConexionOcupada(conn, prefijo)

        monkeypatch.setattr(sesiones, "conexion", conexion)

    return activar


def _cookie_request(client):
    return SimpleNamespace(state=SimpleNamespace(), cookies={sesiones.COOKIE: client.cookies.get(sesiones.COOKIE)})


def test_si_no_se_puede_refrescar_ultimo_uso_la_sesion_sigue_valida_con_el_valor_anterior(anon_client, reloj, base_ocupada, caplog):
    login(anon_client)
    antes = reloj_mod.iso(reloj() - datetime.timedelta(minutes=5))
    sql("UPDATE sesiones SET ultimo_uso = ?", antes)
    base_ocupada("UPDATE")
    request = _cookie_request(anon_client)
    with caplog.at_level("WARNING", logger="moni.auth"):
        sesion = sesiones.requiere_sesion(request)
    assert sesion["ultimo_uso"] == antes
    assert sql("SELECT ultimo_uso FROM sesiones")[0]["ultimo_uso"] == antes
    assert "mantenimiento de sesion aplazado" in caplog.text


def test_la_peticion_responde_200_aunque_el_refresco_se_aplace(anon_client, reloj, base_ocupada):
    login(anon_client)
    sql("UPDATE sesiones SET ultimo_uso = ?", reloj_mod.iso(reloj() - datetime.timedelta(minutes=5)))
    base_ocupada("UPDATE")
    assert anon_client.get("/api/bootstrap").status_code == 200


def test_si_no_se_puede_borrar_la_sesion_vencida_sigue_dando_401_y_se_conserva_la_fila(anon_client, reloj, base_ocupada, caplog):
    login(anon_client)
    sql("UPDATE sesiones SET expira = ?", reloj_mod.iso(reloj()))
    base_ocupada("DELETE")
    with caplog.at_level("WARNING", logger="moni.auth"):
        assert anon_client.get("/api/bootstrap").status_code == 401
    assert len(sql("SELECT id FROM sesiones")) == 1
    assert "mantenimiento de sesion aplazado" in caplog.text
