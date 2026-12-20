def fijar_base_cartera(conn, base):
    conn.execute("INSERT OR REPLACE INTO cartera (id, base) VALUES (1, ?)", (base,))
