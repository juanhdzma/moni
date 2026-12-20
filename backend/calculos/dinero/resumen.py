import datetime

from ..base.fechas import mes_de
from ..base.numeros import porcentaje
from ..base.cartera import balance_cartera, saldo_cartera
from ..catalogo.constantes import ID_POR_COBRAR, SERIES_EVOLUCION
from .flujos import net_worth
from ..operaciones.resumenes import DETALLE_CARTERA, tono_cartera
from ..base.formato import con_variacion, cop, frase, plural, porcentaje_texto, signo_de, texto_ganancia, tono_de_valor
from .series import (
    clave_mes,
    deltas_meses_completos,
    etiquetas_meses,
    fechas_inversiones,
    fechas_transacciones,
    meses_periodo,
    monthly_inv_delta,
    monthly_patrimonio,
    serie_hacia_atras,
    serie_mensual,
)

TEXTO_VACIO_DASHBOARD = {"titulo": "Todavía no hay datos", "texto": "Registra un movimiento, un activo o un pasivo y aquí aparece tu resumen."}

CAMPOS_RESUMEN = ("patrimonio", "patrimonio_tono", "patrimonio_signo", "proy_delta", "proy_delta_tono", "proy_delta_signo", "texto_proyeccion")
COLECCIONES_PATRIMONIO = ("transacciones", "pasivos", "inversiones", "activos", "por_cobrar", "cartera")

MESES_ESTE_MES = 6
MESES_PROYECCION = 12
MESES_VENTANA_PROYECCION = 12
TEXTO_SIN_PROYECCION = "de proyección hasta cerrar tu primer mes"


def frase_mes(ahorro_pct: float, ingresos: float) -> dict:
    if ingresos <= 0:
        return frase("Todavía no entró plata este mes.")
    if ahorro_pct >= 0:
        porcentaje = (f"{porcentaje_texto(ahorro_pct)}%", "positivo")
        return frase("Te quedó el ", porcentaje, " de lo que entró.")
    porcentaje = (f"{porcentaje_texto(-ahorro_pct)}%", "negativo")
    return frase("Salió ", porcentaje, " más de lo que entró.")


def _del_mes(txs, hoy: datetime.date) -> list:
    clave = clave_mes(hoy, 0)
    return [t for t in txs if mes_de(t["fecha"]) == clave]


def _balance_mes(txs, hoy: datetime.date) -> dict:
    balance = balance_cartera(_del_mes(txs, hoy))
    return {**balance, "frase": frase_mes(porcentaje(balance["quedo"], balance["ingresos"]), balance["ingresos"])}


def resumen_dashboard(estado, hoy: datetime.date) -> dict:
    txs = estado["transacciones"]
    pasivos = estado["pasivos"]
    inversiones = estado["inversiones"]
    activos = estado["activos"]
    por_cobrar = estado.get("por_cobrar", [])

    vigentes = [d for d in pasivos if d["vigente"]]
    total_pasivo = sum(d["saldo_actual"] for d in vigentes)
    total_inv = sum(i["valor_actual"] for i in inversiones)
    total_activos = sum(a["valor_actual"] for a in activos)
    completos = deltas_meses_completos(txs, MESES_VENTANA_PROYECCION, hoy)
    total_invertido = sum(i["monto_invertido"] for i in inversiones)
    ganancia = total_inv - total_invertido
    cartera = estado.get("cartera", [])
    efectivo = saldo_cartera(txs, cartera)

    return con_variacion({
        "patrimonio": net_worth(txs, inversiones, activos, pasivos, por_cobrar, cartera),
        "total_por_cobrar": sum(c["saldo_actual"] for c in por_cobrar if c["activa"]),
        "deudores": sum(1 for c in por_cobrar if c["activa"]),
        "efectivo": efectivo,
        "total_pasivo": total_pasivo,
        "total_inv": total_inv,
        "total_activos": total_activos,
        "proy_delta": sum(completos) / len(completos) * MESES_PROYECCION if completos else 0,
        "texto_proyeccion": f"proyectados en {MESES_PROYECCION} meses" if completos else TEXTO_SIN_PROYECCION,
        "cuota_total": sum(d["cuota_mensual"] for d in vigentes),
        "pasivos_activos": len(vigentes),
        "total_invertido": total_invertido,
        "ganancia_inv": ganancia,
        "ganancia_inv_pct": porcentaje(ganancia, total_invertido),
    }, "patrimonio", "proy_delta")


def _parte(id: str, nombre: str, firmado: float, detalle: str, tono: str) -> dict:
    return {
        "id": id,
        "nombre": nombre,
        "valor_firmado": firmado,
        "valor_signo": signo_de(firmado),
        "detalle": detalle,
        "tono": tono,
    }


def partes_patrimonio(resumen: dict, conteos: dict) -> list[dict]:
    detalle_inversiones = (
        texto_ganancia(resumen["ganancia_inv"], resumen["ganancia_inv_pct"], veredicto=False)
        if resumen["total_invertido"] > 0
        else plural(conteos["inversiones"], "posición", "posiciones")
    )
    a_favor = resumen["total_pasivo"] < 0
    cuotas = "Saldo a favor" if a_favor else f"{cop(resumen['cuota_total'])}/mes"
    detalle_pasivos = f"{cuotas} · {plural(resumen['pasivos_activos'], 'pasivo', 'pasivos')}"
    efectivo = resumen["efectivo"]
    deuda = -resumen["total_pasivo"] if resumen["total_pasivo"] else 0
    partes = [
        _parte("activos", "Bienes", resumen["total_activos"], plural(conteos["activos"], "bien", "bienes"), "activos"),
        _parte("inversiones", "Inversiones", resumen["total_inv"], detalle_inversiones, "inversiones"),
        _parte("cartera", "Cartera", efectivo, DETALLE_CARTERA, tono_cartera(efectivo)),
        _parte("pasivos", "Pasivos", deuda, detalle_pasivos, "cartera" if a_favor else "pasivos"),
    ]
    if resumen.get("total_por_cobrar"):
        detalle_cobrar = plural(resumen["deudores"], "préstamo", "préstamos")
        partes.insert(2, _parte(ID_POR_COBRAR, "Me deben", resumen["total_por_cobrar"], detalle_cobrar, "cartera"))
    total = sum(abs(p["valor_firmado"]) for p in partes)
    return [{**p, "proporcion": abs(p["valor_firmado"]) / total * 100 if total > 0 else 0} for p in partes]


def armar_resumen_dashboard(estado: dict, hoy: datetime.date) -> dict:
    resumen = resumen_dashboard(estado, hoy)
    conteos = {nombre: len(estado[nombre]) for nombre in ("activos", "inversiones")}
    return {
        **{k: resumen[k] for k in CAMPOS_RESUMEN},
        "partes": partes_patrimonio(resumen, conteos),
        "texto_vacio": None if any(estado.values()) else TEXTO_VACIO_DASHBOARD,
    }


def colecciones_evolucion(serie: str) -> tuple[str, ...]:
    return ("transacciones", "inversiones") if serie == "inversiones" else COLECCIONES_PATRIMONIO


def _frase_evolucion(verbo: str, sujeto: str, mes_desde: str, desde: float, hasta: float) -> dict:
    cambio = hasta - desde
    partes = [verbo]
    if cambio != 0:
        signo = "+" if cambio > 0 else "−"
        tono = "negativo" if cambio < 0 else "positivo"
        partes += [" ", (f"{signo}{cop(abs(cambio))}", tono)]
    partes += [f"{sujeto} desde fin de {mes_desde}: de {cop(desde)} a ", (cop(hasta), "fuerte"), "."]
    return frase(*partes)


def evolucion(estado, serie: str, periodo: str, hoy: datetime.date) -> dict:
    txs = estado["transacciones"]
    inv = serie == "inversiones"
    meta_serie = next(s for s in SERIES_EVOLUCION if s["value"] == serie)
    fechas = fechas_transacciones(txs)
    if inv:
        fechas += fechas_inversiones(estado["inversiones"])
    count = meses_periodo(periodo, fechas, hoy)
    if inv:
        final = sum(i["valor_actual"] for i in estado["inversiones"])
        deltas = monthly_inv_delta(txs, count, hoy)
    else:
        final = net_worth(txs, estado["inversiones"], estado["activos"], estado["pasivos"], estado.get("por_cobrar", []), estado.get("cartera", []))
        deltas = monthly_patrimonio(txs, count, hoy)
    niveles = serie_hacia_atras(final, deltas)
    etiquetas = etiquetas_meses(count, hoy)
    puntos = [{"mes": etiquetas[i], "valor": niveles[i]} for i in range(count)]
    desde = puntos[0]["valor"]
    hasta = puntos[-1]["valor"]
    cambio = hasta - desde
    verbo = "Subiste" if cambio > 0 else "Bajaste" if cambio < 0 else "Te mantuviste"
    sujeto = " en inversiones" if inv else ""
    return {
        "puntos": puntos,
        "nombre_serie": meta_serie["label"],
        "tono": meta_serie["tono"],
        "descripcion_grafico": f"Evolución mensual de {serie}",
        "frase": _frase_evolucion(verbo, sujeto, puntos[0]["mes"], desde, hasta),
    }


def este_mes(estado, hoy: datetime.date) -> dict:
    txs = estado["transacciones"]
    mes = _balance_mes(txs, hoy)
    balances = serie_mensual(txs, MESES_ESTE_MES, balance_cartera, hoy)
    etiquetas = etiquetas_meses(MESES_ESTE_MES, hoy)
    return {
        "ingresos": mes["ingresos"],
        "gastos": mes["gastos"],
        "gastos_firmado": -mes["gastos"],
        "quedo": mes["quedo"],
        "tono_ingresos": tono_de_valor(mes["ingresos"]),
        "tono_gastos": "pasivos",
        "tono_quedo": tono_de_valor(mes["quedo"]),
        "signo_ingresos": signo_de(mes["ingresos"]),
        "signo_gastos": signo_de(-mes["gastos"]),
        "signo_quedo": signo_de(mes["quedo"]),
        "titulo": "Este mes en tu cartera",
        "etiqueta_ingresos": "Entró",
        "etiqueta_gastos": "Salió",
        "titulo_quedo": "Te quedó",
        "texto_tarjeta": "Lo pagado con tarjeta no sale de la cartera.",
        "frase": mes["frase"],
        "descripcion_grafico": f"Entró y salió por mes, últimos {MESES_ESTE_MES} meses",
        "meses": [{"mes": m, "entro": b["ingresos"], "salio": b["gastos"]} for m, b in zip(etiquetas, balances)],
    }
