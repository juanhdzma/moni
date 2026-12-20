from ..base.errores import ErrorDeDominio
from ..base.numeros import redondear_js
from ..catalogo.constantes import TASA_MAX
from ..base.formato import porcentaje_texto
from .finanzas import convertir_tasa, ea_a_mv


def normalizar_tasa(datos: dict) -> dict:
    # unica regla de tasa_tipo (pasivos e inversiones): los formularios siempre lo envian ("ea" por defecto)
    # y solo importa si hay tasa; "mv" se convierte a EA aqui y nunca se guarda
    tipo = datos.pop("tasa_tipo", None)
    if datos.get("tasa_ea"):
        ea = convertir_tasa(datos["tasa_ea"], tipo)
        if ea > TASA_MAX:
            raise ErrorDeDominio(f"La tasa efectiva anual no puede superar {TASA_MAX:.0f}%", 422)
        datos["tasa_ea"] = redondear_js(ea * 100) / 100
    return datos


def equivalencia_tasa(valor: float, tipo: str) -> dict:
    if valor <= 0:
        return {"texto": None}
    equivalente = (
        f"{porcentaje_texto(ea_a_mv(valor), 2)}% MV" if tipo == "ea" else f"{porcentaje_texto(convertir_tasa(valor, tipo), 2)}% EA"
    )
    return {"texto": f"Equivale a {equivalente}"}
