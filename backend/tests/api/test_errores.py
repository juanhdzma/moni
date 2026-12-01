import pytest

from backend.core.mensajes import ETIQUETAS
from backend.main import app


def _campos_de_entrada():
    spec = app.openapi()
    for ruta, metodos in spec["paths"].items():
        for op in metodos.values():
            yield from (p["name"] for p in op.get("parameters", []) if p["in"] in ("path", "query"))
    pendientes = [
        c["schema"]
        for metodos in spec["paths"].values()
        for op in metodos.values()
        for c in op.get("requestBody", {}).get("content", {}).values()
    ]
    while pendientes:
        esquema = pendientes.pop()
        if "$ref" in esquema:
            esquema = spec["components"]["schemas"][esquema["$ref"].rsplit("/", 1)[1]]
        pendientes += esquema.get("anyOf", [])
        for nombre, hijo in esquema.get("properties", {}).items():
            yield nombre
            pendientes.append(hijo)


def test_cada_campo_de_entrada_tiene_nombre_en_espanol():
    credencial = {"id", "rawId", "response", "type", "clientExtensionResults", "authenticatorAttachment"}
    assert sorted(set(_campos_de_entrada()) - set(ETIQUETAS) - credencial) == []


@pytest.mark.parametrize("ruta,cuerpo,msg", [
    ("/api/rec", {"nombre": "", "tipo": "gasto", "monto": 1, "frecuencia": "mensual"}, "Nombre: No puede estar vacío"),
    ("/api/tx", {"tipo": "gasto", "categoria": "A", "monto": 2e12}, "Monto: Debe ser menor o igual que 1.000.000.000.000"),
    ("/api/inv", {"nombre": "I", "tipo": "fija", "monto_invertido": 1, "tasa_ea": 1001}, "Tasa: Debe ser menor o igual que 1.000"),
    ("/api/pasivo/1/adelanto", {"monto": 1}, "Ingresa el cupo disponible o el saldo después del adelanto"),
])
def test_el_422_antepone_el_campo_y_formatea_los_limites(client, ruta, cuerpo, msg):
    r = client.post(ruta, json=cuerpo)
    assert r.status_code == 422
    assert [e["msg"] for e in r.json()["detail"]] == [msg]


def test_los_422_de_dominio_tienen_la_misma_forma(client):
    r = client.post("/api/categorias", json={"tipo": "gasto", "nombre": " "})
    assert r.json() == {"detail": [{"loc": ["body"], "msg": "Nombre vacío", "type": "domain_error"}]}


@pytest.mark.parametrize("metodo,ruta,status,detalle", [
    ("get", "/api/nada", 404, "No encontrado"),
    ("get", "/no-existe.js", 404, "No encontrado"),
    ("patch", "/api/tx/1", 405, "Método no permitido"),
])
def test_404_y_405_responden_en_espanol(client, metodo, ruta, status, detalle):
    r = client.request(metodo, ruta)
    assert (r.status_code, r.json()) == (status, {"detail": detalle})


def test_un_cuerpo_ilegible_responde_en_espanol(client):
    cabeceras = {"Content-Type": "application/json", "X-Moni-Request": "1"}
    r = client.post("/api/auth/login", content=b'{"clave":"\xff"}', headers=cabeceras)
    assert (r.status_code, r.json()) == (400, {"detail": "No se pudo leer el cuerpo de la solicitud"})


def test_los_errores_de_push_no_usan_nombres_internos(client):
    r = client.post("/api/push/subscribe", json={"endpoint": "https://malo.example/x", "keys": {"p256dh": "a", "auth": "b"}})
    assert r.json()["detail"][0]["msg"] == "Dirección de notificaciones: El servicio de notificaciones de este navegador no está permitido"
    r = client.post("/api/push/enviar", json={"title": "a", "url": "http://x"})
    assert r.json()["detail"][0]["msg"] == "Ruta: Debe ser una ruta relativa que empiece con /"
