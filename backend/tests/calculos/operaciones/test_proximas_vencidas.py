import datetime

from backend.calculos import operaciones as op

from ..helpers_calculos import D, pasivo, texto_de

HOY = D(2026, 8, 15)
AYER = (HOY - datetime.timedelta(days=1)).isoformat()


def _frase(**kw):
    return texto_de(op.armar_proximas(op.calcular_proximas_operaciones(kw.get("pasivos", []), [], [], HOY, kw.get("cobros", [])), HOY)["frase"])


def test_un_cobro_vencido_de_un_peso_no_cuenta_como_pago_vencido():
    cobro = {"id": 3, "nombre": "Ana", "saldo_actual": 1, "fecha_cobro": AYER}
    assert _frase(cobros=[cobro]).startswith("$0 por pagar")


def test_una_cuota_vencida_de_un_peso_si_cuenta_como_pago_vencido():
    frase = _frase(pasivos=[pasivo(1, "Carro", 100, 1, AYER)])
    assert frase.startswith("Tienes 1 pago vencido y $1 por pagar")
