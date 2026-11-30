import logging

from .helpers_api import sembrar
from backend.tests.conftest import CLAVE_TEST


def _mensajes(caplog):
    return [r.getMessage() for r in caplog.records if r.name == "moni"]


def test_las_operaciones_de_dinero_y_destructivas_dejan_log_sin_montos(client, caplog):
    s = sembrar(client)
    caplog.set_level(logging.INFO, logger="moni")
    caplog.clear()
    pasivo, inv, var, activo = s["pasivo"]["id"], s["inv"]["id"], s["var"]["id"], s["activo"]["id"]
    peticiones = [
        (f"/api/pasivo/{pasivo}/pago", {"modo": "abono", "nuevo_saldo": 400_000, "total_pagado": 123_457}),
        (f"/api/inv/{inv}/aporte", {"monto": 123_457}),
        (f"/api/inv/{inv}/rendimiento", {"monto": 123_457}),
        (f"/api/inv/{var}/valor", {"nuevo_valor": 123_457}),
        (f"/api/inv/{inv}/retiro", {"tipo": "total", "monto": 123_457}),
        (f"/api/activo/{activo}/valor", {"nuevo_valor": 123_457}),
        (f"/api/activo/{activo}/venta", {"precio": 123_457}),
        ("/api/truncate", {"clave": CLAVE_TEST}),
    ]
    for ruta, cuerpo in peticiones:
        assert client.post(ruta, json=cuerpo).status_code == 200, ruta
    assert _mensajes(caplog) == [
        f"pago registrado pasivo={pasivo} modo=abono con_tx=True",
        f"aporte registrado inversion={inv} con_tx=True",
        f"rendimiento registrado inversion={inv} capitaliza=False con_tx=True",
        f"valor actualizado inversion={var}",
        f"retiro registrado inversion={inv} tipo=total con_tx=True",
        f"valor actualizado bien={activo}",
        f"venta registrada bien={activo} con_tx=True",
        "datos borrados por completo",
    ]
