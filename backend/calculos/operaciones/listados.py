import unicodedata
from datetime import timedelta

from ..catalogo.categorias import categorias_manuales
from ..catalogo.constantes import DEFAULTS_FORMULARIOS, TIPOS_TX, TIPOS_TX_EDITABLES, icono_url
from ..base.cartera import balance_cartera, es_gasto_cartera
from ..base.fechas import mes_de, nombre_mes, normalizar_fecha, parse_fecha
from ..base.formato import con_variacion, frase_flujo, signo_de, texto_neto_cero, top_segmentos
from ..base.numeros import monto_firmado

COLUMNAS_ORDEN = ("fecha", "tipo", "categoria", "descripcion", "monto")
ETIQUETAS_COLUMNA = {
    "fecha": "Fecha",
    "tipo": "Tipo",
    "categoria": "Categoría",
    "descripcion": "Descripción",
    "monto": "Monto",
}
OCULTAS_EN_MOVIL = ("tipo", "categoria")
DIRECCION_INICIAL = {"fecha": -1, "tipo": 1, "categoria": 1, "descripcion": 1, "monto": -1}
ETIQUETAS_TIPO_FILA = {o["value"]: o["label"] for o in TIPOS_TX}
TONO_TX = {"ingreso": "ingreso", "gasto": "gasto", "transfer": "neutro"}
EFECTIVO_DEBITO = "Efectivo / Débito"
PAGINA_TX = 50
TEXTO_VER_MAS = "Ver más"


def columnas_transaccion():
    columnas = [
        {
            "col": c,
            "label": ETIQUETAS_COLUMNA[c],
            "dir_defecto": DIRECCION_INICIAL[c],
            "ordenable": True,
            "oculta_en_movil": c in OCULTAS_EN_MOVIL,
        }
        for c in COLUMNAS_ORDEN
    ]
    columnas.append(
        {"col": "metodo_pago", "label": "Método de pago", "dir_defecto": 1, "ordenable": False, "oculta_en_movil": False}
    )
    return columnas


def atributos_visuales_tx(tx):
    tarjeta = tx.get("tarjeta_nombre") is not None
    icono = (tx.get("tarjeta_franquicia") or "Otra") if tarjeta else "efectivo"
    return {
        "editable": tx["tipo"] in TIPOS_TX_EDITABLES,
        "tono": TONO_TX[tx["tipo"]],
        "icono_url": icono_url(icono),
    }


def derivar_tx(fila, pasivos_por_id):
    tx = dict(fila)
    tx["fecha"] = normalizar_fecha(fila["fecha"])
    tx["monto_firmado"] = monto_firmado(fila["tipo"], fila["monto"])
    tx["monto_signo"] = signo_de(tx["monto_firmado"])
    tarjeta_id = fila.get("tarjeta_id")
    tarjeta = pasivos_por_id.get(tarjeta_id) if fila["tipo"] == "gasto" and tarjeta_id else None
    tx["tarjeta_nombre"] = tarjeta["nombre"] if tarjeta else None
    tx["tarjeta_franquicia"] = tarjeta["franquicia"] if tarjeta else None
    if tarjeta:
        nombre = tarjeta["nombre"]
        tx["metodo_pago"] = nombre[:20] + "…" if len(nombre) > 20 else nombre
    else:
        tx["metodo_pago"] = EFECTIVO_DEBITO
    return {**tx, **atributos_visuales_tx(tx)}


def etiqueta_mes(mes):
    anio, m = mes.split("-")
    return f"{nombre_mes(int(m)).lower()} de {anio}"


def meses_disponibles(txs):
    return sorted({mes_de(t["fecha"]) for t in txs if parse_fecha(t["fecha"])}, reverse=True)


def categorias_disponibles(txs):
    return sorted({t["categoria"] for t in txs})


def inicio_semana(d):
    return d - timedelta(days=d.weekday())


def grupo_fecha(fecha, hoy):
    d = parse_fecha(fecha)
    if d is None:
        return ""
    diff = (hoy - d).days
    if diff == 0:
        return "Hoy"
    if diff == 1:
        return "Ayer"
    if d >= inicio_semana(hoy):
        return "Esta semana"
    if (d.year, d.month) == (hoy.year, hoy.month):
        return "Este mes"
    mes = nombre_mes(d.month).lower()
    return f"{mes[0].upper()}{mes[1:]} - {d.year}"


TEXTO_VACIO_TX = {"titulo": "Sin movimientos", "texto": "Registra un ingreso o gasto y aparece aquí."}


def resumen_tx(txs):
    balance = balance_cartera(txs)
    por_cat = {}
    for t in txs:
        if es_gasto_cartera(t):
            por_cat[t["categoria"]] = por_cat.get(t["categoria"], 0) + t["monto"]
    segmentos = [{"key": c, "label": c, "valor": v} for c, v in por_cat.items()]
    return con_variacion({
        "neto": balance["quedo"],
        "texto_cero": texto_neto_cero(balance["quedo"]),
        "dato": frase_flujo("entró", "salió", balance["ingresos"], balance["gastos"]) if balance["ingresos"] or balance["gastos"] else None,
        "segmentos": top_segmentos(segmentos),
    }, "neto")


def _titulo_resumen(filtrado):
    return "Te quedó con estos filtros" if filtrado else "Te quedó"


def _clave_texto(v):
    plano = unicodedata.normalize("NFC", v.casefold()).replace("ñ", "n\uffff")
    base = "".join(c for c in unicodedata.normalize("NFD", plano) if not unicodedata.combining(c))
    return (base, plano, v.swapcase())


def orden_por_dia(t):
    return (t["fecha"][:10], t["id"])


def listar_transacciones(txs, col="fecha", dir=-1, tipo="", mes="", cat="", *, hoy, limite=PAGINA_TX):
    meses = meses_disponibles(txs)
    categorias = categorias_disponibles(txs)
    tipo = tipo if tipo in TIPOS_TX_EDITABLES else ""
    mes = mes if mes in meses else ""
    cat = cat if cat in categorias else ""

    if col == "monto":
        def clave(t):
            return t["monto"]
    elif col == "fecha":
        clave = orden_por_dia
    else:
        def clave(t):
            return _clave_texto(str(t.get(col) or ""))

    filtradas = [
        t for t in txs
        if (not tipo or t["tipo"] == tipo) and (not mes or mes_de(t["fecha"]) == mes) and (not cat or t["categoria"] == cat)
    ]
    items = sorted((t for t in filtradas if t["tipo"] != "transfer"), key=clave, reverse=dir == -1)
    hay_mas = len(items) > limite

    items = [
        {
            **t,
            "tipo_label": ETIQUETAS_TIPO_FILA[t["tipo"]],
            "aria_editar": f"Editar {t['descripcion'] or t['categoria']}",
            "grupo": grupo_fecha(t["fecha"], hoy) if col == "fecha" else None,
        }
        for t in items[:limite]
    ]
    pills = []
    if mes:
        pills.append({"campo": "mes", "label": etiqueta_mes(mes)})
    if tipo:
        pills.append({"campo": "tipo", "label": ETIQUETAS_TIPO_FILA[tipo] + "s"})
    if cat:
        pills.append({"campo": "cat", "label": cat})
    return {
        "items": items,
        "siguiente_limite": limite + PAGINA_TX if hay_mas else None,
        "texto_ver_mas": TEXTO_VER_MAS if hay_mas else None,
        "hay_movimientos": any(t["tipo"] != "transfer" for t in txs),
        "filtros": {"mes": mes, "cat": cat},
        "opciones": {
            "meses": [{"value": m, "label": etiqueta_mes(m)} for m in meses],
            "categorias": categorias,
            "tipos": [{"value": k, "label": ETIQUETAS_TIPO_FILA[k] + "s"} for k in TIPOS_TX_EDITABLES],
        },
        "pills": pills,
        "resumen": {**resumen_tx(filtradas), "titulo": _titulo_resumen(bool(pills))},
        "texto_vacio": TEXTO_VACIO_TX,
    }


def _solo_dia(fecha):
    d = parse_fecha(fecha)
    return d.isoformat() if d else ""


def opciones_tx(categorias, pasivos, tx, hoy_iso, tarjeta_ligada=None):
    tipo = "ingreso" if tx and tx["tipo"] == "ingreso" else DEFAULTS_FORMULARIOS["tipo_tx"]
    nombres = {t: categorias_manuales(categorias, t) for t in ("ingreso", "gasto")}
    por_defecto = {t: n[0] if n else "" for t, n in nombres.items()}
    if tx and tx["categoria"] not in nombres[tipo]:
        nombres[tipo].append(tx["categoria"])
    tarjetas = [{"id": d["id"], "nombre": d["nombre"]} for d in pasivos if d["es_tarjeta"]]
    if tarjeta_ligada and tarjeta_ligada.get("eliminado"):
        tarjetas.append({"id": tarjeta_ligada["id"], "nombre": f"{tarjeta_ligada['nombre']} (eliminada)"})
    tarjeta_id = tx["tarjeta_id"] if tx and any(t["id"] == tx["tarjeta_id"] for t in tarjetas) else None
    return {
        "tarjetas": tarjetas,
        "categorias": nombres,
        "categoria_default": por_defecto,
        "inicial": {
            "tipo": tipo,
            "categoria": tx["categoria"] if tx and tx["categoria"] else por_defecto[tipo],
            "tarjeta_id": tarjeta_id,
            "fecha": _solo_dia(tx["fecha"]) if tx else hoy_iso,
        },
    }
