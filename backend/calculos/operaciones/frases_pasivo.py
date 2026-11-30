from typing import Optional

from ..base.formato import cop, porcentaje_texto
from .finanzas import intereses_pagados, meses_restantes
from .textos_filas import confirmar_eliminar
from ..catalogo.constantes import MODOS_PAGO


PREFIJOS_PAGO = {"cuota": "Cuota", "abono": "Abono", "liquidar": "Liquidación"}


def descripcion_pago(
    nombre: str, capital: float, intereses: float, modo: str = "cuota"
) -> str:
    return f"{PREFIJOS_PAGO[modo]} · {nombre} (capital {cop(capital)}, intereses {cop(intereses)})"


def descripcion_adelanto(nombre: str) -> str:
    return f"Adelanto · {nombre}"


def descripcion_credito(nombre: str) -> str:
    return f"Crédito · {nombre}"


def _intereses_texto(intereses: Optional[dict]) -> Optional[str]:
    if intereses is None:
        return None
    return ("" if intereses["exacto"] else "~") + cop(intereses["valor"])


def _columnas(pasivo: dict, intereses: Optional[str], ayuda: str) -> list[dict]:
    def columna(etiqueta, texto, ayuda=None, tono=None):
        return {"etiqueta": etiqueta, "texto": texto, "ayuda": ayuda, "tono": tono}

    return [
        columna("Capital", cop(pasivo["monto_inicial"] - pasivo["saldo_actual"])),
        *([columna("Intereses", intereses, ayuda, "pasivos")] if intereses is not None else []),
        columna("Total", cop(pasivo["monto_inicial"])),
    ]


def _titulos_pago(pasivo: dict) -> dict:
    return {m["value"]: f"{m['label']} · {pasivo['nombre']}" for m in MODOS_PAGO}


def frases_pasivo(pasivo: dict) -> dict:
    cupo = pasivo.get("cupo") or 0
    meses = meses_restantes(pasivo["saldo_actual"], pasivo["tasa_ea"], pasivo["cuota_mensual"])
    pagados = intereses_pagados(pasivo)
    intereses = _intereses_texto(pagados)
    ayuda = (
        "Suma de los pagos registrados en Moni"
        if pagados and pagados["exacto"]
        else "Estimado por amortización — todavía no hay pagos registrados"
    )
    a_favor = pasivo["saldo_actual"] < 0
    return {
        "saldo_texto": cop(abs(pasivo["saldo_actual"])),
        "saldo_nota": "Saldo a favor" if a_favor else None,
        "saldo_tono": "positivo" if a_favor else "pasivos",
        "detalle": (
            f"Cupo {cop(cupo)}" if cupo > 0 else "Sin cupo definido"
        ) if pasivo["es_tarjeta"] else (
            f"{porcentaje_texto(pasivo['tasa_ea'], 2)}% EA · {cop(pasivo['cuota_mensual'])}/mes"
            if pasivo["activa"] else f"{porcentaje_texto(pasivo['tasa_ea'], 2)}% EA"
        ),
        "meses_restantes_texto": f"~{meses}m" if meses else None,
        "progreso_texto": f"{porcentaje_texto(pasivo['progreso_pct'])}% pagado",
        "intereses_texto": intereses,
        "intereses_ayuda": ayuda,
        "disponible_texto": cop(max(0, cupo - pasivo["saldo_actual"])) if pasivo["tiene_cupo"] else None,
        "intereses_saldada_texto": f"{intereses} en intereses" if intereses else None,
        "saldada_badge": "Saldado",
        "capital_pagado_texto": "capital total pagado",
        "columnas": _columnas(pasivo, intereses, ayuda),
        "titulos_pago": _titulos_pago(pasivo),
        "titulo_adelanto": f"Pedir adelanto · {pasivo['nombre']}",
        "confirmar_eliminar": confirmar_eliminar(pasivo["nombre"]),
    }


def con_frases_pasivo(pasivo: dict) -> dict:
    return {**pasivo, "frases": frases_pasivo(pasivo)}


def _parte(texto: str, tono: Optional[str] = None) -> dict:
    return {"texto": texto, "tono": tono}


def frases_resumen(resumen: dict) -> dict | None:
    intereses = resumen["total_intereses"]
    if resumen["total_cuotas"] <= 0 and intereses <= 0:
        return None
    partes = []
    if resumen["total_cuotas"] > 0:
        partes += [_parte(cop(resumen["total_cuotas"]), "fuerte"), _parte("/mes en cuotas")]
    if intereses > 0:
        valor = ("~" if resumen["intereses_aproximado"] else "") + cop(intereses)
        partes += [*([_parte(" · ")] if partes else []), _parte(valor, "negativo"), _parte(" pagados en intereses")]
    return {"partes": partes}


TEXTO_VACIO_PASIVOS = {"titulo": "No registraste pasivos", "texto": "Con el botón Nuevo pasivo agregas un crédito o una tarjeta."}


def _texto_cero(total: float) -> str | None:
    if total > 0:
        return None
    return f"Tienes {cop(-total)} a favor" if total else "Estás al día"


def con_frases(resumen: dict) -> dict:
    def anotar(filas: list[dict]) -> list[dict]:
        return [con_frases_pasivo(d) for d in filas]

    publico = {k: v for k, v in resumen.items() if k not in ("intereses_aproximado", "total_cuotas", "total_intereses")}
    return {
        **publico,
        "texto_vacio": None if any(resumen[k] for k in ("creditos", "tarjetas", "terminadas")) else TEXTO_VACIO_PASIVOS,
        "texto_cero": _texto_cero(resumen["total"]),
        "dato": frases_resumen(resumen),
        "creditos": anotar(resumen["creditos"]),
        "tarjetas": anotar(resumen["tarjetas"]),
        "terminadas": anotar(resumen["terminadas"]),
    }
