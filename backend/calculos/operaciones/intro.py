from ..base.cartera import saldo_cartera
from ..base.formato import cop
from ..catalogo.constantes import ID_POR_COBRAR, TABLA_DE_ID
from .resumenes import DETALLE_CARTERA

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
    ("pasivos", "Pasivos", "¿Tienes pasivos?", "Créditos y tarjetas. Agrega cada uno con su saldo de hoy.", "Agregar pasivo", "saldo_actual"),
    ("inversiones", "Inversiones", "¿Tienes inversiones?", "CDT, fondos o préstamos con interés. Agrega cada una con su valor de hoy.", "Agregar inversión", "valor_actual"),
    (ID_POR_COBRAR, "Me deben", "¿Te deben plata?", "Préstamos sin interés que hiciste, con lo que falta por cobrar.", "Agregar préstamo", "saldo_actual"),
    ("activos", "Bienes", "¿Tienes bienes?", "Vehículo, vivienda u otros bienes, con su valor de hoy.", "Agregar bien", "valor_actual"),
    ("recurrentes", "Recurrentes", "¿Qué se repite cada mes?", "Salario, arriendo y suscripciones.", "Agregar recurrente", "monto"),
)


def _item(fila: dict, campo: str) -> dict:
    monto = fila[campo]
    texto = f"{cop(abs(monto))}{' a favor' if monto < 0 else ''}" if monto else None
    return {"id": fila["id"], "nombre": fila["nombre"], "valor": texto}


def _filas(estado: dict, id: str) -> list[dict]:
    if id != "cartera" or not estado["cartera"]:
        return estado[TABLA_DE_ID.get(id, id)]
    saldo = saldo_cartera(estado["transacciones"], estado["cartera"])
    return [{"id": 1, "nombre": DETALLE_CARTERA, "saldo": saldo}]


def armar_intro(estado: dict) -> dict:
    pasos = []
    for n, (id, etiqueta, titulo, texto, boton, campo) in enumerate(PASOS, start=1):
        items = [_item(fila, campo) for fila in _filas(estado, id)]
        pasos.append({
            "id": id,
            "etiqueta": etiqueta,
            "contador": f"Paso {n} de {len(PASOS)}",
            "titulo": titulo,
            "texto": texto,
            "boton": boton,
            "hecho": bool(items),
            "boton_avance": TEXTOS_INTRO["siguiente"] if items else TEXTOS_INTRO["saltar"],
            "items": items,
        })
    return {**TEXTOS_INTRO, "pasos": pasos}
