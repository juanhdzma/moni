import datetime

HOY = datetime.date(2026, 8, 15)


def tx(tipo, categoria, monto, fecha="2026-08-10", tarjeta_id=None, id=1, descripcion=""):
    return {
        "id": id,
        "tipo": tipo,
        "categoria": categoria,
        "monto": monto,
        "fecha": fecha,
        "tarjeta_id": tarjeta_id,
        "descripcion": descripcion,
    }


def pasivo(saldo_actual=0, cuota_mensual=0, es_tarjeta=False):
    return {
        "saldo_actual": saldo_actual,
        "cuota_mensual": cuota_mensual,
        "es_tarjeta": es_tarjeta,
        "vigente": es_tarjeta or saldo_actual >= 1,
    }


def inversion(valor_actual=0, monto_invertido=0, fecha_inicio=None):
    return {"valor_actual": valor_actual, "monto_invertido": monto_invertido, "fecha_inicio": fecha_inicio}


def activo(valor_actual=0):
    return {"valor_actual": valor_actual}


def estado(**kw):
    base = {"transacciones": [], "pasivos": [], "inversiones": [], "activos": []}
    base.update(kw)
    return base


def estado_completo():
    return estado(
        transacciones=[
            tx("ingreso", "Salario", 5_000_000, fecha="2026-07-10", id=1),
            tx("gasto", "Mercado", 300_000, fecha="2026-08-02", id=2),
            tx("gasto", "Ropa", 100_000, fecha="2026-08-04", tarjeta_id=1, id=3),
            tx("transfer", "Pago pasivo", 50_000, fecha="2026-08-05", id=4),
        ],
        pasivos=[pasivo(500_000, 50_000), pasivo(0.2, 9), pasivo(0, 70_000, es_tarjeta=True)],
        inversiones=[inversion(1_100_000, 1_000_000, "2026-05-01")],
        activos=[activo(2_000_000)],
    )
