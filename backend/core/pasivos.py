def tiene_tx_ligadas(conn, tarjeta_id) -> bool:
    return conn.execute("SELECT 1 FROM transacciones WHERE tarjeta_id = ? LIMIT 1", (tarjeta_id,)).fetchone() is not None
