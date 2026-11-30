from ..base.formato import cop
from ..catalogo.categorias import categorias_manuales

DESCRIPCION_RENDIMIENTO = "Un rendimiento cuenta de un solo lado: si capitaliza sube valor_actual sin transacción; si se paga, es un ingreso y el valor no cambia."

PREFIJOS_TX = {
    "inversion_nueva": "Nueva inversión",
    "aporte": "Aporte",
    "rendimiento": "Rendimiento",
    "retiro_total": "Retiro total",
    "retiro_parcial": "Retiro parcial",
    "compra": "Compra",
    "venta": "Venta",
    "prestamo": "Préstamo",
    "cobro": "Cobro",
}


def descripcion_tx(prefijo: str, nombre: str) -> str:
    return f"{PREFIJOS_TX[prefijo]} · {nombre}"


def texto_estimado_aporte(estimado: float) -> str:
    return f"Estimado: {cop(estimado)}. Ajusta si el mercado se movió."


def categoria_sugerida(rec: dict, nombres_por_tipo: dict) -> str:
    nombres = categorias_manuales(nombres_por_tipo, rec["tipo"])
    if rec["nombre"] in nombres:
        return rec["nombre"]
    return nombres[0] if nombres else ""
