import re
from pathlib import Path

import pytest

from backend.core.afectadas import HEADER_AFECTADAS
from .helpers_api import HOY_ISO, sembrar, tx

INVALIDACION = Path(__file__).resolve().parents[3] / "web" / "src" / "shell" / "invalidacion.ts"

# vista del front -> lectura que la alimenta
LECTURAS = {
    "resumenDashboard": "/api/dashboard/resumen",
    "evolucion": "/api/dashboard/evolucion",
    "esteMes": "/api/dashboard/este-mes",
    "gastos": "/api/dashboard/gastos",
    "movimientos": "/api/dashboard/movimientos",
    "proximasOperaciones": "/api/proximas-operaciones",
    "opsOcultas": "/api/ops-ocultas",
    "listadoTransacciones": "/api/tx",
    "opcionesTransaccion": "/api/tx/opciones",
    "resumenPasivos": "/api/pasivos/resumen",
    "resumenInversiones": "/api/inv/resumen",
    "resumenActivos": "/api/activos/resumen",
    "resumenPorCobrar": "/api/por-cobrar/resumen",
    "resumenMisActivos": "/api/mis-activos/resumen",
    "cartera": "/api/cartera",
    "intro": "/api/intro",
    "resumenRecurrentes": "/api/rec/resumen",
}


def _dependencias() -> dict[str, set[str]]:
    bloque = INVALIDACION.read_text().split("export const DEPENDENCIAS_DE_VISTA = {")[1].split("} satisfies")[0]
    return {m[0]: set(re.findall(r"'(\w+)'", m[1])) for m in re.findall(r"(\w+): \[([^\]]*)\]", bloque)}


DEPENDENCIAS = _dependencias()


def _lecturas(client) -> dict:
    return {vista: client.get(ruta).json() for vista, ruta in LECTURAS.items()}


def _mutaciones(client):
    s = sembrar(client)
    tarjeta = client.post("/api/pasivo", json={"nombre": "Visa", "clase_pasivo": "tarjeta", "cupo": 1_000_000}).json()
    gasto = tx(client, monto=2_000, tarjeta_id=tarjeta["id"])
    pago = {"modo": "abono", "nuevo_saldo": 400_000, "total_pagado": 150_000, "fecha": HOY_ISO}
    return {
        "crear_tx": lambda: client.post("/api/tx", json={"fecha": HOY_ISO, "tipo": "gasto", "categoria": "Mercado", "monto": 5}),
        "borrar_tx": lambda: client.delete(f"/api/tx/{gasto['id']}"),
        "borrar_pasivo": lambda: client.delete(f"/api/pasivo/{s['pasivo']['id']}"),
        "borrar_tarjeta_con_tx": lambda: client.delete(f"/api/pasivo/{tarjeta['id']}"),
        "pago": lambda: client.post(f"/api/pasivo/{s['pasivo']['id']}/pago", json=pago),
        "pago_sin_tx": lambda: client.post(f"/api/pasivo/{s['pasivo']['id']}/pago", json={**pago, "registrar_tx": False}),
        "rendimiento": lambda: client.post(f"/api/inv/{s['inv']['id']}/rendimiento", json={"monto": 10, "fecha": HOY_ISO}),
        "valor_inv": lambda: client.post(f"/api/inv/{s['inv']['id']}/valor", json={"nuevo_valor": 2_000_000}),
        "valor_activo": lambda: client.post(f"/api/activo/{s['activo']['id']}/valor", json={"nuevo_valor": 1}),
        "pausar_rec": lambda: client.post(f"/api/rec/{s['rec']['id']}/pausar", json={"activo": False}),
        "categoria": lambda: client.post("/api/categorias", json={"tipo": "gasto", "nombre": "Viajes"}),
        "cartera": lambda: client.put("/api/cartera", json={"saldo": 123}),
        "cobrar": lambda: client.post("/api/cobrar", json={"nombre": "Ana", "monto_prestado": 1000}),
    }


NOMBRES = [
    "crear_tx", "borrar_tx", "borrar_pasivo", "borrar_tarjeta_con_tx", "pago", "pago_sin_tx", "rendimiento",
    "valor_inv", "valor_activo", "pausar_rec", "categoria", "cartera", "cobrar",
]


def test_las_dependencias_del_front_se_parsean():
    assert set(DEPENDENCIAS) == set(LECTURAS)


@pytest.mark.parametrize("nombre", NOMBRES)
def test_toda_vista_que_cambia_depende_de_lo_que_la_mutacion_declara(client, nombre):
    mutar = _mutaciones(client)[nombre]
    antes = _lecturas(client)
    r = mutar()
    assert r.status_code < 400, r.text
    declaradas = set(r.headers[HEADER_AFECTADAS].split(","))
    despues = _lecturas(client)
    for vista, valor in despues.items():
        if valor != antes[vista]:
            assert DEPENDENCIAS[vista] & declaradas, f"{nombre} cambia {vista} pero declara {sorted(declaradas)}"


def test_borrar_un_pasivo_no_cambia_las_vistas_que_solo_dependen_de_transacciones(client):
    mutar = _mutaciones(client)["borrar_tarjeta_con_tx"]
    antes = _lecturas(client)
    mutar()
    despues = _lecturas(client)
    solo_transacciones = [v for v, deps in DEPENDENCIAS.items() if deps <= {"transacciones", "cartera"}]
    assert solo_transacciones
    assert [v for v in solo_transacciones if despues[v] != antes[v]] == []


def test_las_categorias_no_cambian_el_listado_de_transacciones(client):
    mutar = _mutaciones(client)["categoria"]
    antes = client.get("/api/tx").json()
    mutar()
    assert client.get("/api/tx").json() == antes
    assert "categorias" not in DEPENDENCIAS["listadoTransacciones"]
