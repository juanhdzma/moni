from ..calculos import operaciones
from ..calculos.base.errores import ErrorDeDominio
from ..calculos.operaciones import listados
from ..calculos.catalogo.categorias import categorias_con_custom
from .sql import get_row, iniciar_lectura


def columnas(conn, table, cols):
    vivas = " WHERE eliminado = 0" if table == "pasivos" else ""
    return [dict(r) for r in conn.execute(f"SELECT {', '.join(cols)} FROM {table}{vivas} ORDER BY id")]


def filas(conn, table):
    return columnas(conn, table, ("*",))


def categorias(conn):
    return categorias_con_custom(conn.execute("SELECT tipo, nombre FROM categorias ORDER BY rowid"))


def nombres_categorias(conn, tipo):
    return {r["nombre"] for r in conn.execute("SELECT nombre FROM categorias WHERE tipo = ?", (tipo,))}


def agregar_categoria(conn, tipo, nombre):
    conn.execute("INSERT INTO categorias (tipo, nombre) VALUES (?, ?)", (tipo, nombre))


def borrar_categoria(conn, tipo, nombre):
    if conn.execute("DELETE FROM categorias WHERE tipo = ? AND nombre = ?", (tipo, nombre)).rowcount == 0:
        raise ErrorDeDominio("Categoría no encontrada", 404)


DERIVADORES = {
    "transacciones": lambda t, _, por_id: listados.derivar_tx(t, por_id),
    "pasivos": lambda d, *_: operaciones.derivar_pasivo(d),
    "inversiones": lambda i, hoy, _: operaciones.derivar_inversion(i, hoy),
    "activos": lambda a, hoy, _: operaciones.derivar_activo(a, hoy),
    "recurrentes": lambda r, hoy, _: operaciones.derivar_recurrente(r, hoy),
    "por_cobrar": lambda c, hoy, _: operaciones.derivar_cobrar(c, hoy),
    "cartera": lambda c, *_: c,
}


def _pasivos_por_id(conn):
    return {d["id"]: dict(d) for d in conn.execute("SELECT * FROM pasivos")}


def _derivar(conn, nombre, hoy, por_id):
    derivar = DERIVADORES[nombre]
    return [derivar(fila, hoy, por_id) for fila in filas(conn, nombre)]


def cargar_estado(conn, hoy, nombres=tuple(DERIVADORES)):
    iniciar_lectura(conn)
    por_id = _pasivos_por_id(conn) if "transacciones" in nombres else None
    return {nombre: _derivar(conn, nombre, hoy, por_id) for nombre in nombres}


def coleccion(conn, nombre, hoy):
    iniciar_lectura(conn)
    por_id = _pasivos_por_id(conn) if nombre == "transacciones" else None
    return _derivar(conn, nombre, hoy, por_id)


def detalle(conn, nombre, row_id, hoy):
    iniciar_lectura(conn)
    por_id = _pasivos_por_id(conn) if nombre == "transacciones" else None
    return DERIVADORES[nombre](get_row(conn, nombre, row_id), hoy, por_id)


def mostrar_intro(conn) -> bool:
    return bool(conn.execute("SELECT abierta FROM intro").fetchone()["abierta"])


def guardar_intro(conn, abierta: bool) -> None:
    conn.execute("INSERT OR REPLACE INTO intro (id, abierta) VALUES (1, ?)", (int(abierta),))
