from ..calculos.catalogo.constantes import PALABRA_TRUNCATE
from .db import SEMBRAR_CATEGORIAS
from .intro import guardar_intro

TABLAS = (
    ("pasivos", "pasivos"),
    ("inversiones", "inversiones"),
    ("activos", "bienes"),
    ("recurrentes", "recurrentes"),
    ("por_cobrar", "préstamos por cobrar"),
    ("transacciones", "transacciones"),
    ("cartera", "saldos de cartera"),
    ("categorias", "categorías"),
    ("ops_ocultas", "operaciones ocultas"),
)


def textos_peligro() -> dict:
    entidades = [nombre for _tabla, nombre in TABLAS]
    aviso = (
        f"Esto borra permanentemente: {', '.join(entidades[:-1])} y {entidades[-1]}. "
        "Se conservan las suscripciones push."
    )
    return {
        "nota": f"{aviso} No se puede deshacer.",
        "descripcion_confirmar": f"{aviso} Esta acción no se puede deshacer.",
        "label_palabra": f"Escribe {PALABRA_TRUNCATE} para confirmar",
        "error_palabra": f"Escribe {PALABRA_TRUNCATE} (en mayúsculas) para confirmar",
    }


def vaciar_tablas(conn) -> None:
    guardar_intro(conn, True)
    for tabla, _nombre in TABLAS:
        conn.execute(f"DELETE FROM {tabla}")
        conn.execute("DELETE FROM sqlite_sequence WHERE name = ?", (tabla,))
    for sentencia in SEMBRAR_CATEGORIAS:
        conn.execute(sentencia)
