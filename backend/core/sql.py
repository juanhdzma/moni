from ..calculos.base.errores import ErrorDeDominio
from ..calculos.base.numeros import pesos

TX_COLS = ["fecha", "tipo", "categoria", "descripcion", "monto", "notas", "tarjeta_id"]
PASIVO_COLS = [
    "nombre", "monto_inicial", "saldo_actual", "tasa_ea", "cuota_mensual", "fecha_inicio", "proxima_cuota", "dia_cuota",
    "es_tarjeta", "cupo", "franquicia",
]
INV_COLS = ["nombre", "tipo", "monto_invertido", "valor_actual", "tasa_ea", "fecha_inicio", "pago", "dia_pago", "valor_actualizado_en"]
ACTIVO_COLS = ["nombre", "valor_inicial", "valor_actual", "fecha_adquisicion", "valor_actualizado_en"]
REC_COLS = ["nombre", "tipo", "monto", "frecuencia", "activo", "fecha_inicio", "notas"]

COBRAR_COLS = ["nombre", "monto_prestado", "saldo_actual", "fecha", "fecha_cobro", "notas"]

ENTIDADES = {
    "transacciones": "Movimiento",
    "pasivos": "Pasivo",
    "inversiones": "Inversión",
    "activos": "Bien",
    "recurrentes": "Recurrente",
    "por_cobrar": "Préstamo por cobrar",
}


def _no_encontrado(table, row_id):
    return ErrorDeDominio(f"{ENTIDADES.get(table, 'Registro')} {row_id} no encontrado", 404)


def insert_row(conn, table, cols, values):
    col_list = ", ".join(cols)
    placeholders = ", ".join("?" * len(cols))
    cur = conn.execute(
        f"INSERT INTO {table} ({col_list}) VALUES ({placeholders})",
        [values.get(c) for c in cols],
    )
    return cur.lastrowid


def insert_tx(conn, **campos):
    return insert_row(conn, "transacciones", [*TX_COLS, "costo"], {"costo": 0, **campos})


def update_row(conn, table, cols, row_id, values):
    set_clause = ", ".join(f"{c} = ?" for c in cols)
    cur = conn.execute(
        f"UPDATE {table} SET {set_clause} WHERE id = ?",
        [values.get(c) for c in cols] + [row_id],
    )
    if cur.rowcount == 0:
        raise _no_encontrado(table, row_id)


def buscar_row(conn, table, row_id):
    row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (row_id,)).fetchone()
    return None if row is None else dict(row)


def get_row(conn, table, row_id):
    row = buscar_row(conn, table, row_id)
    if row is None or row.get("eliminado"):
        raise _no_encontrado(table, row_id)
    return row


def guardar_y_leer(conn, table, row_id):
    conn.commit()
    return get_row(conn, table, row_id)


def delete_row(conn, table, row_id):
    cur = conn.execute(f"DELETE FROM {table} WHERE id = ?", (row_id,))
    if cur.rowcount == 0:
        raise _no_encontrado(table, row_id)


def actualizar_columnas(conn, table, row_id, cambios):
    if not cambios:
        return
    set_clause = ", ".join(f"{c} = ?" for c in cambios)
    conn.execute(f"UPDATE {table} SET {set_clause} WHERE id = ?", [*cambios.values(), row_id])


def fijar_saldo(conn, pasivo_id, saldo):
    conn.execute("UPDATE pasivos SET saldo_actual = ? WHERE id = ?", (pesos(saldo), pasivo_id))


def iniciar_escritura(conn):
    # toma el lock de escritura antes de leer: dos requests sobre la misma fila se serializan
    if not conn.in_transaction:
        conn.execute("BEGIN IMMEDIATE")


def iniciar_lectura(conn):
    # en WAL fija un snapshot: todos los SELECT de la transaccion ven la misma version
    if not conn.in_transaction:
        conn.execute("BEGIN")


def sumar_al_saldo(conn, pasivo_id, delta):
    conn.execute("UPDATE pasivos SET saldo_actual = ROUND(saldo_actual + ?) WHERE id = ?", (delta, pasivo_id))


def fijar_base_cartera(conn, base):
    conn.execute("INSERT OR REPLACE INTO cartera (id, base) VALUES (1, ?)", (base,))


def aplicar_pago_pasivo(conn, pasivo_id, saldo, intereses, proxima_cuota):
    conn.execute(
        "UPDATE pasivos SET saldo_actual = ?, total_intereses = total_intereses + ?,"
        " proxima_cuota = COALESCE(?, proxima_cuota) WHERE id = ?",
        (saldo, intereses, proxima_cuota, pasivo_id),
    )


def tiene_tx_ligadas(conn, tarjeta_id) -> bool:
    return conn.execute("SELECT 1 FROM transacciones WHERE tarjeta_id = ? LIMIT 1", (tarjeta_id,)).fetchone() is not None
