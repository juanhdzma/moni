from .sql import actualizar_columnas, delete_row, insert_tx


def persistir_cambio(conn, tabla, row_id, cambios, tx=None, *, borrar=False) -> bool:
    if borrar:
        delete_row(conn, tabla, row_id)
    else:
        actualizar_columnas(conn, tabla, row_id, cambios)
    if tx:
        insert_tx(conn, **tx)
    return tx is not None
