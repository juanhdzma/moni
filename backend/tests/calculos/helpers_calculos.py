import datetime

import pytest

from backend.calculos.base.errores import ErrorDeDominio

D = datetime.date
HOY = D(2026, 8, 15)


def fecha(s):
    return D.fromisoformat(s)


def tx(tipo, categoria, monto, fecha="2026-08-10", tarjeta_id=None, id=1, descripcion="", **kw):
    return {
        "id": id,
        "tipo": tipo,
        "categoria": categoria,
        "monto": monto,
        "fecha": fecha,
        "tarjeta_id": tarjeta_id,
        "descripcion": descripcion,
        **kw,
    }


def pasivo(id=1, nombre="Pasivo", saldo_actual=100, cuota_mensual=10, proxima_cuota="", **kw):
    return {"id": id, "nombre": nombre, "saldo_actual": saldo_actual, "cuota_mensual": cuota_mensual,
            "proxima_cuota": proxima_cuota, "monto_inicial": 1000, "total_intereses": 0, "tasa_ea": 0, **kw}


def pasivo_derivado(saldo_actual=0, cuota_mensual=0, es_tarjeta=False):
    return pasivo(saldo_actual=saldo_actual, cuota_mensual=cuota_mensual, es_tarjeta=es_tarjeta,
                  vigente=es_tarjeta or saldo_actual >= 1)


def inversion(id=1, nombre="Inv", **kw):
    return {"id": id, "nombre": nombre, "tipo": "fija", "pago": "mensual", "dia_pago": 20, "tasa_ea": 12,
            "monto_invertido": 1_000_000, "valor_actual": 1_000_000, **kw}


def inversion_valorada(valor_actual=0, monto_invertido=0, fecha_inicio=None):
    return inversion(valor_actual=valor_actual, monto_invertido=monto_invertido, fecha_inicio=fecha_inicio)


def recurrente(id=1, nombre="Rec", **kw):
    return {"id": id, "nombre": nombre, "tipo": "gasto", "monto": 100, "frecuencia": "mensual",
            "fecha_inicio": "2026-01-18", "activo": 1, **kw}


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
        pasivos=[pasivo_derivado(500_000, 50_000), pasivo_derivado(0.2, 9), pasivo_derivado(0, 70_000, es_tarjeta=True)],
        inversiones=[inversion_valorada(1_100_000, 1_000_000, "2026-05-01")],
        activos=[activo(2_000_000)],
    )


def mensaje_de_error(fn, *args, **kw):
    with pytest.raises(ErrorDeDominio) as e:
        fn(*args, **kw)
    return e.value.mensaje, e.value.status


def prestamo(saldo):
    return {"nombre": "P", "es_tarjeta": 0, "saldo_actual": saldo, "proxima_cuota": "", "dia_cuota": None, "cupo": 0}


def texto_de(frase: dict) -> str:
    return "".join(p["texto"] for p in frase["partes"])
