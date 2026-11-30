from ..base.cartera import saldo_cartera
from ..base.formato import cop
from .cartera import DETALLE_CARTERA

TEXTOS_INTRO = {
    "titulo": "Empecemos con lo que ya tienes",
    "texto": "Nada de esto crea movimientos. Puedes saltar lo que no aplique.",
    "atras": "Atrás",
    "saltar": "Saltar",
    "siguiente": "Siguiente",
    "terminar": "Terminar",
    "cerrar": "Cerrar intro",
}

PASOS = (
    ("cartera", "Cartera", "¿Cuánto tienes hoy?", "Efectivo, cuenta de ahorros y billeteras, sumado en un solo saldo.", "Ingresar saldo", "saldo"),
    ("pasivos", "Deudas", "¿Tienes deudas?", "Créditos y tarjetas. Agrega cada una con su saldo de hoy.", "Agregar deuda", "saldo_actual"),
    ("inversiones", "Inversiones", "¿Tienes inversiones?", "CDT, fondos o préstamos con interés. Agrega cada una con su valor de hoy.", "Agregar inversión", "valor_actual"),
    ("por_cobrar", "Me deben", "¿Te deben plata?", "Préstamos sin interés que hiciste, con lo que falta por cobrar.", "Agregar préstamo", "saldo_actual"),
    ("activos", "Posesiones", "¿Tienes posesiones?", "Vehículo, vivienda u otros bienes, con su valor de hoy.", "Agregar bien", "valor_actual"),
    ("recurrentes", "Recurrentes", "¿Qué se repite cada mes?", "Salario, arriendo y suscripciones.", "Agregar recurrente", "monto"),
)


def _item(fila: dict, campo: str, simbolo: str) -> dict:
    return {"id": fila["id"], "nombre": fila["nombre"], "valor": cop(fila[campo], simbolo) if fila[campo] else None}


def _filas(estado: dict, id: str) -> list[dict]:
    if id != "cartera" or not estado["cartera"]:
        return estado[id]
    saldo = saldo_cartera(estado["transacciones"], estado["cartera"])
    return [{"id": 1, "nombre": DETALLE_CARTERA, "saldo": saldo}]


def armar_intro(estado: dict, simbolo: str = "$") -> dict:
    pasos = [
        {
            "id": id,
            "etiqueta": etiqueta,
            "contador": f"Paso {n} de {len(PASOS)}",
            "titulo": titulo,
            "texto": texto,
            "boton": boton,
            "items": [_item(fila, campo, simbolo) for fila in _filas(estado, id)],
        }
        for n, (id, etiqueta, titulo, texto, boton, campo) in enumerate(PASOS, start=1)
    ]
    return {**TEXTOS_INTRO, "pasos": pasos}
