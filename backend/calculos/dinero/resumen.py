import datetime

from ..base.fechas import mes_de
from ..base.numeros import porcentaje
from ..base.cartera import balance_cartera, es_gasto_cartera, saldo_cartera
from .flujos import net_worth
from ..base.formato import con_variacion, cop, cop_corto, frase, plural, porcentaje_texto, signo_de, tono_de_valor
from .series import (
    clave_mes,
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

MESES_ESTE_MES = 6
MESES_PROYECCION = 12
MESES_VENTANA_PROYECCION = 12


def frase_mes(ahorro_pct: float, ingresos: float) -> dict:
    if ingresos <= 0:
        return {"tipo": "sin_ingresos", **frase("Todavía no entró plata este mes.")}
    if ahorro_pct >= 0:
        porcentaje = (f"{porcentaje_texto(ahorro_pct)}%", "positivo")
        return {"tipo": "quedo", "pct": ahorro_pct, **frase("Te quedó el ", porcentaje, " de lo que entró.")}
    porcentaje = (f"{porcentaje_texto(-ahorro_pct)}%", "negativo")
    return {"tipo": "excedio", "pct": -ahorro_pct, **frase("Salió ", porcentaje, " más de lo que entró.")}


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
    ultimos12 = monthly_patrimonio(txs, MESES_VENTANA_PROYECCION, hoy)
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
        "proy_delta": sum(ultimos12) / len(ultimos12) * MESES_PROYECCION,
        "texto_proyeccion": f"proyectados en {MESES_PROYECCION} meses",
        "cuota_total": sum(d["cuota_mensual"] for d in vigentes),
        "pasivos_activos": len(vigentes),
        "total_invertido": total_invertido,
        "ganancia_inv": ganancia,
        "ganancia_inv_pct": porcentaje(ganancia, total_invertido),
    }, "patrimonio", "proy_delta")


def _parte(id: str, nombre: str, valor: float, negativo: bool, detalle: str, tono: str) -> dict:
    firmado = -abs(valor) if negativo else abs(valor)
    return {
        "id": id,
        "nombre": nombre,
        "valor": valor,
        "valor_firmado": firmado,
        "valor_signo": signo_de(firmado),
        "negativo": negativo,
        "detalle": detalle,
        "tono": tono,
    }


def _detalle_ganancia(resumen: dict, simbolo: str) -> str:
    ganancia, ganancia_pct = resumen["ganancia_inv"], resumen["ganancia_inv_pct"]
    signo = "+" if ganancia >= 0 else ""
    signo_pct = "+" if ganancia_pct >= 0 else "−"
    return f"{signo}{cop_corto(ganancia, simbolo)} ({signo_pct}{porcentaje_texto(abs(ganancia_pct))}%)"


def partes_patrimonio(resumen: dict, conteos: dict, simbolo: str = "$") -> list[dict]:
    detalle_inversiones = (
        _detalle_ganancia(resumen, simbolo)
        if resumen["total_invertido"] > 0
        else plural(conteos["inversiones"], "posición", "posiciones")
    )
    detalle_pasivos = f"{cop(resumen['cuota_total'], simbolo)}/mes · {plural(resumen['pasivos_activos'], 'pasivo', 'pasivos')}"
    partes = [
        _parte("activos", "Bienes", resumen["total_activos"], False, plural(conteos["activos"], "bien", "bienes"), "activos"),
        _parte("inversiones", "Inversiones", resumen["total_inv"], False, detalle_inversiones, "inversiones"),
        _parte("balance", "Cartera", resumen["efectivo"], resumen["efectivo"] < 0, "Efectivo y cuentas", "pasivos" if resumen["efectivo"] < 0 else "cartera"),
        _parte("pasivos", "Pasivos", resumen["total_pasivo"], True, detalle_pasivos, "pasivos"),
    ]
    if resumen.get("total_por_cobrar"):
        detalle_cobrar = plural(resumen["deudores"], "préstamo", "préstamos")
        partes.insert(2, _parte("porCobrar", "Me deben", resumen["total_por_cobrar"], False, detalle_cobrar, "cartera"))
    total = sum(abs(p["valor"]) for p in partes)
    return [{**p, "proporcion": abs(p["valor"]) / total * 100 if total > 0 else 0} for p in partes]


def _frase_evolucion(verbo: str, sujeto: str, mes_desde: str, desde: float, hasta: float, simbolo: str) -> dict:
    cambio = hasta - desde
    partes = [verbo]
    if cambio != 0:
        signo = "+" if cambio > 0 else "−"
        tono = "negativo" if cambio < 0 else "positivo"
        partes += [" ", (f"{signo}{cop_corto(abs(cambio), simbolo)}", tono)]
    partes += [f"{sujeto} desde fin de {mes_desde}: de {cop_corto(desde, simbolo)} a ", (cop_corto(hasta, simbolo), "fuerte"), "."]
    return frase(*partes)


def evolucion(estado, serie: str, periodo: str, hoy: datetime.date, simbolo: str = "$") -> dict:
    txs = estado["transacciones"]
    inv = serie == "inversiones"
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
        "serie": serie,
        "periodo": periodo,
        "meses": count,
        "puntos": puntos,
        "desde": desde,
        "cambio": cambio,
        "nombre_serie": serie.capitalize(),
        "tono": "inversiones" if inv else "cartera",
        "descripcion_grafico": f"Evolución mensual de {serie}",
        "frase": _frase_evolucion(verbo, sujeto, puntos[0]["mes"], desde, hasta, simbolo),
    }


def este_mes(estado, hoy: datetime.date) -> dict:
    txs = estado["transacciones"]
    mes = _balance_mes(txs, hoy)
    entro = serie_mensual(txs, MESES_ESTE_MES, lambda l: sum(t["monto"] for t in l if t["tipo"] == "ingreso"), hoy)
    salio = serie_mensual(txs, MESES_ESTE_MES, lambda l: sum(t["monto"] for t in l if es_gasto_cartera(t)), hoy)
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
        "meses": [{"mes": etiquetas[i], "entro": entro[i], "salio": salio[i]} for i in range(MESES_ESTE_MES)],
    }
