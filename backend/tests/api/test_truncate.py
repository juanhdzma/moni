from backend.tests.conftest import CLAVE_TEST

from .helpers_api import guardadas

TX_OK = {"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 100}
TABLAS = ("transacciones", "pasivos", "inversiones", "activos", "recurrentes", "por_cobrar", "cartera", "categorias", "ops_ocultas")


def truncar(client):
    return client.post("/api/truncate", json={"clave": CLAVE_TEST})


def test_truncate_vacia_todo_y_reinicia_ids(client, tarjeta):
    client.post("/api/tx", json={**TX_OK, "tarjeta_id": tarjeta["id"]})
    client.post("/api/rec", json={"nombre": "Netflix", "tipo": "gasto", "monto": 40, "frecuencia": "mensual"})
    client.post("/api/inv", json={"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, "tasa_ea": 10})
    client.post("/api/activo", json={"nombre": "Casa", "valor_inicial": 1000})
    client.post("/api/cobrar", json={"nombre": "Amigo", "monto_prestado": 500})
    client.post("/api/categorias", json={"tipo": "gasto", "nombre": "Extra"})
    client.put("/api/cartera", json={"saldo": 700})
    client.post("/api/ops-ocultas", json={"clave": "pasivo:1:2026-01-01"})
    assert all(guardadas(tabla) for tabla in TABLAS)
    r = truncar(client)
    assert (r.status_code, r.json()) == (200, {"ok": True})
    assert all(guardadas(tabla) == [] for tabla in TABLAS if tabla != "categorias")
    assert [(c["tipo"], c["nombre"]) for c in guardadas("categorias")] == [
        ("gasto", "Mercado"), ("gasto", "Transporte"), ("gasto", "Otros"), ("ingreso", "Salario"), ("ingreso", "Otros"),
    ]
    assert client.get("/api/ops-ocultas").json() == {"items": [], "texto_vacio": "Ninguna operación oculta."}
    assert client.post("/api/tx", json=TX_OK).json()["id"] == 1


def test_el_aviso_de_truncate_nombra_todas_las_entidades_en_orden(client):
    meta = client.get("/api/meta").json()
    assert meta["truncate"] == {"palabra": "BORRAR"}
    assert meta["textos"]["peligro"]["descripcion_confirmar"] == (
        "Esto borra permanentemente: pasivos, inversiones, bienes, recurrentes, préstamos por cobrar, transacciones, saldos de cartera, "
        "categorías y operaciones ocultas. Se conservan las suscripciones push. Esta acción no se puede deshacer."
    )
    assert "backup" not in meta["textos"]
    assert "ackup" not in meta["textos"]["peligro"]["descripcion_confirmar"]


def test_backup_e_import_ya_no_existen(client):
    assert not {"/api/backup", "/api/import"} & set(client.app.openapi()["paths"])
    assert client.get("/api/backup").status_code == 404
    assert client.post("/api/import", json={}).status_code in (404, 405)
