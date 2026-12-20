from ..calculos import operaciones
from ..calculos.base.errores import ErrorDeDominio
from ..calculos.operaciones.proximas import FUENTES_OPS, parse_clave, sin_ocultas, texto_op_oculta
from ..seguridad import tiempo
from .estado import columnas, filas
from .sql import iniciar_escritura, iniciar_lectura


def ocultar_op(conn, clave):
    if not clave:
        return
    tipo, fuente_id, fecha = parse_clave(clave)
    conn.execute(
        "INSERT OR IGNORE INTO ops_ocultas (clave, tipo, fuente_id, fecha, creada_en) VALUES (?, ?, ?, ?, ?)",
        (clave, tipo, fuente_id, fecha, tiempo.iso(tiempo.ahora())),
    )


def borrar_oculta(conn, clave):
    if conn.execute("DELETE FROM ops_ocultas WHERE clave = ?", (clave,)).rowcount == 0:
        raise ErrorDeDominio("Operación oculta no encontrada", 404)


def borrar_ocultas(conn):
    conn.execute("DELETE FROM ops_ocultas")


def candidatas(conn, hoy):
    iniciar_lectura(conn)
    return operaciones.calcular_proximas_operaciones(
        filas(conn, "pasivos"), filas(conn, "inversiones"), filas(conn, "recurrentes"), hoy,
        filas(conn, "por_cobrar"),
    )


def candidatas_visibles(conn, hoy):
    return sin_ocultas(candidatas(conn, hoy), claves_ocultas(conn))


def claves_ocultas(conn) -> set[str]:
    return {r["clave"] for r in conn.execute("SELECT clave FROM ops_ocultas")}


def podar_ocultas(conn, hoy):
    iniciar_escritura(conn)
    vigentes = list(operaciones.claves_vigentes(candidatas(conn, hoy)))
    if not vigentes:
        borrar_ocultas(conn)
        return
    conn.execute(f"DELETE FROM ops_ocultas WHERE clave NOT IN ({', '.join('?' * len(vigentes))})", vigentes)


def ocultas_con_etiqueta(conn) -> list[dict]:
    iniciar_lectura(conn)
    nombres = {
        tipo: {r["id"]: r["nombre"] for r in columnas(conn, tabla, ("id", "nombre"))}
        for tipo, tabla in FUENTES_OPS.items()
    }
    ocultas = conn.execute("SELECT clave, tipo, fuente_id, fecha FROM ops_ocultas ORDER BY creada_en, clave")
    items = []
    for r in ocultas:
        nombre = nombres[r["tipo"]].get(r["fuente_id"])
        items.append({"clave": r["clave"], "texto": texto_op_oculta(r["tipo"], nombre, r["fecha"])})
    return items
