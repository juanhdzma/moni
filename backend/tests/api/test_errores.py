import re
from pathlib import Path

import pytest

from backend.core.etiquetas import ETIQUETAS, ETIQUETAS_DE_FORMULARIO
from backend.main import app


TEXTOS_TS = Path(__file__).resolve().parents[3] / "web" / "src" / "lib" / "textos.ts"


def _texto_del_front(seccion, clave):
    fuente = TEXTOS_TS.read_text()
    constantes = dict(re.findall(r"^const (\w+) = '(.*)'$", fuente, re.M))
    if seccion:
        fuente = re.search(rf"^  {seccion}: {{(.*?)^  }},", fuente, re.M | re.S).group(1)
    valor = constantes.get(clave) or re.search(rf"\b{clave}: ('[^']*'|\w+)", fuente).group(1)
    texto = valor.strip("'") if valor.startswith("'") else constantes.get(valor, valor)
    return re.sub(r" \([^)]*\)$", "", texto)


def _textos_del_front():
    fuente = "".join(p.read_text() for p in TEXTOS_TS.parent.glob("textos*.ts"))
    literales = re.findall(r"'((?:[^'\\]|\\.)*)'", fuente)
    return {re.sub(r" \([^)]*\)$", "", t) for t in literales}


# campos sin formulario propio (query, credenciales, payloads internos): su etiqueta solo vive en el backend
SIN_LABEL_EN_FRONT = {
    "activo", "auth", "body", "clase_pasivo", "col", "dir", "endpoint", "expirationTime", "keys", "limite", "modo",
    "op_clave", "p256dh", "passkey_id", "periodo", "row_id", "saldo", "sesion_id", "sub_id", "tag", "title",
    "tx_id", "url", "valor",
}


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


def test_no_hay_etiquetas_de_campos_que_no_existen():
    campos = set(_campos_de_entrada())
    propias = {campo for etiquetas in ETIQUETAS_DE_FORMULARIO.values() for campo in etiquetas}
    assert sorted((set(ETIQUETAS) | propias) - campos) == []


@pytest.mark.parametrize("formulario,campo,seccion,clave", [
    (None, "nombre", None, "nombre"),
    (None, "valor_actual", None, "VALOR_ACTUAL"),
    (None, "crear_tx", "registro", "label_crear_tx"),
    (None, "registrar_tx", "registro", "label_registrar_tx"),
    (None, "cuota_mensual", "pasivo", "label_cuota_mensual"),
    (None, "cupo", "pasivo", "label_cupo"),
    (None, "franquicia", "pasivo", "label_franquicia"),
    (None, "dia_cuota", "pasivo", "label_dia_cuota"),
    (None, "monto_inicial", "pasivo", "label_monto_inicial"),
    (None, "saldo_actual", "pasivo", "label_saldo"),
    (None, "tasa_ea", "pasivo", "label_tasa"),
    (None, "fecha_inicio", "pasivo", "label_fecha_inicio"),
    ("pasivo:alta", "monto_inicial", "pasivo", "label_monto_credito"),
    ("pasivo:tarjeta", "saldo_actual", "pasivo", "label_pasivo_tarjeta"),
    (None, "total_pagado", "pago", "label_monto"),
    (None, "nuevo_saldo", "pago", "label_saldo_nuevo"),
    ("pasivo/pago", "fecha", "pago", "label_fecha"),
    (None, "disponible_nuevo", "adelanto", "label_disponible_nuevo"),
    ("pasivo/adelanto", "monto", "adelanto", "label_monto"),
    ("pasivo/adelanto", "nuevo_saldo", "adelanto", "label_saldo_nuevo"),
    ("pasivo/adelanto", "registrar_tx", "adelanto", "label_registrar"),
    (None, "monto_invertido", "inversion", "label_monto_invertido"),
    (None, "pago", "inversion", "label_pago"),
    (None, "dia_pago", "inversion", "label_dia_pago"),
    (None, "capitaliza", "inversion", "label_destino_rendimiento"),
    ("inv", "tasa_ea", "inversion", "label_tasa"),
    ("inv/retiro", "tipo", "retiro", "label_tipo"),
    ("inv/retiro", "monto", "retiro", "label_monto_parcial"),
    ("inv/retiro:total", "monto", "retiro", "label_monto_total"),
    (None, "saldo_queda", "retiro", "label_saldo_queda"),
    ("activo:alta", "valor_inicial", "activo", "label_valor_inicial_nuevo"),
    (None, "valor_inicial", "activo", "label_valor_inicial_edicion"),
    (None, "fecha_adquisicion", "activo", "label_fecha"),
    (None, "monto_prestado", "por_cobrar", "label_monto_prestado"),
    (None, "fecha_cobro", "por_cobrar", "label_fecha_cobro"),
    ("cobrar", "saldo_actual", "por_cobrar", "label_saldo"),
    ("cobrar", "fecha", "por_cobrar", "label_fecha"),
    ("cobrar/cobro", "monto", "por_cobrar", "label_monto_cobro"),
    ("cobrar/prestar", "monto", "por_cobrar", "label_monto_prestar"),
    (None, "tarjeta_id", "transacciones", "label_pagado_con"),
])
def test_la_etiqueta_es_el_label_del_front(formulario, campo, seccion, clave):
    etiquetas = ETIQUETAS if formulario is None else ETIQUETAS_DE_FORMULARIO[formulario]
    assert etiquetas[campo] == _texto_del_front(seccion, clave)


@pytest.mark.parametrize("ruta,cuerpo,msg", [
    ("/api/rec", {"nombre": "", "tipo": "gasto", "monto": 1, "frecuencia": "mensual"}, "Nombre: No puede estar vacío"),
    ("/api/tx", {"tipo": "gasto", "categoria": "A", "monto": 2e12}, "Monto: Debe ser menor o igual que 1.000.000.000.000"),
    ("/api/inv", {"nombre": "I", "tipo": "fija", "monto_invertido": 1, "tasa_ea": 1001}, "Tasa de rendimiento: Debe ser menor o igual que 1.000"),
    ("/api/inv/1/retiro", {"tipo": "total", "monto": 0}, "Monto que recibes: Debe ser mayor que 0"),
    ("/api/pasivo", {"nombre": "V", "clase_pasivo": "tarjeta", "saldo_actual": 2e12}, "Pasivo actual: Debe ser menor o igual que 1.000.000.000.000"),
    ("/api/pasivo", {"nombre": "P", "saldo_actual": 1, "monto_inicial": -1}, "Monto del crédito: Debe ser mayor o igual que 0"),
    ("/api/pasivo/1/adelanto", {"monto": 1}, "Ingresa el cupo disponible o el saldo después del adelanto"),
])
def test_el_422_antepone_el_campo_y_formatea_los_limites(client, ruta, cuerpo, msg):
    r = client.post(ruta, json=cuerpo)
    assert r.status_code == 422
    assert [e["msg"] for e in r.json()["detail"]] == [msg]


def test_los_422_de_dominio_tienen_la_misma_forma(client):
    creado = client.post("/api/cobrar", json={"nombre": "Ana", "monto_prestado": 1000}).json()
    r = client.put(f"/api/cobrar/{creado['id']}", json={"nombre": "Ana", "monto_prestado": 500})
    assert r.json() == {"detail": [{"loc": ["body"], "msg": "El saldo no puede superar lo prestado", "type": "domain_error"}]}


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
    r = client.post("/api/push/subscribe", json={"endpoint": "https://malo.example/x", "keys": {"p256dh": "BNcRdreALRFXTkOOUHK1EtK2wtaz5Ry4YfYCA_0QTpQtUbVlUls0VJXg7A8u-Ts1XbjhazAkj7I99e8QcYP7DkM", "auth": "tBHItJI5svbpez7KI4CCXg"}})
    assert r.json()["detail"][0]["msg"] == "Dirección de notificaciones: El servicio de notificaciones de este navegador no está permitido"
    r = client.post("/api/push/enviar", json={"title": "a", "url": "http://x"})
    assert r.json()["detail"][0]["msg"] == "Ruta: Debe ser una ruta relativa que empiece con /"


def test_toda_etiqueta_de_formulario_esta_en_textos_del_front():
    assert SIN_LABEL_EN_FRONT <= set(ETIQUETAS)
    textos = _textos_del_front()
    generales = {c: t for c, t in ETIQUETAS.items() if c not in SIN_LABEL_EN_FRONT}
    propias = {
        (formulario, c): t
        for formulario, etiquetas in ETIQUETAS_DE_FORMULARIO.items()
        for c, t in etiquetas.items()
        if (formulario, c) != ("cartera", "saldo")
    }
    huerfanas = [t for t in (*generales.values(), *propias.values()) if re.sub(r" \([^)]*\)$", "", t) not in textos]
    assert sorted(huerfanas) == []
