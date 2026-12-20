import pytest

from backend.calculos.operaciones import cobrar

from ..helpers_calculos import mensaje_de_error


def fila(saldo=1000, prestado=1000, **kw):
    return {"id": 1, "nombre": "Ana", "monto_prestado": prestado, "saldo_actual": saldo, "fecha": "", "fecha_cobro": "",
            "activa": saldo >= 1, **kw}


def test_cobrar_admite_justo_el_saldo_y_rechaza_un_peso_mas():
    assert cobrar.aplicar_cobro(fila(600), 600, "2026-01-01", "", False).cambios == {"saldo_actual": 0}
    assert mensaje_de_error(cobrar.aplicar_cobro, fila(600), 601, "2026-01-01", "", False) == (
        "El cobro supera lo que te deben", 422,
    )


def test_cobro_y_prestamo_registran_tx_solo_con_el_flag():
    assert cobrar.aplicar_cobro(fila(), 100, "2026-01-01", "n", True).tx["monto"] == 100
    assert cobrar.aplicar_cobro(fila(), 100, "2026-01-01", "n", False).tx is None
    assert cobrar.aplicar_prestamo(fila(), 100, "2026-01-01", "n", True).tx["monto"] == 100
    assert cobrar.aplicar_prestamo(fila(), 100, "2026-01-01", "n", False).tx is None
    assert cobrar.aplicar_prestamo(fila(), 100, "2026-01-01", "n", False).cambios == {
        "saldo_actual": 1100, "monto_prestado": 1100,
    }


@pytest.mark.parametrize("saldo,cobrado,progreso", [
    (1000, "Sin abonos", "0,0% cobrado"),
    (999, "Cobrado $1", "0,1% cobrado"),
    (600, "Cobrado $400", "40,0% cobrado"),
])
def test_textos_segun_lo_abonado(saldo, cobrado, progreso):
    textos = cobrar.textos_cobrar(fila(saldo))
    assert (textos["cobrado"], textos["progreso"]) == (cobrado, progreso)
    assert (textos["detalle"], textos["fecha_cobro"]) == ("Prestado $1.000", None)


def test_textos_con_fecha_y_fecha_de_cobro():
    textos = cobrar.textos_cobrar(fila(fecha="2026-01-02", fecha_cobro="2026-03-04"))
    assert textos["detalle"] == "Prestado $1.000 · desde 02/01/2026"
    assert textos["fecha_cobro"] == "Cobrar el 04/03/2026"
    assert (textos["titulo_cobro"], textos["titulo_prestar"]) == ("Registrar cobro · Ana", "Prestar más · Ana")


def _inv(actual, invertido):
    return {"valor_actual": actual, "monto_invertido": invertido}


@pytest.mark.parametrize("actual,texto,tono,signo", [
    (150, "$50 (50,0%) ganado en inversiones y bienes", "positivo", "+"),
    (100, "$0 (0,0%) ganado en inversiones y bienes", "neutro", ""),
    (80, "$20 (20,0%) perdido en inversiones y bienes", "negativo", "−"),
])
def test_ganancia_de_mis_activos(actual, texto, tono, signo):
    r = cobrar.resumen_mis_activos([_inv(actual, 100)], [], [])
    assert (r["texto_ganancia"], r["ganancia_tono"], r["ganancia_signo"], r["mostrar_ganancia"]) == (texto, tono, signo, True)
    assert (r["total"], r["texto_cero"], r["texto_posiciones"]) == (actual, None, " · 1 posición")


def test_sin_inversion_no_muestra_ganancia_y_lo_saldado_no_cuenta():
    r = cobrar.resumen_mis_activos([], [], [fila(500), fila(0)])
    assert (r["mostrar_ganancia"], r["texto_posiciones"], r["total"]) == (False, "1 posición", 500)


@pytest.mark.parametrize("inversiones,bienes,por_cobrar,efectivo", [
    ([_inv(0, 0)], [], [], None),
    ([], [{"valor_actual": 0, "valor_inicial": 0}], [], None),
    ([], [], [fila(0)], None),
    ([], [], [], 0),
])
def test_una_sola_seccion_ya_no_es_vacio_aunque_sume_cero(inversiones, bienes, por_cobrar, efectivo):
    r = cobrar.resumen_mis_activos(inversiones, bienes, por_cobrar, efectivo)
    assert (r["texto_vacio"], r["texto_cero"]) == (None, "Sin saldo")


def test_sin_nada_es_vacio():
    assert cobrar.resumen_mis_activos([], [], [])["texto_vacio"] == cobrar.TEXTO_VACIO_MIS_ACTIVOS


def test_resumen_por_cobrar_separa_activos_y_saldados():
    r = cobrar.resumen_por_cobrar([fila(500), fila(0)])
    assert (r["total_actual"], [f["saldo_actual"] for f in r["items"]], r["titulo_terminados"]) == (500, [500], "Saldados (1)")
    assert r["terminados"][0]["textos"]["cobrado"] == "Cobrado $1.000"
    assert cobrar.resumen_por_cobrar([fila(500)])["titulo_terminados"] is None


@pytest.mark.parametrize("invertido,posiciones", [(0.5, " · 1 posición"), (1, " · 1 posición"), (0, "1 posición")])
def test_la_ganancia_y_el_separador_aparecen_desde_medio_peso_invertido(invertido, posiciones):
    r = cobrar.resumen_mis_activos([_inv(invertido, invertido)], [], [])
    assert (r["mostrar_ganancia"], r["texto_posiciones"]) == (invertido > 0, posiciones)


def test_los_segmentos_de_mis_activos_van_todos_con_opacidad_uno():
    r = cobrar.resumen_mis_activos([_inv(300, 100)], [{"valor_actual": 200, "valor_inicial": 100}], [fila(100)], 50)
    assert [s["opacidad"] for s in r["segmentos"]] == [1, 1, 1, 1]
