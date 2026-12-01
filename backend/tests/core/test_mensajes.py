from typing import get_args

import pytest
from pydantic_core.core_schema import ErrorType

from backend.core.mensajes import MENSAJE_GENERICO, MENSAJES, mensaje_en_espanol

CON_MENSAJE_PROPIO = {"value_error"}
CTX = {"gt": 1, "ge": 2, "lt": 3.5, "le": 4, "min_length": 5, "max_length": 6}
TEXTOS = {
    "missing": "Este valor es requerido",
    "greater_than": "Debe ser mayor que 1",
    "greater_than_equal": "Debe ser mayor o igual que 2",
    "less_than": "Debe ser menor que 3,50",
    "less_than_equal": "Debe ser menor o igual que 4",
    "string_too_long": "Es demasiado largo (máximo 6 caracteres)",
    "string_too_short": "Es demasiado corto (mínimo 5 caracteres)",
    "string_pattern_mismatch": "Formato inválido",
    "literal_error": "Opción inválida",
    "enum": "Opción inválida",
    "finite_number": "Debe ser un número finito",
    "float_parsing": "Debe ser un número",
    "float_type": "Debe ser un número",
    "int_type": "Debe ser un número entero",
    "int_from_float": "Debe ser un número entero",
    "bool_type": "Debe ser verdadero o falso",
    "list_type": "Debe ser una lista",
    "dict_type": "Debe ser un objeto",
    "model_type": "Debe ser un objeto",
    "model_attributes_type": "Debe ser un objeto",
    "decimal_type": "Debe ser un número",
    "decimal_parsing": "Debe ser un número",
    "extra_forbidden": "Campo no permitido",
    "too_short": "Debe tener al menos 5 elementos",
    "too_long": "Debe tener como máximo 6 elementos",
    "int_parsing": "Debe ser un número entero",
    "bool_parsing": "Debe ser verdadero o falso",
    "string_type": "Debe ser texto",
    "json_invalid": "El cuerpo de la solicitud no es un JSON válido",
}


@pytest.mark.parametrize("tipo", [t for t in get_args(ErrorType) if t not in MENSAJES and t not in CON_MENSAJE_PROPIO])
def test_tipo_sin_traduccion_cae_en_generico_en_espanol(tipo):
    assert mensaje_en_espanol({"type": tipo, "msg": "Input should be english", "ctx": {}}) == "Valor inválido"
    assert MENSAJE_GENERICO == "Valor inválido"


def test_cada_traduccion_tiene_su_texto_fijado():
    assert set(TEXTOS) == set(MENSAJES)


@pytest.mark.parametrize("tipo, texto", TEXTOS.items())
def test_texto_de_cada_tipo(tipo, texto):
    assert mensaje_en_espanol({"type": tipo, "msg": "english", "ctx": CTX}) == texto


def test_texto_demasiado_corto_con_minimo_uno_es_vacio():
    error = {"type": "string_too_short", "msg": "english", "ctx": {"min_length": 1}}
    assert mensaje_en_espanol(error) == "No puede estar vacío"


def test_value_error_conserva_el_mensaje_del_validador_sin_prefijo():
    assert mensaje_en_espanol({"type": "value_error", "msg": "Value error, Saldo requerido"}) == "Saldo requerido"
