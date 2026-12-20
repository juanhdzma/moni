from ..calculos.catalogo.constantes import PALABRA_TRUNCATE
from .db import TABLAS, sembrar_categorias
from .estado import guardar_intro

ETIQUETAS_TABLAS = {
    "pasivos": "pasivos",
    "inversiones": "inversiones",
    "activos": "bienes",
    "recurrentes": "recurrentes",
    "por_cobrar": "préstamos por cobrar",
    "transacciones": "transacciones",
    "cartera": "saldos de cartera",
    "categorias": "categorías",
    "ops_ocultas": "operaciones ocultas",
}


def textos_peligro() -> dict:
    entidades = [ETIQUETAS_TABLAS[tabla] for tabla in TABLAS]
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
    for tabla in TABLAS:
        conn.execute(f"DELETE FROM {tabla}")
        conn.execute("DELETE FROM sqlite_sequence WHERE name = ?", (tabla,))
    sembrar_categorias(conn)
