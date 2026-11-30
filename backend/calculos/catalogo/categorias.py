from .constantes import CATEGORIA_LARGO_MAX, CATEGORIAS_INTERNAS, CATEGORIAS_SISTEMA
from ..base.errores import ErrorDeDominio

TIPOS = tuple(CATEGORIAS_SISTEMA)
NOMBRES_SISTEMA = frozenset(n for nombres in CATEGORIAS_SISTEMA.values() for n in nombres.values())


class CategoriaDuplicada(ErrorDeDominio):
    status = 409


class CategoriaInvalida(ErrorDeDominio):
    status = 422


def es_categoria_sistema(tipo, nombre):
    return nombre in CATEGORIAS_SISTEMA.get(tipo, {}).values()


def categorias_con_custom(custom_rows):
    cats = {
        tipo: [{"nombre": n, "sistema": True} for n in nombres.values()]
        for tipo, nombres in CATEGORIAS_SISTEMA.items()
    }
    for row in custom_rows:
        tipo, nombre = row["tipo"], row["nombre"]
        if tipo in cats and not any(c["nombre"] == nombre for c in cats[tipo]):
            cats[tipo].append({
                "nombre": nombre,
                "sistema": False,
                "aria_eliminar": f"Eliminar {nombre}",
                "confirmar_eliminar": f"¿Eliminar la categoría «{nombre}»?",
            })
    return cats


def categorias_manuales(categorias, tipo) -> list[str]:
    elegibles = [c for c in categorias[tipo] if c["nombre"] not in CATEGORIAS_INTERNAS]
    return [c["nombre"] for c in sorted(elegibles, key=lambda c: c["sistema"])]


def validar_borrado(tipo, nombre):
    if es_categoria_sistema(tipo, nombre):
        raise ErrorDeDominio("Las categorías de sistema no se pueden borrar", 409)


def validar_categoria(tipo, nombre, existentes):
    if tipo not in TIPOS:
        raise CategoriaInvalida("Tipo inválido")
    limpio = (nombre or "").strip()
    if not limpio:
        raise CategoriaInvalida("Nombre vacío")
    if len(limpio) > CATEGORIA_LARGO_MAX:
        raise CategoriaInvalida(f"Nombre demasiado largo (máximo {CATEGORIA_LARGO_MAX} caracteres)")
    if limpio in NOMBRES_SISTEMA or limpio in existentes:
        raise CategoriaDuplicada("Categoría repetida")
    return limpio
