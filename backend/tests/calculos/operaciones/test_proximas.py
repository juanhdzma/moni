import datetime

import pytest

from backend.calculos import operaciones as op
from backend.calculos.base.errores import ErrorDeDominio
from backend.calculos.catalogo.constantes import ID_MAX
from backend.calculos.operaciones.proximas import parse_clave, sin_ocultas
from backend.calculos.operaciones.sugerencias_pago import sugerencia_pago

from ..helpers_calculos import D, pasivo, inversion, recurrente
from backend.tests.calculos.helpers_calculos import texto_de


def test_clave_op():
    assert op.proximas.clave_op("pasivo", 3, "2026-08-20") == "pasivo:3:2026-08-20"


HOY = D(2026, 8, 15)


def candidatas_mixtas():
    return op.calcular_proximas_operaciones(
        [
            pasivo(1, "Carro", 5_000_000, 400_000, "2026-08-25"),
            pasivo(2, "Saldada", 0, 10, "2026-08-20"),
            pasivo(3, "Muy vieja", 100, 1, "2026-07-01"),
            pasivo(4, "Vencida", 100_000, 10, "2026-08-10"),
        ],
        [
            inversion(5, "CDT"),
            inversion(6, "Sin pago", pago="vencimiento"),
        ],
        [
            recurrente(7, "Netflix", monto=30_000, fecha_inicio="2026-01-18"),
            recurrente(8, "Sueldo", tipo="ingreso", monto=5_000_000, frecuencia="semanal", fecha_inicio="2026-08-01"),
            recurrente(9, "Pausado", activo=0),
        ],
        HOY,
    )


def test_proximas_juntan_ventana_y_orden():
    ops = candidatas_mixtas()
    assert [o["clave"] for o in ops] == [
        "pasivo:3:2026-07-01",
        "pasivo:4:2026-08-10",
        "recurrente:8:2026-08-15",
        "recurrente:7:2026-08-18",
        "inversion:5:2026-08-20",
        "pasivo:1:2026-08-25",
    ]
    por = {o["clave"]: o["monto"] for o in ops}
    assert por["pasivo:1:2026-08-25"] == -400_000
    assert por["recurrente:8:2026-08-15"] == 5_000_000
    assert por["inversion:5:2026-08-20"] == 9_489


def test_armar_proximas_filtra_ocultas_y_arma_textos():
    ops = candidatas_mixtas()
    r = op.armar_proximas(sin_ocultas(ops, {"pasivo:1:2026-08-25", "pasivo:9:2026-01-01"}), HOY)
    assert [i["clave"] for i in r["todas"]] == [
        "pasivo:3:2026-07-01",
        "pasivo:4:2026-08-10",
        "recurrente:8:2026-08-15",
        "recurrente:7:2026-08-18",
        "inversion:5:2026-08-20",
    ]
    assert r["todas"] == r["items"] and r["texto_ver_todas"] is None
    r["items"] = r["items"][1:]
    assert "hoy" not in r
    assert "vencidas" not in r and "visibles" not in r and "dias" not in r["items"][0]
    assert "salen_total" not in r and "dias_ventana" not in r
    primero, segundo = r["items"][0], r["items"][1]
    assert primero["texto_dias"] == "vencido 5d" and primero["vencida"] is True
    assert segundo["texto_dias"] == "hoy" and segundo["dia"] == 15 and segundo["mes_corto"] == "ago."
    assert segundo["sub"] == "Semanal" and primero["sub"] == "Cuota pasivo"
    assert r["items"][2]["texto_dias"] == "en 3d"
    assert all(i["monto_signo"] == ("−" if i["monto"] < 0 else "+" if i["monto"] > 0 else "") for i in r["items"])
    assert all(i["monto_tono"] == ("negativo" if i["monto"] < 0 else "positivo" if i["monto"] > 0 else "neutro") for i in r["items"])


def test_claves_vigentes_incluye_ocultas():
    assert "pasivo:1:2026-08-25" in op.claves_vigentes(candidatas_mixtas())
    assert op.claves_vigentes([]) == set()


def test_armar_proximas_manana():
    ops = op.calcular_proximas_operaciones([pasivo(1, proxima_cuota="2026-08-16")], [], [], HOY)
    assert op.armar_proximas(ops, HOY)["items"][0]["texto_dias"] == "mañana"


def test_inversion_dia_31_en_febrero_cae_el_28():
    ops = op.calcular_proximas_operaciones([], [inversion(5, dia_pago=31)], [], D(2026, 2, 10))
    assert [o["clave"] for o in ops] == ["inversion:5:2026-02-28"]


def test_armar_proximas_frase_con_y_sin_vencidas():
    r = op.armar_proximas(candidatas_mixtas(), HOY)
    assert texto_de(r["frase"]) == "Tienes 2 pagos vencidos y $430.011 por pagar en 45 días, contando solo el próximo pago de cada cosa."
    assert [p["tono"] for p in r["frase"]["partes"]] == [None, "negativo", None, "fuerte", None]
    sin_vencidas = op.calcular_proximas_operaciones([pasivo(1, saldo_actual=1_000_000, cuota_mensual=70_000, proxima_cuota="2026-08-20")], [], [], HOY)
    assert texto_de(op.armar_proximas(sin_vencidas, HOY)["frase"]) == "$70.000 por pagar en los próximos 45 días, contando solo el próximo pago de cada cosa."


def test_armar_proximas_plural_vencidas_y_vacio():
    ops = op.calcular_proximas_operaciones(
        [pasivo(1, proxima_cuota="2026-08-10"), pasivo(2, proxima_cuota="2026-08-11")], [], [], HOY
    )
    assert "2 pagos vencidos" in texto_de(op.armar_proximas(ops, HOY)["frase"])
    vacio = op.armar_proximas([], HOY)
    assert vacio["frase"] is None and vacio["items"] == []
    assert vacio["texto_vacio"] == "Sin operaciones en los próximos 45 días."


def test_armar_proximas_corta_a_20_pero_cuenta_todas():
    pasivos = [pasivo(i, proxima_cuota="2026-08-20") for i in range(1, 26)]
    r = op.armar_proximas(op.calcular_proximas_operaciones(pasivos, [], [], HOY), HOY)
    assert len(r["items"]) == 5 and len(r["todas"]) == 20
    assert r["todas"][:5] == r["items"]
    assert r["texto_ver_todas"] == "Ver las 20" and r["texto_ver_menos"] == "Ver menos"
    assert r["items"][0]["clave"] != r["todas"][5]["clave"]


def test_armar_proximas_marca_sin_monto_y_oculta_ver_menos_si_no_hay_extra():
    ops = op.calcular_proximas_operaciones([pasivo(1, cuota_mensual=0, proxima_cuota="2026-08-20")], [], [], HOY)
    r = op.armar_proximas(ops, HOY)
    assert r["items"][0]["sin_monto"] is True
    assert r["texto_ver_menos"] is None


def test_rendimiento_proximo_usa_valor_actual_igual_que_la_ficha():
    inv = inversion(5, monto_invertido=1_000_000, valor_actual=1_200_000)
    ops = op.calcular_proximas_operaciones([], [inv], [], HOY)
    assert ops[0]["monto"] == 11_387 == op.derivar_inversion(inv, HOY)["rendimiento_esperado"]


def test_una_cuota_atrasada_con_saldo_no_desaparece():
    ops = op.calcular_proximas_operaciones(
        [pasivo(1, proxima_cuota="2025-01-05"), pasivo(2, saldo_actual=0, proxima_cuota="2025-01-05")], [],
        [recurrente(3, fecha_inicio="2020-01-01")], HOY
    )
    assert [o["clave"] for o in ops] == ["pasivo:1:2025-01-05", "recurrente:3:2026-09-01"]


def test_un_cobro_atrasado_con_saldo_no_desaparece():
    cobros = [{"id": i, "nombre": "A", "saldo_actual": s, "fecha_cobro": "2025-01-05"} for i, s in ((1, 50), (2, 0))]
    assert [o["clave"] for o in op.calcular_proximas_operaciones([], [], [], HOY, cobros)] == ["cobro:1:2025-01-05"]


def _claves(pasivos=(), invs=(), recs=(), hoy=HOY):
    return [o["clave"] for o in op.calcular_proximas_operaciones(list(pasivos), list(invs), list(recs), hoy)]


def test_pasivo_y_recurrente_en_el_borde_superior_de_la_ventana():
    assert _claves([pasivo(1, proxima_cuota="2026-09-29")]) == ["pasivo:1:2026-09-29"]
    assert _claves([pasivo(1, proxima_cuota="2026-09-30")]) == []
    assert _claves(recs=[recurrente(2, frecuencia="anual", fecha_inicio="2026-09-29")]) == ["recurrente:2:2026-09-29"]
    assert _claves(recs=[recurrente(2, frecuencia="anual", fecha_inicio="2026-09-30")]) == []


def test_pasivo_sin_saldo_o_sin_fecha_o_con_fecha_invalida_no_genera_operacion():
    assert _claves([pasivo(1, saldo_actual=0.5, proxima_cuota="2026-08-20")]) == []
    assert _claves([pasivo(1, saldo_actual=1, proxima_cuota="2026-08-20")]) == ["pasivo:1:2026-08-20"]
    assert _claves([pasivo(1, proxima_cuota="")]) == [] and _claves([pasivo(1, proxima_cuota="basura")]) == []


def test_inversion_exige_fija_mensual_con_dia_y_tasa():
    assert _claves(invs=[inversion(1)]) == ["inversion:1:2026-08-20"]
    for cambio in ({"tipo": "variable"}, {"pago": "vencimiento"}, {"dia_pago": None}, {"tasa_ea": 0}, {"tasa_ea": None}):
        assert _claves(invs=[inversion(1, **cambio)]) == []


def test_recurrente_pausada_o_sin_fecha_no_genera_operacion():
    assert _claves(recs=[recurrente(1, fecha_inicio="")]) == [] and _claves(recs=[recurrente(1, activo=0)]) == []
    assert _claves(recs=[recurrente(1, tipo="ingreso", monto=50, fecha_inicio="2026-08-20")]) == ["recurrente:1:2026-08-20"]


def test_candidato_completo():
    [o] = op.calcular_proximas_operaciones([pasivo(1, "Carro", 100, 40, "2026-08-20")], [], [], HOY)
    assert o == {"fecha": D(2026, 8, 20), "fecha_iso": "2026-08-20", "etiqueta": "Carro", "sub": "Cuota pasivo", "monto": -40,
                 "tipo": "pasivo", "fuente_id": 1, "clave": "pasivo:1:2026-08-20"}


def test_parse_clave_valida():
    assert op.proximas.parse_clave("pasivo:3:2026-08-20") == ("pasivo", 3, "2026-08-20")
    assert op.proximas.parse_clave("inversion:12:2026-01-31") == ("inversion", 12, "2026-01-31")
    assert op.proximas.parse_clave("recurrente:7:2026-02-28") == ("recurrente", 7, "2026-02-28")
    assert op.proximas.FUENTES_OPS == {"pasivo": "pasivos", "inversion": "inversiones", "recurrente": "recurrentes", "cobro": "por_cobrar"}


@pytest.mark.parametrize("mala", ["", None, "mal", "otro:1:2026-08-20", "pasivo:x:2026-08-20", "pasivo:1:2026-13-45",
                                  "pasivo:1:2026-02-30", "pasivo:1:2026-08-20:extra", "xpasivo:1:2026-08-20", "pasivo:1:2026-08-2"])
def test_parse_clave_invalida_con_mensaje_exacto(mala):
    with pytest.raises(ErrorDeDominio) as e:
        op.proximas.parse_clave(mala)
    assert e.value.mensaje == "Operación inválida" and e.value.status == 400


def test_en_ventana_incluye_hoy_y_el_ultimo_dia():
    cands = [{"fecha": HOY + datetime.timedelta(days=d), "clave": str(d)} for d in (-1, 0, 1, 5, 6)]
    assert [c["clave"] for c in op.proximas.en_ventana(cands, HOY, 5)] == ["0", "1", "5"]
    assert op.proximas.en_ventana(cands, HOY, 0) == [cands[1]]


@pytest.mark.parametrize("dia", [1, 28, 31])
def test_todo_rendimiento_mensual_cae_dentro_de_la_ventana_desde_cualquier_dia(dia):
    for n in range(366):
        hoy = D(2027, 1, 1) + datetime.timedelta(days=n)
        (operacion,) = op.calcular_proximas_operaciones([], [inversion(dia_pago=dia)], [], hoy)
        assert 0 <= (operacion["fecha"] - hoy).days <= op.proximas.PROX_OP_ADELANTE_DIAS


def test_total_por_pagar_solo_suma_salidas():
    ops = op.calcular_proximas_operaciones(
        [pasivo(1, cuota_mensual=100, proxima_cuota="2026-08-20")], [],
        [recurrente(2, tipo="ingreso", monto=0.9, fecha_inicio="2026-08-21"), recurrente(3, monto=0, fecha_inicio="2026-08-22")], HOY,
    )
    assert texto_de(op.armar_proximas(ops, HOY)["frase"]) == "$100 por pagar en los próximos 45 días, contando solo el próximo pago de cada cosa."


def test_la_ultima_cuota_muestra_el_saldo_igual_que_la_sugerencia_del_formulario():
    ultima = pasivo(saldo_actual=300, cuota_mensual=1_000, proxima_cuota="2026-08-20")
    (operacion,) = op.calcular_proximas_operaciones([ultima], [], [], HOY)
    assert operacion["monto"] == -300 == -sugerencia_pago(300, 1_000)["cuota"]["monto"]


def test_cobros_en_el_borde_de_la_ventana_y_uno_sin_fecha_no_corta_los_siguientes():
    limite = HOY + datetime.timedelta(days=45)

    def cobro(id, fecha, saldo=100):
        return {"id": id, "nombre": "Ana", "saldo_actual": saldo, "fecha_cobro": fecha}

    ops = op.calcular_proximas_operaciones([], [], [], HOY, [
        cobro(1, ""),
        cobro(2, limite.isoformat()),
        cobro(3, (limite + datetime.timedelta(days=1)).isoformat()),
        cobro(4, HOY.isoformat(), saldo=0),
        cobro(5, "fecha-mala"),
        cobro(6, HOY.isoformat()),
    ])
    assert [o["fuente_id"] for o in ops] == [6, 2]


def test_lo_de_hoy_no_esta_vencido_y_lo_vencido_sin_monto_cuenta_como_pago():
    ayer = (HOY - datetime.timedelta(days=1)).isoformat()
    ops = op.calcular_proximas_operaciones(
        [pasivo(1, "Sin cuota", 100, 0, ayer), pasivo(2, "Hoy", 100, 10, HOY.isoformat())], [], [], HOY
    )
    r = op.armar_proximas(ops, HOY)
    assert [i["vencida"] for i in r["items"]] == [True, False]
    assert texto_de(r["frase"]).startswith("Tienes 1 pago vencido y $10 por pagar")


def _ayer():
    return (HOY - datetime.timedelta(days=1)).isoformat()


def test_la_frase_solo_cuenta_como_pago_vencido_lo_que_sale_de_la_plata():
    ayer = HOY - datetime.timedelta(days=1)
    ops = op.calcular_proximas_operaciones(
        [pasivo(1, "Carro", 100, 10, ayer.isoformat())], [], [], HOY,
        [{"id": 3, "nombre": "Ana", "saldo_actual": 500, "fecha_cobro": ayer.isoformat()}],
    )
    ops.append(op.proximas._candidato(ayer, "Sueldo", "Semanal", 500, "recurrente", 2))
    r = op.armar_proximas(ops, HOY)
    assert [i["vencida"] for i in r["items"]] == [True, True, True]
    assert texto_de(r["frase"]).startswith("Tienes 1 pago vencido y $10 por pagar")


def test_la_frase_con_solo_cobros_vencidos_no_habla_de_pagos_vencidos():
    cobro = {"id": 3, "nombre": "Ana", "saldo_actual": 500, "fecha_cobro": _ayer()}
    r = op.armar_proximas(op.calcular_proximas_operaciones([], [], [], HOY, [cobro]), HOY)
    assert r["items"][0]["vencida"] is True
    assert "vencido" not in texto_de(r["frase"])
    assert texto_de(r["frase"]).startswith("$0 por pagar")


@pytest.mark.parametrize("id_", [1, ID_MAX, "0007"])
def test_parse_clave_acepta_ids_hasta_id_max(id_):
    assert parse_clave(f"pasivo:{id_}:2026-01-01") == ("pasivo", int(id_), "2026-01-01")


def test_parse_clave_rechaza_ids_que_javascript_no_representa():
    with pytest.raises(ErrorDeDominio, match="Operación inválida"):
        parse_clave(f"pasivo:{ID_MAX + 1}:2026-01-01")


def test_parse_clave_cero_pasa_la_validacion_de_forma():
    assert parse_clave("pasivo:0:2026-01-01")[1] == 0


@pytest.mark.parametrize("clave", ["mal", "", None, "pasivo:1:2026-02-30", "otro:1:2026-01-01"])
def test_parse_clave_invalida_es_error_de_dominio(clave):
    with pytest.raises(ErrorDeDominio, match="Operación inválida"):
        parse_clave(clave)
