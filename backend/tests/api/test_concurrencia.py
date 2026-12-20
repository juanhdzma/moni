from concurrent.futures import ThreadPoolExecutor

import pytest

from backend.api import activos, categorias, cobrar, pasivos, inversiones, recurrentes
from backend.core import tarjetas
from .helpers_api import guardadas, saldo_pasivo

HILOS = 4
PETICIONES = 24


def _en_paralelo(accion):
    with ThreadPoolExecutor(max_workers=HILOS) as pool:
        return list(pool.map(accion, range(PETICIONES)))


def test_gastos_simultaneos_sobre_la_misma_tarjeta_no_pierden_saldo(client, tarjeta):
    cuerpo = {"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 1000, "tarjeta_id": tarjeta["id"]}
    respuestas = _en_paralelo(lambda _: client.post("/api/tx", json=cuerpo))
    assert [r.status_code for r in respuestas] == [200] * PETICIONES
    assert saldo_pasivo(tarjeta["id"]) == PETICIONES * 1000
    assert len({r.json()["id"] for r in respuestas}) == PETICIONES


def test_borrados_simultaneos_devuelven_cada_saldo_una_sola_vez(client, tarjeta):
    cuerpo = {"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 1000, "tarjeta_id": tarjeta["id"]}
    ids = [client.post("/api/tx", json=cuerpo).json()["id"] for _ in range(PETICIONES)]
    codigos = _en_paralelo(lambda n: client.delete(f"/api/tx/{ids[n]}").status_code)
    assert codigos == [204] * PETICIONES
    assert saldo_pasivo(tarjeta["id"]) == 0


def test_pagos_simultaneos_acumulan_intereses_sin_perder_ninguno(client, prestamo):
    def pagar(_):
        return client.post(
            f"/api/pasivo/{prestamo['id']}/pago",
            json={"modo": "abono", "nuevo_saldo": 1_000_000, "total_pagado": 1_000,
                  "fecha": "2026-07-01", "registrar_tx": False},
        ).status_code

    assert _en_paralelo(pagar) == [200] * PETICIONES
    pasivo = next(d for d in guardadas("pasivos") if d["id"] == prestamo["id"])
    assert pasivo["total_intereses"] == PETICIONES * 1_000


def test_aportes_simultaneos_suman_todos(client):
    inicial = 1000
    inv = client.post("/api/inv", json={"nombre": "Fondo", "tipo": "variable", "monto_invertido": inicial, "valor_actual": inicial}).json()
    codigos = _en_paralelo(
        lambda _: client.post(f"/api/inv/{inv['id']}/aporte", json={"monto": 100, "fecha": "2026-07-01", "registrar_tx": False}).status_code
    )
    assert codigos == [200] * PETICIONES
    fila = next(i for i in guardadas("inversiones") if i["id"] == inv["id"])
    assert fila["monto_invertido"] == fila["valor_actual"] == inicial + PETICIONES * 100


def test_put_simultaneos_sobre_la_misma_tx_con_tarjeta_deshacen_el_efecto_una_sola_vez(client, tarjeta):
    cuerpo = {"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 1000, "tarjeta_id": tarjeta["id"]}
    tx_id = client.post("/api/tx", json=cuerpo).json()["id"]
    codigos = _en_paralelo(lambda _: client.put(f"/api/tx/{tx_id}", json={**cuerpo, "monto": 2000}).status_code)
    assert codigos == [200] * PETICIONES
    assert saldo_pasivo(tarjeta["id"]) == 2000


def test_delete_simultaneo_de_la_misma_tx_devuelve_el_saldo_una_sola_vez(client, tarjeta):
    cuerpo = {"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 1000, "tarjeta_id": tarjeta["id"]}
    client.post("/api/tx", json={**cuerpo, "monto": 500})
    tx_id = client.post("/api/tx", json=cuerpo).json()["id"]
    codigos = _en_paralelo(lambda _: client.delete(f"/api/tx/{tx_id}").status_code)
    assert sorted(codigos) == [204] + [404] * (PETICIONES - 1)
    assert saldo_pasivo(tarjeta["id"]) == 500


def test_crear_la_misma_categoria_a_la_vez_da_un_201_y_el_resto_409(client):
    codigos = _en_paralelo(lambda _: client.post("/api/categorias", json={"tipo": "gasto", "nombre": "Viajes"}).status_code)
    assert sorted(codigos) == [201] + [409] * (PETICIONES - 1)


def test_alternar_un_recurrente_a_la_vez_no_pierde_ningun_cambio(client):
    rec = client.post("/api/rec", json={"nombre": "R", "tipo": "gasto", "monto": 1, "frecuencia": "mensual"}).json()
    respuestas = _en_paralelo(lambda i: client.post(f"/api/rec/{rec['id']}/pausar", json={"activo": i % 2 == 0}).json()["activo"])
    assert sorted(respuestas) == sorted(i % 2 == 0 for i in range(PETICIONES))


@pytest.mark.parametrize(
    "modulo, lectura, metodo, ruta, cuerpo",
    [
        (tarjetas, "buscar_row", "post", "/api/tx", {"tipo": "gasto", "categoria": "Otros", "monto": 1, "tarjeta_id": "TARJETA"}),
        (pasivos, "get_row", "put", "/api/pasivo/PRESTAMO", {"nombre": "X", "saldo_actual": 1}),
        (inversiones, "get_row", "put", "/api/inv/1", {"nombre": "X", "tipo": "fija", "monto_invertido": 1, "tasa_ea": 10}),
        (activos, "get_row", "put", "/api/activo/1", {"nombre": "X", "valor_inicial": 1}),
        (categorias, "nombres_categorias", "post", "/api/categorias", {"tipo": "gasto", "nombre": "Viajes"}),
        (recurrentes, "get_row", "put", "/api/rec/1", {"nombre": "X", "tipo": "gasto", "monto": 1, "frecuencia": "mensual"}),
        (recurrentes, "get_row", "post", "/api/rec/1/pausar", {"activo": False}),
        (pasivos, "get_row", "post", "/api/pasivo/PRESTAMO/pago", {"modo": "abono", "nuevo_saldo": 999_000, "total_pagado": 1000, "registrar_tx": False}),
        (pasivos, "get_row", "post", "/api/pasivo/TARJETA/adelanto", {"monto": 1000, "nuevo_saldo": 1000, "registrar_tx": False}),
        (cobrar, "get_row", "post", "/api/cobrar/1/cobro", {"monto": 100, "registrar_tx": False}),
        (cobrar, "get_row", "post", "/api/cobrar/1/prestar", {"monto": 100, "registrar_tx": False}),
        (inversiones, "get_row", "post", "/api/inv/1/retiro", {"tipo": "parcial", "monto": 1, "saldo_queda": 1, "registrar_tx": False}),
        (inversiones, "get_row", "post", "/api/inv/1/rendimiento", {"monto": 1, "registrar_tx": False}),
    ],
)
def test_las_escrituras_que_leen_primero_toman_el_lock_antes_de_leer(client, tarjeta, prestamo, monkeypatch, modulo, lectura, metodo, ruta, cuerpo):
    client.post("/api/inv", json={"nombre": "I", "tipo": "fija", "monto_invertido": 2, "tasa_ea": 10})
    client.post("/api/cobrar", json={"nombre": "Amigo", "monto_prestado": 1000})
    client.post("/api/activo", json={"nombre": "A", "valor_inicial": 1})
    client.post("/api/rec", json={"nombre": "R", "tipo": "gasto", "monto": 1, "frecuencia": "mensual"})
    original = getattr(modulo, lectura)
    en_transaccion = []

    def espia(conn, *args):
        en_transaccion.append(conn.in_transaction)
        return original(conn, *args)

    monkeypatch.setattr(modulo, lectura, espia)
    if cuerpo and cuerpo.get("tarjeta_id") == "TARJETA":
        cuerpo = {**cuerpo, "tarjeta_id": tarjeta["id"]}
    ruta = ruta.replace("PRESTAMO", str(prestamo["id"])).replace("TARJETA", str(tarjeta["id"]))
    r = getattr(client, metodo)(ruta, json=cuerpo)
    assert r.is_success and en_transaccion[0] is True


def test_cobros_simultaneos_nunca_superan_el_saldo(client):
    fila = client.post("/api/cobrar", json={"nombre": "Amigo", "monto_prestado": 1000}).json()
    codigos = _en_paralelo(
        lambda _: client.post(f"/api/cobrar/{fila['id']}/cobro", json={"monto": 100, "registrar_tx": False}).status_code
    )
    assert (codigos.count(200), codigos.count(422)) == (10, PETICIONES - 10)
    assert client.get(f"/api/cobrar/{fila['id']}").json()["saldo_actual"] == 0


def test_retiros_parciales_simultaneos_con_el_mismo_saldo_final_aceptan_uno_solo(client):
    inv = client.post("/api/inv", json={"nombre": "Fondo", "tipo": "variable", "monto_invertido": 1000, "valor_actual": 1000}).json()
    cuerpo = {"tipo": "parcial", "monto": 100, "saldo_queda": 900, "registrar_tx": False}
    codigos = _en_paralelo(lambda _: client.post(f"/api/inv/{inv['id']}/retiro", json=cuerpo).status_code)
    assert (codigos.count(200), codigos.count(422)) == (1, PETICIONES - 1)
    assert next(i for i in guardadas("inversiones") if i["id"] == inv["id"])["valor_actual"] == 900
