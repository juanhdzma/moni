from ..base.formato import cop

TEXTOS_INTRO = {
    "titulo": "Empecemos con lo que ya tenés",
    "texto": "Nada de esto crea movimientos. Podés saltar lo que no aplique.",
    "atras": "Atrás",
    "saltar": "Saltar",
    "siguiente": "Siguiente",
    "terminar": "Terminar",
    "cerrar": "Cerrar intro",
}

PASOS = (
    ("pasivos", "Deudas", "¿Tenés deudas?", "Créditos y tarjetas. Cargá cada una con su saldo de hoy.", "Agregar deuda", "saldo_actual"),
    ("inversiones", "Inversiones", "¿Tenés inversiones?", "CDT, fondos o préstamos con interés. Cargá cada una con su valor de hoy.", "Agregar inversión", "valor_actual"),
    ("por_cobrar", "Me deben", "¿Te deben plata?", "Préstamos sin interés que hiciste, con lo que falta por cobrar.", "Agregar préstamo", "saldo_actual"),
    ("activos", "Posesiones", "¿Tenés posesiones?", "Vehículo, vivienda u otros bienes, con su valor de hoy.", "Agregar bien", "valor_actual"),
    ("recurrentes", "Recurrentes", "¿Qué se repite cada mes?", "Salario, arriendo y suscripciones.", "Agregar recurrente", "monto"),
)


def _item(fila: dict, campo: str, simbolo: str) -> dict:
    return {"id": fila["id"], "nombre": fila["nombre"], "valor": cop(fila[campo], simbolo) if fila[campo] else None}


def armar_intro(estado: dict, simbolo: str = "$") -> dict:
    pasos = [
        {
            "id": id,
            "etiqueta": etiqueta,
            "contador": f"Paso {n} de {len(PASOS)}",
            "titulo": titulo,
            "texto": texto,
            "boton": boton,
            "items": [_item(fila, campo, simbolo) for fila in estado[id]],
        }
        for n, (id, etiqueta, titulo, texto, boton, campo) in enumerate(PASOS, start=1)
    ]
    return {**TEXTOS_INTRO, "pasos": pasos}
