from ..base.errores import ErrorDeDominio
from ..base.fechas import fecha_dma
from ..base.formato import cop, plural, porcentaje_texto, signo_de, texto_ganancia, tono_de_valor, top_segmentos
from ..base.numeros import pesos, porcentaje
from ..catalogo.constantes import ID_POR_COBRAR, tiene_saldo
from .resumenes import efectivo_registrado
from .textos import confirmar_eliminar


TEXTO_VACIO_MIS_ACTIVOS = {
    "titulo": "Todavía no registraste activos",
    "texto": "Con el botón Nuevo agregas tu saldo en cartera, inversiones, bienes o plata que te deben.",
}


def derivar_cobrar(fila: dict) -> dict:
    return {**fila, "activa": tiene_saldo(fila)}


def aplicar_cobro(fila: dict, monto: float) -> dict:
    if monto > pesos(fila["saldo_actual"]):
        raise ErrorDeDominio("El cobro supera lo que te deben", 422)
    return {"saldo_actual": pesos(fila["saldo_actual"] - monto)}


def aplicar_prestamo(fila: dict, monto: float) -> dict:
    return {
        "saldo_actual": pesos(fila["saldo_actual"] + monto),
        "monto_prestado": pesos(fila["monto_prestado"] + monto),
    }


def textos_cobrar(fila: dict) -> dict:
    cobrado = fila["monto_prestado"] - fila["saldo_actual"]
    desde = f" · desde {fecha_dma(fila['fecha'])}" if fila.get("fecha") else ""
    return {
        "detalle": f"Prestado {cop(fila['monto_prestado'])}{desde}",
        "cobrado": f"Cobrado {cop(cobrado)}" if cobrado > 0 else "Sin abonos",
        "progreso": f"{porcentaje_texto(porcentaje(cobrado, fila['monto_prestado']))}% cobrado",
        "fecha_cobro": f"Cobrar el {fecha_dma(fila['fecha_cobro'])}" if fila.get("fecha_cobro") else None,
        "titulo_cobro": f"Registrar cobro · {fila['nombre']}",
        "titulo_prestar": f"Prestar más · {fila['nombre']}",
        "confirmar_eliminar": confirmar_eliminar(fila["nombre"]),
    }


def con_textos_cobrar(fila: dict) -> dict:
    return {**fila, "textos": textos_cobrar(fila)}


def resumen_por_cobrar(filas: list[dict]) -> dict:
    filas = [con_textos_cobrar(f) for f in filas]
    activas = [f for f in filas if f["activa"]]
    terminados = [f for f in filas if not f["activa"]]
    return {
        "total_actual": sum(f["saldo_actual"] for f in activas),
        "items": activas,
        "terminados": terminados,
        "titulo_terminados": f"Saldados ({len(terminados)})" if terminados else None,
    }


def resumen_mis_activos(inversiones: list[dict], bienes: list[dict], por_cobrar: list[dict], efectivo: float | None = None) -> dict:
    deben = [f for f in por_cobrar if f["activa"]]
    secciones = [
        ("inversiones", "Inversiones", sum(i["valor_actual"] for i in inversiones)),
        ("activos", "Bienes", sum(a["valor_actual"] for a in bienes)),
        (ID_POR_COBRAR, "Me deben", sum(f["saldo_actual"] for f in deben)),
    ]
    if efectivo is not None:
        secciones.append(("cartera", "Cartera", efectivo))
    invertido = sum(i["monto_invertido"] for i in inversiones) + sum(a["valor_inicial"] for a in bienes)
    ganancia = secciones[0][2] + secciones[1][2] - invertido
    segmentos = top_segmentos([
        {"key": clave, "label": nombre, "valor": valor, "tono": "cartera" if clave == ID_POR_COBRAR else clave}
        for clave, nombre, valor in secciones
    ])
    cantidad = len(inversiones) + len(bienes) + len(deben)
    total = sum(valor for _, _, valor in secciones)
    return {
        "total": total,
        "texto_cero": None if total else "Sin saldo",
        "ganancia_tono": tono_de_valor(ganancia),
        "ganancia_signo": signo_de(ganancia),
        "mostrar_ganancia": invertido > 0,
        "texto_ganancia": f"{texto_ganancia(ganancia, porcentaje(ganancia, invertido))} en inversiones y bienes",
        "texto_posiciones": (" · " if invertido > 0 else "") + plural(cantidad, "posición", "posiciones") if cantidad else None,
        "texto_vacio": None if inversiones or bienes or por_cobrar or efectivo is not None else TEXTO_VACIO_MIS_ACTIVOS,
        "segmentos": [{**s, "opacidad": 1} for s in segmentos],
    }


def armar_mis_activos(estado: dict) -> dict:
    efectivo = efectivo_registrado(estado["transacciones"], estado["cartera"])
    return resumen_mis_activos(estado["inversiones"], estado["activos"], estado["por_cobrar"], efectivo)
