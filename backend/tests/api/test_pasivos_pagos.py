from functools import partial

import pytest

from backend.core import db
from .helpers_api import dominio_422, fila_guardada, pagar, txs_guardadas


_pago = partial(pagar, fecha="2026-08-01")


def _vence(pasivo_id, fecha):
    with db.conexion() as conn:
        conn.execute("UPDATE pasivos SET proxima_cuota = ?, dia_cuota = ? WHERE id = ?", (fecha, int(fecha[8:10]), pasivo_id))
        conn.commit()


def _pasivo(id_):
    return fila_guardada("pasivos", id_)


def test_pago_baja_saldo_acumula_intereses_y_deja_rastro(client, prestamo):
    client.post(
        f"/api/pasivo/{prestamo['id']}/pago",
        json={"modo": "abono", "nuevo_saldo": 920_000, "total_pagado": 100_000,
              "fecha": "2026-07-01"},
    )
    d = fila_guardada("pasivos", prestamo["id"])
    assert d["saldo_actual"] == 920_000
    assert d["total_intereses"] == 20_000

    tx = txs_guardadas()
    assert len(tx) == 1
    assert tx[0]["tipo"] == "transfer" and tx[0]["monto"] == 100_000


def test_intereses_se_acumulan_entre_pagos(client, prestamo):
    for saldo in (920_000, 850_000):
        client.post(
            f"/api/pasivo/{prestamo['id']}/pago",
            json={"modo": "abono", "nuevo_saldo": saldo, "total_pagado": 100_000, "fecha": "2026-07-01"},
        )
    assert fila_guardada("pasivos", prestamo["id"])["total_intereses"] == 50_000


def test_registrar_tx_false_no_ensucia_el_ledger(client, prestamo):
    client.post(
        f"/api/pasivo/{prestamo['id']}/pago",
        json={"modo": "abono", "nuevo_saldo": 900_000, "total_pagado": 100_000, "fecha": "2026-07-01", "registrar_tx": False},
    )
    assert txs_guardadas() == []
    assert fila_guardada("pasivos", prestamo["id"])["saldo_actual"] == 900_000


def test_adelanto_sube_el_pasivo_y_registra_ingreso(client, tarjeta):
    client.post(
        f"/api/pasivo/{tarjeta['id']}/adelanto",
        json={"monto": 200_000, "nuevo_saldo": 210_000, "fecha": "2026-07-01"},
    )
    assert fila_guardada("pasivos", tarjeta["id"])["saldo_actual"] == 210_000
    assert txs_guardadas()[0]["tipo"] == "ingreso"


def test_pagar_la_cuota_corre_el_vencimiento_un_mes(client, prestamo):
    _vence(prestamo["id"], "2026-08-05")
    r = _pago(client, prestamo["id"], modo="cuota")
    assert r.json()["proxima_cuota"] == "2026-09-05"


def test_el_abono_extraordinario_no_corre_el_vencimiento(client, prestamo):
    _vence(prestamo["id"], "2026-08-05")
    r = _pago(client, prestamo["id"])
    assert r.json()["proxima_cuota"] == "2026-08-05"


def test_el_vencimiento_ancla_el_dia_en_meses_cortos(client, prestamo):
    _vence(prestamo["id"], "2026-01-31")
    r = _pago(client, prestamo["id"], modo="cuota")
    assert r.json()["proxima_cuota"] == "2026-02-28"


def test_saldar_el_pasivo_limpia_el_vencimiento(client, prestamo):
    _vence(prestamo["id"], "2026-08-05")
    r = _pago(client, prestamo["id"], nuevo_saldo=0, total_pagado=1_000_000, modo="liquidar")
    assert r.json()["proxima_cuota"] == ""


def test_la_tarjeta_no_admite_pago_de_cuota(client, tarjeta):
    r = _pago(client, tarjeta["id"], nuevo_saldo=0, total_pagado=50_000, modo="cuota")
    assert (r.status_code, r.json()) == (422, dominio_422("Las tarjetas no tienen cuota: usa Abonar o Liquidar"))
    assert txs_guardadas() == []
    r = _pago(client, tarjeta["id"], nuevo_saldo=0, total_pagado=50_000, modo="liquidar")
    assert (r.status_code, r.json()["proxima_cuota"], r.json()["saldo_actual"]) == (200, "", 0)


def test_saldar_el_pasivo_deja_el_saldo_exacto_en_cero(client, prestamo):
    client.post(
        f"/api/pasivo/{prestamo['id']}/pago",
        json={
            "modo": "liquidar", "nuevo_saldo": 0.0000000001, "total_pagado": 1_000_000,
            "fecha": "2026-08-01", "registrar_tx": False,
        },
    )
    d = fila_guardada("pasivos", prestamo["id"])
    assert d["saldo_actual"] == 0


def test_el_modo_liquidar_exige_saldo_cero(client, prestamo):
    _vence(prestamo["id"], "2026-08-05")
    r = _pago(client, prestamo["id"], modo="liquidar")
    assert r.status_code == 400 and "liquidar" in r.json()["detail"]
    assert client.get(f"/api/pasivo/{prestamo['id']}").json()["saldo_actual"] == prestamo["saldo_actual"]
    assert _pago(client, prestamo["id"], modo="liquidar", nuevo_saldo=0).json()["saldo_actual"] == 0


def test_el_pago_exige_modo(client, prestamo):
    body = {"nuevo_saldo": 900_000, "total_pagado": 100_000, "avanzar_cuota": True}
    r = client.post(f"/api/pasivo/{prestamo['id']}/pago", json=body)
    assert r.status_code == 422
    assert r.json()["detail"][0]["loc"][-1] == "modo"
    assert r.json()["detail"][0]["msg"] == "Modo de pago: Este valor es requerido"


def test_el_preview_no_usa_modo(client, prestamo):
    url = f"/api/pasivo/{prestamo['id']}/pago/preview"
    esperado = {"capital": 1_000_000, "intereses": 0}
    assert client.post(url, json={"total_pagado": 1_000_000, "nuevo_saldo": 0}).json() == esperado
    assert client.post(url, json={"modo": "x", "total_pagado": 1_000_000, "nuevo_saldo": 0}).status_code == 422


def test_pago_deriva_intereses_y_arma_la_descripcion(client, prestamo):
    r = client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": "abono", "nuevo_saldo": 920_000, "total_pagado": 100_000})
    assert r.status_code == 200
    assert r.json()["saldo_actual"] == 920_000
    assert _pasivo(prestamo["id"])["total_intereses"] == 20_000
    tx = txs_guardadas()[0]
    assert tx["descripcion"] == "Abono · Credito (capital $80.000, intereses $20.000)"
    assert len(tx["fecha"]) == 10


@pytest.mark.parametrize("modo,saldo,total,prefijo", [
    ("cuota", 920_000, 100_000, "Cuota"), ("abono", 900_000, 100_000, "Abono"), ("liquidar", 0, 1_000_000, "Liquidación"),
])
def test_la_descripcion_del_pago_sigue_el_modo(client, prestamo, modo, saldo, total, prefijo):
    r = client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": modo, "nuevo_saldo": saldo, "total_pagado": total})
    assert r.status_code == 200
    assert txs_guardadas()[0]["descripcion"].startswith(f"{prefijo} · Credito (")


def test_pago_respeta_la_fecha_enviada(client, prestamo):
    client.post(
        f"/api/pasivo/{prestamo['id']}/pago",
        json={"modo": "abono", "nuevo_saldo": 900_000, "total_pagado": 100_000, "fecha": "2026-07-01"},
    )
    assert txs_guardadas()[0]["fecha"] == "2026-07-01"


def test_pago_que_sube_el_saldo_se_rechaza(client, prestamo):
    r = client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": "abono", "nuevo_saldo": 1_100_000, "total_pagado": 100})
    assert r.status_code == 400 and "no puede superar" in r.json()["detail"]


def test_pago_menor_al_capital_amortizado_se_permite_como_condonacion(client, prestamo):
    r = client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": "abono", "nuevo_saldo": 800_000, "total_pagado": 100_000})
    assert r.status_code == 200 and r.json()["saldo_actual"] == 800_000
    assert _pasivo(prestamo["id"])["total_intereses"] == 0
    assert txs_guardadas()[0]["monto"] == 100_000


def test_pago_avanza_la_cuota_en_un_solo_update(client, prestamo):
    _vence(prestamo["id"], "2026-01-31")
    client.post(
        f"/api/pasivo/{prestamo['id']}/pago",
        json={"modo": "cuota", "nuevo_saldo": 900_000, "total_pagado": 100_000},
    )
    assert _pasivo(prestamo["id"])["proxima_cuota"] == "2026-02-28"
    client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": "abono", "nuevo_saldo": 800_000, "total_pagado": 100_000})
    assert _pasivo(prestamo["id"])["proxima_cuota"] == "2026-02-28"


def test_adelanto_deriva_saldo_desde_el_disponible(client, tarjeta):
    r = client.post(
        f"/api/pasivo/{tarjeta['id']}/adelanto/preview", json={"monto": 100_000, "disponible_nuevo": 890_000}
    )
    assert r.json() == {"nuevo_saldo": 110_000, "comision": 10_000, "hay_comision": True}
    r = client.post(f"/api/pasivo/{tarjeta['id']}/adelanto", json={"monto": 100_000, "disponible_nuevo": 890_000})
    assert r.status_code == 200 and r.json()["saldo_actual"] == 110_000
    assert _pasivo(tarjeta["id"])["saldo_actual"] == 110_000
    tx = txs_guardadas()[0]
    assert tx["descripcion"] == "Adelanto · Visa" and tx["tipo"] == "ingreso"


def test_adelanto_sin_saldo_ni_disponible_es_422(client, tarjeta):
    r = client.post(f"/api/pasivo/{tarjeta['id']}/adelanto", json={"monto": 100})
    assert r.status_code == 422


def test_adelanto_por_disponible_exige_cupo(client):
    t = client.post("/api/pasivo", json={"nombre": "Sin cupo", "clase_pasivo": "tarjeta"}).json()
    r = client.post(f"/api/pasivo/{t['id']}/adelanto", json={"monto": 100, "disponible_nuevo": 50})
    assert r.status_code == 409


def test_adelanto_a_un_prestamo_se_rechaza(client, prestamo):
    r = client.post(f"/api/pasivo/{prestamo['id']}/adelanto", json={"monto": 100, "nuevo_saldo": 2_000_000})
    assert r.status_code == 409 and "tarjetas" in r.json()["detail"]


@pytest.mark.parametrize("extra", [{}, {"nuevo_saldo": None}])
def test_pago_sin_saldo_nuevo_responde_un_mensaje_claro_y_no_mueve_nada(client, prestamo, extra):
    body = {"modo": "abono", "total_pagado": 100_000, **extra}
    r = client.post(f"/api/pasivo/{prestamo['id']}/pago", json=body)
    assert r.status_code == 422
    assert r.json()["detail"][0]["msg"] == "Ingresa el saldo capital que queda después del pago"
    assert client.get(f"/api/pasivo/{prestamo['id']}").json()["saldo_actual"] == prestamo["saldo_actual"]
    assert txs_guardadas() == []


def test_dejar_el_saldo_en_cero_pagando_menos_sin_liquidar_lo_explica(client, prestamo):
    r = client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": "abono", "nuevo_saldo": 0, "total_pagado": 1})
    assert (r.status_code, r.json()) == (422, dominio_422("Pagar menos que el saldo y dejarlo en 0 solo se admite al liquidar"))


def test_pagar_la_cuota_vuelve_al_dia_de_pago_despues_de_un_mes_corto(client, prestamo):
    with db.conexion() as conn:
        conn.execute("UPDATE pasivos SET proxima_cuota = '2026-02-28', dia_cuota = 31 WHERE id = ?", (prestamo["id"],))
        conn.commit()
    assert _pago(client, prestamo["id"], modo="cuota").status_code == 200
    assert _pasivo(prestamo["id"])["proxima_cuota"] == "2026-03-31"
