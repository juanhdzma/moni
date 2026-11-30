import datetime
import json
from pathlib import Path

import pytest

from backend.calculos import operaciones
from backend.calculos.base import fechas
from backend.calculos.base.formato import porcentaje_texto
from backend.calculos.operaciones import listados
from backend.calculos.operaciones.derivados import es_desactualizado
from backend.calculos.catalogo.constantes import tiene_saldo
from backend.calculos.dinero import flujos, gastos, resumen, series
from backend.calculos.operaciones.finanzas import rendimiento_esperado

DATA = json.loads((Path(__file__).parent / "fixtures" / "parity.json").read_text())
HOY = datetime.date.fromisoformat(DATA["hoy"])
EXP = DATA["expected"]
DS = DATA["dataset"]


def _con_id(filas):
    return [dict(f, _id=f["id"]) for f in filas]


# La fixture viene de la implementación vieja. Se retiraron a propósito las fechas d/m/yyyy
# (esas dos filas se leen aquí ya en ISO y se sacan de la comparación de orden del listado,
# que las ordenaba como texto) y la frecuencia quincenal (sus casos se excluyen).
FECHAS_LEGACY = {"5/3/2026": "2026-03-05", "10/4/2026 9:30": "2026-04-10T09:30"}
RETIRADAS = {r["id"] for r in DS["recurrentes"] if r["frecuencia"] == "quincenal"}
TXS = [{**t, "fecha": FECHAS_LEGACY.get(t["fecha"], t["fecha"])} for t in DS["transacciones"]]
IDS_LEGACY = {t["id"] for t in DS["transacciones"] if t["fecha"] in FECHAS_LEGACY}
PASIVOS = DS["pasivos"]
INVS = DS["inversiones"]
ACTIVOS = DS["activos"]
RECS = [r for r in DS["recurrentes"] if r["id"] not in RETIRADAS]
# Decisiones del dueño que cambian valores de la fixture a propósito: los retiros pasaron de "Dividendos" a
# "Retiro inversión" (Dividendos manual ahora cuenta), las cuotas atrasadas ya no se caen, la proyección solo
# promedia meses completos, "1 semana" son 7 días y el mismo día se desempata por id.
TXS_RETIROS = [{**t, "categoria": "Retiro inversión"} if t["categoria"] == "Dividendos" else t for t in TXS]
POR_ID = {t["id"]: t for t in TXS}
ESTADO = {"transacciones": TXS_RETIROS, "pasivos": [operaciones.derivar_pasivo(d) for d in PASIVOS], "inversiones": INVS, "activos": ACTIVOS, "recurrentes": RECS}


def test_flujos_y_net_worth():
    assert flujos.flujo_cartera(TXS) == EXP["flujo_cartera"]
    assert flujos.flujo_patrimonio(TXS_RETIROS) == EXP["flujo_patrimonio"]
    assert flujos.net_worth(TXS, INVS, ACTIVOS, PASIVOS) == EXP["net_worth"]


def test_series_mensuales():
    for n, esperado in EXP["monthly_patrimonio"].items():
        assert series.monthly_patrimonio(TXS_RETIROS, int(n), HOY) == esperado
    for n, esperado in EXP["monthly_inv_delta"].items():
        assert series.monthly_inv_delta(TXS_RETIROS, int(n), HOY) == esperado
    assert series.serie_hacia_atras(1000000, series.monthly_patrimonio(TXS_RETIROS, 6, HOY)) == EXP["serie_hacia_atras"]


def test_etiquetas_meses():
    assert series.etiquetas_meses(14, HOY) == EXP["month_labels"]


def test_fechas_y_periodos():
    assert series.fechas_transacciones(TXS) == EXP["fechas_tx"]
    ft = series.fechas_transacciones(TXS)
    fi = series.fechas_inversiones(INVS)
    for periodo, (solo_tx, con_inv, vacio) in EXP["periodo_meses"].items():
        if periodo == "1M":
            continue
        assert series.meses_periodo(periodo, ft, HOY) == solo_tx
        assert series.meses_periodo(periodo, ft + fi, HOY) == con_inv
        assert series.meses_periodo(periodo, [], HOY) == vacio


def test_resumen_dashboard():
    r = resumen.resumen_dashboard(ESTADO, HOY)
    esperado = EXP["resumen_dashboard"]
    mes = {"ingresos_mes", "gastos_mes", "ahorro_pct"}
    redefinidos = {"pasivos_activos", "cuota_total", "total_pasivo"}
    vigentes = [d for d in ESTADO["pasivos"] if d["vigente"]]
    assert r["pasivos_activos"] == len(vigentes)
    assert r["cuota_total"] == sum(d["cuota_mensual"] for d in vigentes)
    assert r["total_pasivo"] == sum(d["saldo_actual"] for d in vigentes)
    for k, v in esperado.items():
        if k in mes or k in redefinidos or k.startswith("proy_delta"):
            continue
        assert r[k] == pytest.approx(v, rel=0, abs=1e-6) if isinstance(v, float) else r[k] == v, k
    assert mes.isdisjoint(r)
    este = resumen.este_mes(ESTADO, HOY)
    assert este["ingresos"] == esperado["ingresos_mes"]
    assert este["gastos"] == esperado["gastos_mes"]
    # la frase ya no expone pct (nadie lo leía): se compara el porcentaje que se pinta
    assert porcentaje_texto(abs(esperado["ahorro_pct"])) + "%" in [p["texto"] for p in este["frase"]["partes"]]


def test_movimientos_recientes():
    for n, ids in EXP["movimientos"].items():
        # las filas ya llegan derivadas; la fecha cruda se conserva para comparar con la fixture
        filas = [{**listados.derivar_tx(t, {}), "fecha": t["fecha"]} for t in DS["transacciones"]]
        obtenido = gastos.movimientos_recientes(filas, int(n))
        crudas = {t["id"]: t for t in DS["transacciones"]}
        # dentro del día ahora manda el id y no la hora: de la fixture se compara solo el día
        assert [t["fecha"][:10] for t in obtenido] == [crudas[i]["fecha"][:10] for i in ids]
        claves = [(t["fecha"][:10], t["id"]) for t in obtenido]
        assert claves == sorted(claves, reverse=True)


@pytest.mark.parametrize("periodo", ["1W", "1M", "3M", "6M", "1Y", "ALL"])
def test_gastos(periodo):
    esperado = EXP["gastos"][periodo]
    if periodo == "1W":
        fuera = (HOY - datetime.timedelta(days=7)).isoformat()
        ids = [i for i in esperado["ids"] if not POR_ID[i]["fecha"].startswith(fuera)]
        assert [t["id"] for t in gastos.gastos_en_periodo(TXS, periodo, HOY)] == ids
        return
    assert [t["id"] for t in gastos.gastos_en_periodo(TXS, periodo, HOY)] == esperado["ids"]
    cats = gastos.agrupar_gastos(gastos.gastos_en_periodo(TXS, periodo, HOY))
    assert [[c["categoria"], c["valor"]] for c in cats] == esperado["entries"]
    for c in cats:
        assert [d["id"] for d in c["detalle"]] == esperado["detalle"][c["categoria"]]
        # el conteo ya no sale en la respuesta: queda implícito en el detalle y en el texto de los restantes
        n = esperado["n"][c["categoria"]]
        assert len(c["detalle"]) == min(n, 6)
        assert c["restantes_texto"] == (f"y {n - 6} más en Transacciones" if n > 6 else None)


def test_proximas_operaciones():
    cands = operaciones.calcular_proximas_operaciones(PASIVOS, INVS, RECS, HOY)
    items = operaciones.armar_proximas(cands, HOY)
    items = items["items"] + items["extra"]
    obtenido = [
        {
            "clave": i["clave"], "tipo": i["tipo"], "fuente_id": i["fuente_id"], "fecha": i["fecha"],
            "etiqueta": i["etiqueta"], "sub": i["sub"], "monto": i["monto"], "texto": i["texto_dias"],
        }
        for i in items
        if not (i["tipo"] == "pasivo" and i["fecha"] < (HOY - datetime.timedelta(days=10)).isoformat())
    ]
    esperado = [{k: v for k, v in e.items() if k != "dias"} for e in EXP["proximas"] if e["sub"] != "Quincenal"]
    invs = {i["id"]: i for i in INVS}
    for fila in esperado:
        if fila["tipo"] == "inversion":
            fila["monto"] = rendimiento_esperado(invs[fila["fuente_id"]])
    assert obtenido == esperado


def test_recurrentes_proxima_fecha():
    for rid, fecha, texto in EXP["recurrente_proxima"]:
        if rid in RETIRADAS:
            continue
        r = next(x for x in RECS if x["id"] == rid)
        d = operaciones.frecuencias.proxima_fecha_recurrente(r["fecha_inicio"], r["frecuencia"], HOY)
        assert (d.isoformat() if d else None) == fecha, rid
        derivada = operaciones.derivar_recurrente(dict(r, activo=1), HOY)["proximo_pago"]
        assert (derivada["texto"] if derivada else None) == texto, rid


def test_recurrentes_proxima_fecha_otros_hoy():
    for caso in EXP["recurrente_proxima_otras_fechas"]:
        hoy = datetime.date.fromisoformat(caso["hoy"])
        for r, esperado in zip(DS["recurrentes"], caso["r"]):
            if r["id"] in RETIRADAS:
                continue
            d = operaciones.frecuencias.proxima_fecha_recurrente(r["fecha_inicio"], r["frecuencia"], hoy)
            assert (d.isoformat() if d else None) == esperado, (caso["hoy"], r["id"])


def test_inversion_proxima_fecha():
    for dia, fecha, texto in EXP["inv_proxima"]:
        d = operaciones.finanzas.proxima_fecha_inversion(dia, HOY)
        assert d.isoformat() == fecha, dia
        assert operaciones.derivar_inversion(dict(INVS[0], dia_pago=dia, pago="mensual"), HOY)["proximo_pago"]["texto"] == texto
    for caso in EXP["inv_proxima_otras_fechas"]:
        hoy = datetime.date.fromisoformat(caso["hoy"])
        assert [operaciones.finanzas.proxima_fecha_inversion(d, hoy).isoformat() for d in (29, 30, 31, 15)] == caso["r"], caso["hoy"]


def test_to_mensual():
    for frecuencia, valor in EXP["to_mensual"]:
        if frecuencia == "quincenal":
            continue
        assert operaciones.frecuencias.to_mensual(1000000, frecuencia) == valor, frecuencia


def test_rendimiento_y_tasas():
    for monto, tasa, esperado in EXP["rendimiento"]:
        assert operaciones.finanzas.rendimiento_mensual_fija(monto, tasa) == esperado, (monto, tasa)
    for v, mv, ea in EXP["tasas"]:
        assert operaciones.finanzas.ea_a_mv(v) == pytest.approx(mv, rel=1e-12)
        assert operaciones.finanzas.mv_a_ea(v) == pytest.approx(ea, rel=1e-12)


def test_cambio_valor_y_desglose():
    for nuevo, anterior, base, esperado in EXP["cambio_valor"]:
        r = operaciones.cambio_valor(nuevo, anterior, base)
        assert r == {"delta": esperado["delta"], "total": esperado["total"], "total_pct": esperado["totalPct"]}
    for saldo, total, nuevo, esperado, comision in EXP["desglose"]:
        assert operaciones.desglose_pago(saldo, total, nuevo) == esperado
        assert operaciones.comision_adelanto(saldo, total, nuevo) == comision


def test_pasivos_intereses_y_saldo():
    for esperado in EXP["pasivos"]:
        d = next(x for x in PASIVOS if x["id"] == esperado["id"])
        assert tiene_saldo(d) == esperado["tiene_saldo"], d["nombre"]
        assert operaciones.finanzas.estimar_intereses_pagados(d["monto_inicial"], d["saldo_actual"], d["tasa_ea"], d["cuota_mensual"]) == esperado["estimado"]
        assert operaciones.finanzas.intereses_pagados(d) == esperado["intereses"], d["nombre"]
    for args, esperado in EXP["estimar_extra"]:
        assert operaciones.finanzas.estimar_intereses_pagados(*args) == esperado, args


@pytest.mark.parametrize("caso", EXP["listar"], ids=lambda c: "-".join(map(str, c["args"])))
def test_listar_transacciones(caso):
    col, dir_, tipo, mes, cat = caso["args"]
    # la fixture es anterior a la paginación: se pide todo en una página
    r = listados.listar_transacciones(TXS, col, dir_, tipo, mes, cat, hoy=HOY, limite=len(TXS))
    obtenido = [t["id"] for t in r["items"]]
    assert sorted(obtenido) == sorted(caso["ids"])
    if col == "fecha":
        # dentro del día ahora manda el id y no la hora: de la fixture se compara solo el día
        def fechas_sin_legacy(ids):
            return [POR_ID[i]["fecha"][:10] for i in ids if i not in IDS_LEGACY]

        assert fechas_sin_legacy(obtenido) == fechas_sin_legacy(caso["ids"])
        return
    assert [i for i in obtenido if i not in IDS_LEGACY] == [i for i in caso["ids"] if i not in IDS_LEGACY]


def test_opciones_listado():
    r = listados.listar_transacciones(TXS, hoy=HOY)
    assert r["opciones"]["categorias"] == EXP["categorias_disponibles"]
    assert [m["value"] for m in r["opciones"]["meses"]] == EXP["meses_disponibles"]


def test_buckets_de_fecha():
    for tid, grupo in EXP["buckets"]:
        t = next(x for x in TXS if x["id"] == tid)
        assert listados.grupo_fecha(fechas.normalizar_fecha(t["fecha"]), HOY) == grupo, (tid, t["fecha"])
    for fecha, grupo in EXP["bucket_extra"]:
        assert listados.grupo_fecha(fecha, HOY) == grupo, fecha


def test_desactualizado_y_normalizar():
    vigentes = [caso for caso in EXP["stale"] if "/" not in caso[0]]
    for fecha, stale, _ in vigentes:
        assert es_desactualizado(fecha, HOY) == stale, fecha
    for entrada, esperado in EXP["norm_fecha"]:
        if "/" in entrada or entrada.startswith("05-03-2026"):
            continue
        assert fechas.normalizar_fecha(entrada) == esperado, entrada
    for fecha, _, norm in vigentes:
        assert fechas.normalizar_fecha(fecha) == norm


def test_orden_de_texto_como_icu():
    palabras = ["b", "Á", "a", "A", "á", "Z", "é", "e", "E", "Éxito", "exito", "ñ", "n", "o", "nz"]
    esperado = ["a", "A", "á", "Á", "b", "e", "E", "é", "exito", "Éxito", "n", "nz", "ñ", "o", "Z"]
    assert sorted(palabras, key=listados._clave_texto) == esperado
