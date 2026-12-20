from ..calculos.base.formato import porcentaje_texto
from .etiquetas import etiqueta_de

def _numero(n: float) -> str:
    return porcentaje_texto(n, 0 if float(n).is_integer() else 2)


MENSAJES = {
    "missing": lambda e: "Este valor es requerido",
    "greater_than": lambda e: f"Debe ser mayor que {_numero(e['ctx']['gt'])}",
    "greater_than_equal": lambda e: f"Debe ser mayor o igual que {_numero(e['ctx']['ge'])}",
    "less_than": lambda e: f"Debe ser menor que {_numero(e['ctx']['lt'])}",
    "less_than_equal": lambda e: f"Debe ser menor o igual que {_numero(e['ctx']['le'])}",
    "string_too_long": lambda e: f"Es demasiado largo (máximo {e['ctx']['max_length']} caracteres)",
    "string_too_short": lambda e: "No puede estar vacío"
    if e["ctx"]["min_length"] == 1
    else f"Es demasiado corto (mínimo {e['ctx']['min_length']} caracteres)",
    "string_pattern_mismatch": lambda e: "Formato inválido",
    "literal_error": lambda e: "Opción inválida",
    "enum": lambda e: "Opción inválida",
    "finite_number": lambda e: "Debe ser un número finito",
    "float_parsing": lambda e: "Debe ser un número",
    "float_type": lambda e: "Debe ser un número",
    "int_type": lambda e: "Debe ser un número entero",
    "int_from_float": lambda e: "Debe ser un número entero",
    "bool_type": lambda e: "Debe ser verdadero o falso",
    "list_type": lambda e: "Debe ser una lista",
    "dict_type": lambda e: "Debe ser un objeto",
    "model_type": lambda e: "Debe ser un objeto",
    "model_attributes_type": lambda e: "Debe ser un objeto",
    "decimal_type": lambda e: "Debe ser un número",
    "decimal_parsing": lambda e: "Debe ser un número",
    "extra_forbidden": lambda e: "Campo no permitido",
    "too_short": lambda e: f"Debe tener al menos {e['ctx']['min_length']} elementos",
    "too_long": lambda e: f"Debe tener como máximo {e['ctx']['max_length']} elementos",
    "int_parsing": lambda e: "Debe ser un número entero",
    "bool_parsing": lambda e: "Debe ser verdadero o falso",
    "string_type": lambda e: "Debe ser texto",
    "json_invalid": lambda e: "El cuerpo de la solicitud no es un JSON válido",
}
PREFIJO_VALOR = "Value error, "
TIPOS_CON_MENSAJE_PROPIO = frozenset({"value_error"})
MENSAJE_GENERICO = "Valor inválido"


def mensaje_en_espanol(error: dict) -> str:
    traductor = MENSAJES.get(error["type"])
    if traductor:
        return traductor(error)
    if error["type"] in TIPOS_CON_MENSAJE_PROPIO:
        return error["msg"].removeprefix(PREFIJO_VALOR)
    return MENSAJE_GENERICO


def mensaje_con_campo(error: dict, metodo: str, ruta: str, cuerpo=None) -> str:
    mensaje = mensaje_en_espanol(error)
    campos = [parte for parte in error["loc"][1:] if isinstance(parte, str)]
    etiqueta = etiqueta_de(campos[-1], metodo, ruta, cuerpo) if campos else None
    return f"{etiqueta}: {mensaje}" if etiqueta else mensaje

SUSCRIPCION_NO_ENCONTRADA = "Suscripción no encontrada"
SESION_NO_ENCONTRADA = "Sesión no encontrada"
SESION_ACTUAL_NO_SE_REVOCA = "La sesión actual se cierra con Cerrar sesión"
PASSKEY_NO_ENCONTRADA = "Passkey no encontrado"
PASSKEY_YA_REGISTRADA = "Passkey ya registrado"
PASSKEYS_LIMITE = "Límite de passkeys alcanzado"
REGISTRO_PASSKEY_INVALIDO = "Registro inválido"
OPERACION_NO_DISPONIBLE = "Esa operación no está entre tus próximas operaciones"
SUSCRIPCIONES_LLENAS = "Llegaste al máximo de {tope} dispositivos con avisos: quita uno en Ajustes e inténtalo de nuevo"
