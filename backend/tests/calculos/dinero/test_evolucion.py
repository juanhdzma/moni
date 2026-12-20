from backend.calculos.dinero.resumen import evolucion, resumen_dashboard

from backend.tests.calculos.helpers_calculos import texto_de

from ..helpers_calculos import HOY, estado, estado_completo, inversion_valorada as inversion, tx


def test_evolucion_cierra_en_el_patrimonio_y_arma_la_frase():
    e = estado(
        transacciones=[
            tx("ingreso", "Salario", 5_000_000, fecha="2026-07-10"),
            tx("gasto", "Mercado", 300_000, fecha="2026-08-02"),
        ],
        inversiones=[inversion(1_500_000)],
    )
    r = evolucion(e, "patrimonio", "3M", HOY)
    assert len(r["puntos"]) == 3
    assert [p["mes"] for p in r["puntos"]] == ["jun.", "jul.", "ago."]
    assert r["puntos"][-1]["valor"] == 5_000_000 - 300_000 + 1_500_000
    assert texto_de(r["frase"]).startswith("Subiste") and "desde fin de jun.:" in texto_de(r["frase"])
    assert r["descripcion_grafico"] == "Evolución mensual de patrimonio"
    inv = evolucion(e, "inversiones", "1M", HOY)
    assert inv["descripcion_grafico"] == "Evolución mensual de inversiones"
    assert inv["puntos"][-1]["valor"] == 1_500_000
    assert texto_de(inv["frase"]).startswith("Te mantuviste en inversiones")

def test_evolucion_trae_tono_de_serie():
    assert evolucion(estado(), "patrimonio", "3M", HOY)["tono"] == "cartera"
    assert evolucion(estado(), "inversiones", "3M", HOY)["tono"] == "inversiones"

def test_evolucion_patrimonio_3_meses_objeto_completo():
    assert evolucion(estado_completo(), "patrimonio", "3M", HOY) == {
        "nombre_serie": "Patrimonio", "tono": "cartera", "descripcion_grafico": "Evolución mensual de patrimonio",
        "puntos": [{"mes": "jun.", "valor": 2_650_000}, {"mes": "jul.", "valor": 7_650_000}, {"mes": "ago.", "valor": 7_250_000}],
        "frase": {
            "partes": [{"texto": "Subiste", "tono": None}, {"texto": " ", "tono": None}, {"texto": "+$4.600.000", "tono": "positivo"},
                       {"texto": " desde fin de jun.: de $2.650.000 a ", "tono": None}, {"texto": "$7.250.000", "tono": "fuerte"},
                       {"texto": ".", "tono": None}],
        },
    }

def test_evolucion_que_baja_usa_signo_menos_y_tono_negativo():
    r = evolucion(estado_completo(), "patrimonio", "ALL", HOY)
    assert [p["valor"] for p in r["puntos"]] == [7_650_000, 7_250_000]
    assert texto_de(r["frase"]) == "Bajaste −$400.000 desde fin de jul.: de $7.650.000 a $7.250.000."
    assert [p["tono"] for p in r["frase"]["partes"]] == [None, None, "negativo", None, "fuerte", None]

def test_evolucion_periodos_fijos():
    assert [len(evolucion(estado(), "patrimonio", p, HOY)["puntos"]) for p in ("3M", "6M", "1Y")] == [3, 6, 12]
    assert len(evolucion(estado(), "patrimonio", "ALL", HOY)["puntos"]) == 6


def test_evolucion_de_inversiones_sigue_aportes_y_retiros():
    e = estado(
        transacciones=[tx("gasto", "Inversión", 200_000, fecha="2026-07-05"), tx("ingreso", "Retiro inversión", 100_000, fecha="2026-08-05")],
        inversiones=[inversion(1_100_000, 1_000_000, "2026-05-01")],
    )
    r = evolucion(e, "inversiones", "ALL", HOY)
    assert [p["valor"] for p in r["puntos"]] == [1_000_000, 1_000_000, 1_200_000, 1_100_000]
    assert texto_de(r["frase"]) == "Subiste +$100.000 en inversiones desde fin de may.: de $1.000.000 a $1.100.000."
    assert (r["nombre_serie"], r["tono"]) == ("Inversiones", "inversiones")

def test_evolucion_all_cuenta_desde_la_fecha_mas_antigua_entre_transacciones_e_inversiones():
    viejo_tx = estado(transacciones=[tx("gasto", "A", 1, fecha="2026-03-10")], inversiones=[inversion(0, 0, "2026-06-01")])
    assert len(evolucion(viejo_tx, "inversiones", "ALL", HOY)["puntos"]) == 6
    viejo_inv = estado(transacciones=[tx("gasto", "A", 1, fecha="2026-06-10")], inversiones=[inversion(0, 0, "2026-03-01")])
    assert len(evolucion(viejo_inv, "inversiones", "ALL", HOY)["puntos"]) == 6
    assert len(evolucion(viejo_inv, "patrimonio", "ALL", HOY)["puntos"]) == 3
    sin_fecha = estado(transacciones=[tx("gasto", "A", 1, fecha="2026-06-10")], inversiones=[inversion(0, 0, None)])
    assert len(evolucion(sin_fecha, "inversiones", "ALL", HOY)["puntos"]) == 3

def test_evolucion_que_no_cambia_dice_te_mantuviste():
    r = evolucion(estado(), "patrimonio", "3M", HOY)
    assert texto_de(r["frase"]) == "Te mantuviste desde fin de jun.: de $0 a $0."
    assert len(r["frase"]["partes"]) == 4


def test_evolucion_con_cambio_menor_a_un_peso_sigue_siendo_una_subida():
    r = evolucion(estado(transacciones=[tx("ingreso", "Salario", 0.5, fecha="2026-08-02")]), "patrimonio", "3M", HOY)
    assert texto_de(r["frase"]) == "Subiste +$1 desde fin de jun.: de $0 a $1."
    assert [p["tono"] for p in r["frase"]["partes"]] == [None, None, "positivo", None, "fuerte", None]


def test_la_base_de_cartera_y_lo_que_deben_llegan_al_resumen_y_al_punto_final():
    e = estado(
        transacciones=[tx("ingreso", "Salario", 100_000, fecha="2026-08-02")],
        cartera=[{"base": 500_000}],
        por_cobrar=[{"saldo_actual": 70_000, "activa": True}],
    )
    resumen = resumen_dashboard(e, HOY)
    assert (resumen["efectivo"], resumen["patrimonio"]) == (600_000, 670_000)
    assert evolucion(e, "patrimonio", "3M", HOY)["puntos"][-1]["valor"] == 670_000


def test_evolucion_nombre_y_tono_salen_de_series_evolucion():
    from backend.calculos.catalogo.constantes import SERIES_EVOLUCION

    for s in SERIES_EVOLUCION:
        r = evolucion(estado(), s["value"], "3M", HOY)
        assert (r["nombre_serie"], r["tono"]) == (s["label"], s["tono"])
