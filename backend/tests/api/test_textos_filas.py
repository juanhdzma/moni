from .helpers_api import sembrar


def test_las_filas_traen_sus_textos_en_resumen_y_detalle(client):
    s = sembrar(client)
    activo = client.get("/api/activos/resumen").json()["items"][0]
    assert activo["textos"]["compra"].startswith("Compra $")
    assert client.get(f"/api/activo/{activo['id']}").json()["textos"] == activo["textos"]
    resumen = client.get("/api/inv/resumen").json()
    inv = (resumen["fijas"] + resumen["variables"])[0]
    assert client.get(f"/api/inv/{inv['id']}").json()["textos"] == inv["textos"]
    recurrentes = client.get("/api/rec/resumen").json()
    for rec in recurrentes["ingresos"] + recurrentes["gastos"]:
        assert rec["mensual_tono"] == ("cartera" if rec["tipo"] == "ingreso" else "gasto")
        assert client.get(f"/api/rec/{rec['id']}").json()["textos"] == rec["textos"]
    pasivo = client.get(f"/api/pasivo/{s['pasivo']['id']}").json()
    assert pasivo["frases"]["confirmar_eliminar"] == f'¿Eliminar "{pasivo["nombre"]}"?'


def test_seguridad_trae_sus_frases(client):
    (sesion,) = client.get("/api/auth/sesiones").json()
    assert sesion["titulo"] and " · clave · " in sesion["detalle"]
    assert sesion["confirmar_eliminar"] == "Confirma con tu clave para revocar la sesión de «otro dispositivo»."
    textos = client.get("/api/meta").json()["textos"]["seguridad"]
    assert "{nombre}" in textos["confirmar_agregar"]
