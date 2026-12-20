from ..calculos.operaciones.resumenes import LABEL_SALDO_CARTERA

# el 422 nombra cada campo como el label del formulario que lo envía (web/src/lib/textos.ts y sus forms)
ETIQUETAS = {
    "abierta": "Inicio", "activo": "Activo", "auth": "Clave de autenticación", "body": "Cuerpo",
    "capitaliza": "¿Dónde queda el rendimiento?", "cat": "Categoría", "categoria": "Categoría",
    "clase_pasivo": "Tipo de pasivo", "clave": "Clave", "col": "Columna",
    "crear_tx": "Registrar como nuevo en transacciones", "cuota_mensual": "Cuota mensual", "cupo": "Cupo",
    "descripcion": "Descripción", "dia_cuota": "Día de pago", "dia_pago": "Día del mes que paga", "dir": "Dirección",
    "disponible_nuevo": "Cupo disponible después del adelanto", "endpoint": "Dirección de notificaciones",
    "expirationTime": "Vencimiento", "fecha": "Fecha", "fecha_adquisicion": "Fecha de adquisición",
    "fecha_cobro": "Fecha de cobro", "fecha_inicio": "Fecha inicio", "franquicia": "Franquicia",
    "frecuencia": "Frecuencia", "keys": "Claves", "limite": "Cantidad a mostrar", "mes": "Mes", "modo": "Modo de pago",
    "monto": "Monto", "monto_inicial": "Monto inicial", "monto_invertido": "Monto invertido",
    "monto_prestado": "Monto prestado", "nombre": "Nombre", "notas": "Notas",
    "nuevo_saldo": "Saldo capital después del pago", "nuevo_valor": "Nuevo valor", "op_clave": "Operación pendiente",
    "p256dh": "Clave de cifrado", "pago": "Pago de rendimientos", "passkey_id": "Passkey", "periodo": "Periodo",
    "precio": "Precio de venta", "registrar_tx": "Registrar en transacciones", "row_id": "Registro", "saldo": "Saldo",
    "saldo_actual": "Saldo actual", "saldo_queda": "Saldo que queda en el fondo", "serie": "Serie",
    "sesion_id": "Sesión", "sub_id": "Dispositivo", "tag": "Etiqueta", "tarjeta_id": "Pagado con", "tasa_ea": "Tasa",
    "tasa_tipo": "Tipo de tasa", "tipo": "Tipo", "title": "Título", "total_pagado": "Monto total pagado",
    "tx_id": "Movimiento", "url": "Ruta", "valor": "Valor", "valor_actual": "Valor actual",
    "valor_inicial": "Valor inicial",
}

# por formulario ("ruta sin ids" o "ruta:variante") cuando su label difiere del general
ETIQUETAS_DE_FORMULARIO = {
    "activo:alta": {"valor_inicial": "Precio de compra"},
    "activo/valor": {"fecha": "Fecha de valoración"},
    "activo/venta": {"fecha": "Fecha de venta"},
    "auth/passkey/registro/verificar": {"nombre": "Nombre del dispositivo"},
    "cartera": {"saldo": LABEL_SALDO_CARTERA},
    "cobrar": {"fecha": "Fecha del préstamo", "saldo_actual": "Lo que te deben hoy"},
    "cobrar/cobro": {"monto": "Monto que te pagan"},
    "cobrar/prestar": {"monto": "Monto que prestas"},
    "inv": {"tasa_ea": "Tasa de rendimiento"},
    "inv/aporte": {"monto": "Monto que agregas", "nuevo_valor": "Nuevo valor del fondo después del aporte"},
    "inv/rendimiento": {"monto": "Monto recibido"},
    "inv/retiro": {"monto": "Monto que retiras", "tipo": "Tipo de retiro"},
    "inv/retiro:total": {"monto": "Monto que recibes"},
    "inv/valor": {"fecha": "Fecha de valoración", "nuevo_valor": "Nuevo valor total"},
    "pasivo:alta": {"monto_inicial": "Monto del crédito"},
    "pasivo:tarjeta": {"saldo_actual": "Pasivo actual"},
    "pasivo/adelanto": {
        "monto": "Monto del adelanto", "nuevo_saldo": "Saldo en la tarjeta después del adelanto",
        "registrar_tx": "Registrar como ingreso",
    },
    "pasivo/pago": {"fecha": "Fecha del pago"},
}


def _formularios(metodo: str, ruta: str, cuerpo) -> list[str]:
    base = "/".join(s for s in ruta.split("/")[2:] if s != "preview" and not s.isdigit())
    datos = cuerpo if isinstance(cuerpo, dict) else {}
    variantes = [v for v in (datos.get("clase_pasivo"), datos.get("tipo")) if isinstance(v, str)]
    if metodo == "POST":
        variantes.append("alta")
    return [*(f"{base}:{v}" for v in variantes), base]


def etiqueta_de(campo: str, metodo: str, ruta: str, cuerpo=None) -> str | None:
    for formulario in _formularios(metodo, ruta, cuerpo):
        if propia := ETIQUETAS_DE_FORMULARIO.get(formulario, {}).get(campo):
            return propia
    return ETIQUETAS.get(campo)
