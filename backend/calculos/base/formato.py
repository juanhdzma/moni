from ..catalogo.constantes import SIMBOLO
from .numeros import redondear_js



def _miles(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def cop(n: float) -> str:
    redondeado = redondear_js(abs(n))
    return ("−" if n < 0 and redondeado else "") + SIMBOLO + _miles(redondeado)


def porcentaje_texto(n: float, decimales: int = 1) -> str:
    return f"{n or 0:,.{decimales}f}".translate({ord(","): ".", ord("."): ","})


def tono_de_valor(valor: float) -> str:
    return "positivo" if valor > 0 else "negativo" if valor < 0 else "neutro"


def signo_de(valor: float) -> str:
    return "+" if valor > 0 else "−" if valor < 0 else ""


def con_variacion(datos: dict, *campos: str) -> dict:
    return {
        **datos,
        **{f"{c}_tono": tono_de_valor(datos[c]) for c in campos},
        **{f"{c}_signo": signo_de(datos[c]) for c in campos},
    }


def texto_ganancia(ganancia: float, pct: float, veredicto: bool = True) -> str:
    monto, porcentaje = cop(abs(ganancia)), porcentaje_texto(abs(pct))
    if veredicto:
        return f"{monto} ({porcentaje}%) {'ganado' if ganancia >= 0 else 'perdido'}"
    return f"{signo_de(ganancia)}{monto} ({signo_de(pct)}{porcentaje}%)"


def texto_neto_cero(neto: float) -> str | None:
    return None if neto else "Quedas a mano"


def pct_barra(valor: float, maximo: float, minimo: float = 2) -> float:
    if maximo <= 0:
        return 0
    return max(abs(valor) / maximo * 100, minimo if valor else 0)


def plural(n: int, singular: str, plural_: str) -> str:
    return f"{n} {singular if n == 1 else plural_}"


def frase(*partes: str | tuple[str, str]) -> dict:
    items = [{"texto": p, "tono": None} if isinstance(p, str) else {"texto": p[0], "tono": p[1]} for p in partes]
    return {"partes": items}


def frase_flujo(verbo_entra, verbo_sale, ingresos, gastos, sufijo=""):
    partes = []
    if ingresos:
        partes += [f"{verbo_entra} ", (cop(ingresos), "positivo")]
    if gastos:
        partes += [f"{' · ' if partes else ''}{verbo_sale} ", (cop(gastos), "fuerte"), sufijo]
    return frase(*[p for p in partes if p])


OPACIDADES_SEGMENTO = (1, 0.65, 0.45, 0.3, 0.2)


def top_segmentos(items, n=4):
    orden = sorted((s for s in items if s["valor"] > 0), key=lambda s: -s["valor"])
    if len(orden) > n + 1:
        otros = sum(s["valor"] for s in orden[n:])
        orden = orden[:n] + [{"key": "__otros", "label": "Otros", "valor": otros}]
    return [{**s, "opacidad": OPACIDADES_SEGMENTO[min(i, len(OPACIDADES_SEGMENTO) - 1)]} for i, s in enumerate(orden)]
