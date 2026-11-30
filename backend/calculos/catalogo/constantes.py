SALDO_MINIMO = 1
DIAS_DESACTUALIZADO = 30
_MESES_DESACTUALIZADO = DIAS_DESACTUALIZADO // 30
TEXTO_DESACTUALIZADO = (
    f"Valor sin actualizar hace más de {_MESES_DESACTUALIZADO} {'mes' if _MESES_DESACTUALIZADO == 1 else 'meses'}"
)
HORA_AVISO = 8
DIAS_AVISO = 1

TIPOS_TX = [
    {"value": "ingreso", "label": "Ingreso", "editable": True, "permite_tarjeta": False},
    {"value": "gasto", "label": "Gasto", "editable": True, "permite_tarjeta": True},
    {"value": "transfer", "label": "Auto", "editable": False, "permite_tarjeta": False},
]
TIPOS_INVERSION = [
    {"value": "fija", "label": "Fija", "tono": "ingreso", "campos": ["tasa", "pago"]},
    {"value": "variable", "label": "Variable", "tono": "gasto", "campos": []},
]
PAGOS_INVERSION = [
    {"value": "mensual", "label": "Mensual", "tono": "ingreso", "requiere_dia": True},
    {"value": "vencimiento", "label": "Al vencimiento", "requiere_dia": False},
]
TIPOS_TASA = [{"value": "ea", "label": "EA"}, {"value": "mv", "label": "MV"}]
CLASES_PASIVO = [
    {"value": "prestamo", "label": "Préstamo", "es_tarjeta": False},
    {"value": "tarjeta", "label": "Tarjeta", "es_tarjeta": True},
]
FRANQUICIAS = [
    {"value": "Visa", "label": "Visa", "icono": "visa"},
    {"value": "Mastercard", "label": "Mastercard", "icono": "mastercard"},
    {"value": "Amex", "label": "Amex", "icono": "americanexpress"},
    {"value": "Otra", "label": "Otra", "icono": "otra"},
    {"value": "", "label": "Ninguna"},
]
ICONOS_METODO = {
    **{f["value"]: f"/assets/franquicias/{f['icono']}.svg" for f in FRANQUICIAS if f["value"]},
    "efectivo": "/assets/icons/efectivo.svg",
}


def icono_url(clave: str | None) -> str:
    return ICONOS_METODO.get(clave, ICONOS_METODO["Otra"])


MODOS_PAGO = [
    {"value": "cuota", "label": "Pagar cuota", "placeholder_notas": "Ej. Cuota #14"},
    {"value": "abono", "label": "Abonar", "placeholder_notas": "Ej. Abono extraordinario"},
    {"value": "liquidar", "label": "Liquidar", "placeholder_notas": "Liquidar el pasivo"},
]
MODOS_SOLO_PRESTAMO = ("cuota",)
TIPOS_RETIRO = [
    {"value": "total", "label": "Total", "tono": "ingreso", "pide_saldo_queda": False, "prellena_monto": True},
    {"value": "parcial", "label": "Parcial", "pide_saldo_queda": True, "prellena_monto": False},
]
DESTINOS_RENDIMIENTO = [
    {
        "value": "cuenta",
        "label": "Me lo pagan",
        "tono": "ingreso",
        "hint": "Entra como ingreso a tu cartera. El valor de la inversión no cambia.",
        "capitaliza": False,
    },
    {
        "value": "capitaliza",
        "label": "Capitaliza",
        "hint": "Sube el valor de la inversión. No entra plata a tu cartera.",
        "capitaliza": True,
    },
]
MONEDAS = [
    {"value": "$", "label": "Peso colombiano ($)"},
    {"value": "US$", "label": "Dólar (US$)"},
    {"value": "€", "label": "Euro (€)"},
    {"value": "MX$", "label": "Peso mexicano (MX$)"},
    {"value": "£", "label": "Libra esterlina (£)"},
]
SERIES_EVOLUCION = [
    {"value": "patrimonio", "label": "Patrimonio", "tono": "cartera"},
    {"value": "inversiones", "label": "Inversiones", "tono": "inversiones"},
]
ETIQUETAS_TIPO_CATEGORIA = [
    {"value": "ingreso", "label": "Ingresos", "tono": "ingreso"},
    {"value": "gasto", "label": "Gastos", "tono": "gasto"},
    {"value": "transfer", "label": "Transferencias", "tono": "transfer"},
]


DEFAULTS_FORMULARIOS = {
    "frecuencia_recurrente": "mensual",
    "tipo_inversion": "fija",
    "pago_inversion": "vencimiento",
    "tipo_tasa": "ea",
    "clase_pasivo": "prestamo",
    "franquicia": "Visa",
    "tipo_retiro": "total",
    "tipo_tx": "gasto",
    "periodo_gastos": "1M",
    "periodo_evolucion": "6M",
    "serie_evolucion": "patrimonio",
    "orden_tx": {"col": "fecha", "dir": -1},
}

NOMBRE_LARGO_MAX = 40
DESCRIPCION_LARGO_MAX = 120
NOTAS_LARGO_MAX = 200
DIA_PAGO_MAX = 31
CLAVE_LARGO_MAX = 256
MONTO_MAX = 1e12
TASA_MAX = 1000.0
LIMITES = {
    "nombre": NOMBRE_LARGO_MAX,
    "descripcion": DESCRIPCION_LARGO_MAX,
    "notas": NOTAS_LARGO_MAX,
    "dia_pago_max": DIA_PAGO_MAX,
    "clave": CLAVE_LARGO_MAX,
    "monto_max": MONTO_MAX,
    "tasa_max": TASA_MAX,
}

PALABRA_TRUNCATE = "BORRAR"
TEXTO_VENTANA_AVISO = "hoy o mañana" if DIAS_AVISO == 1 else f"en los próximos {DIAS_AVISO} días"


def frase_aviso_diario(hora: str) -> str:
    return f"Aviso diario a las {hora} de las cuotas, rendimientos y recurrentes que vencen {TEXTO_VENTANA_AVISO}."


def clase_pasivo_de(es_tarjeta) -> str:
    return "tarjeta" if es_tarjeta else "prestamo"


def valores(opciones: list[dict]) -> tuple:
    return tuple(o["value"] for o in opciones)


TIPOS_TX_EDITABLES = valores([o for o in TIPOS_TX if o["editable"]])


CATEGORIA_LARGO_MAX = 25

CATEGORIAS_SISTEMA = {
    "ingreso": {
        "credito_recibido": "Crédito recibido",
        "avance_tarjeta": "Avance de tarjeta",
        "intereses": "Intereses",
        "dividendos": "Dividendos",
        "venta_activos": "Venta activos",
    },
    "gasto": {
        "inversion": "Inversión",
        "compra_activos": "Compra activos",
    },
    "transfer": {
        "pago_pasivo": "Pago pasivo",
    },
}


def tiene_saldo(pasivo):
    return pasivo["saldo_actual"] >= SALDO_MINIMO
