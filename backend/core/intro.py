TABLAS_CON_DATOS = ("transacciones", "pasivos", "inversiones", "activos", "recurrentes", "por_cobrar", "cartera")


def hay_datos(conn) -> bool:
    return any(conn.execute(f"SELECT 1 FROM {tabla} LIMIT 1").fetchone() for tabla in TABLAS_CON_DATOS)


def mostrar_intro(conn) -> bool:
    fila = conn.execute("SELECT abierta FROM intro").fetchone()
    return bool(fila["abierta"]) if fila else not hay_datos(conn)


def guardar_intro(conn, abierta: bool) -> None:
    conn.execute("INSERT OR REPLACE INTO intro (id, abierta) VALUES (1, ?)", (int(abierta),))
