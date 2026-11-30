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


def texto_truncate() -> str:
    entidades = [nombre for _tabla, nombre in TABLAS]
    return (
        f"Esto borra permanentemente: {', '.join(entidades[:-1])} y {entidades[-1]}. "
        "Se conservan las suscripciones push."
    )


def vaciar_tablas(conn) -> None:
    guardar_intro(conn, True)
    for tabla, _nombre in TABLAS:
        conn.execute(f"DELETE FROM {tabla}")
        conn.execute("DELETE FROM sqlite_sequence WHERE name = ?", (tabla,))
    for sentencia in SEMBRAR_CATEGORIAS:
        conn.execute(sentencia)
