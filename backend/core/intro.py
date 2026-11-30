def mostrar_intro(conn) -> bool:
    return bool(conn.execute("SELECT abierta FROM intro").fetchone()["abierta"])


def guardar_intro(conn, abierta: bool) -> None:
    conn.execute("INSERT OR REPLACE INTO intro (id, abierta) VALUES (1, ?)", (int(abierta),))
