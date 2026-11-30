from dataclasses import dataclass
from typing import Optional

from ..catalogo.constantes import CATEGORIAS_SISTEMA, SALDO_MINIMO, SALDO_PRESTAMO_NEGATIVO
from ..base.errores import ErrorDeDominio
from ..base.fechas import parse_fecha, sumar_meses
from ..base.numeros import pesos
from . import asientos, textos
from .finanzas import comision_adelanto, desglose_pago
from .frases_pasivo import descripcion_credito, descripcion_pago


def validar_retiro(valor_actual: float, tipo: str, monto: float, saldo_queda: Optional[float]) -> None:
    def rechazar(mensaje: str):
        raise ErrorDeDominio(mensaje, 422)

    if monto > valor_actual:
        rechazar("El monto retirado no puede superar el valor actual")
    if tipo == "total":
        return
    if saldo_queda is None:
        rechazar("Ingresa el saldo que queda en el fondo")
    if saldo_queda < SALDO_MINIMO:
        rechazar("Para retirar todo el valor usa el retiro total")
    if monto + saldo_queda > valor_actual:
        rechazar("El monto retirado más el saldo que queda no puede superar el valor actual")


def invertido_tras_retiro(valor_actual: float, monto_invertido: float, monto: float) -> float:
    restante = pesos(monto_invertido * (1 - monto / valor_actual))
    return max(float(SALDO_MINIMO), restante)


def valor_estimado_tras_aporte(valor_actual: float, monto: float) -> float:
    return valor_actual + monto


def preview_aporte(valor_actual: float, monto: float) -> Optional[dict]:
    if not monto:
        return None
    estimado = valor_estimado_tras_aporte(valor_actual, monto)
    return {"nuevo_valor_estimado": estimado, "texto_estimado": textos.texto_estimado_aporte(estimado)}


def validar_pago(saldo_actual: float, nuevo_saldo: float, liquidar: bool = False) -> None:
    if nuevo_saldo > saldo_actual:
        raise ErrorDeDominio("El saldo después del pago no puede superar el saldo actual")
    if liquidar and nuevo_saldo != 0:
        raise ErrorDeDominio("Para liquidar, el saldo después del pago debe ser 0")


def validar_coherencia_pago(saldo_actual: float, nuevo_saldo: float, total_pagado: float, liquidar: bool) -> None:
    if nuevo_saldo <= 0 and saldo_actual > total_pagado and not liquidar:
        raise ErrorDeDominio("Pagar menos que el saldo y dejarlo en 0 solo se admite al liquidar", 422)


def validar_saldo_negativo(es_tarjeta: bool, nuevo_saldo: float) -> None:
    if nuevo_saldo < 0 and not es_tarjeta:
        raise ErrorDeDominio(SALDO_PRESTAMO_NEGATIVO, 422)


def validar_adelanto(es_tarjeta: bool, saldo_actual: float, nuevo_saldo: float, monto: float) -> None:
    if not es_tarjeta:
        raise ErrorDeDominio("Solo las tarjetas admiten adelantos")
    if nuevo_saldo < saldo_actual:
        raise ErrorDeDominio("El saldo después del adelanto no puede ser menor al saldo actual")
    if pesos(nuevo_saldo - saldo_actual) < monto:
        raise ErrorDeDominio("El saldo de la tarjeta debe subir al menos lo que recibes")


def preview_adelanto(
    pasivo: dict, monto: float, nuevo_saldo: Optional[float], disponible_nuevo: Optional[float]
) -> dict:
    nuevo = saldo_tras_adelanto(pasivo["cupo"], nuevo_saldo, disponible_nuevo)
    return {"nuevo_saldo": nuevo, "comision": comision_adelanto(pasivo["saldo_actual"], monto, nuevo)}


def sumar_un_mes(fecha: str, dia: Optional[int] = None) -> str:
    d = parse_fecha(fecha)
    if d is None:
        raise ErrorDeDominio(f"Fecha inválida: {fecha}")
    return sumar_meses(d, 1, dia or d.day).isoformat()


def proxima_cuota_tras_pago(
    es_tarjeta: bool, proxima_cuota: Optional[str], nuevo_saldo: float, avanzar_cuota: bool,
    dia_cuota: Optional[int] = None,
) -> Optional[str]:
    if es_tarjeta or not proxima_cuota:
        return None
    if nuevo_saldo <= 0:
        return ""
    return sumar_un_mes(proxima_cuota, dia_cuota) if avanzar_cuota else None


@dataclass(frozen=True)
class PagoAplicado:
    saldo_actual: float
    intereses: float
    proxima_cuota: Optional[str]
    tx: dict


def aplicar_pago(
    pasivo: dict, *, total_pagado: float, nuevo_saldo: float, avanzar_cuota: bool,
    fecha: str, notas: str, liquidar: bool = False,
) -> PagoAplicado:
    if pasivo["es_tarjeta"] and avanzar_cuota:
        raise ErrorDeDominio("Las tarjetas no tienen cuota: usa Abonar o Liquidar", 422)
    validar_pago(pasivo["saldo_actual"], nuevo_saldo, liquidar)
    validar_saldo_negativo(bool(pasivo["es_tarjeta"]), nuevo_saldo)
    validar_coherencia_pago(pasivo["saldo_actual"], nuevo_saldo, total_pagado, liquidar)
    desglose = desglose_pago(pasivo["saldo_actual"], total_pagado, nuevo_saldo)
    return PagoAplicado(
        saldo_actual=pesos(nuevo_saldo),
        intereses=pesos(desglose["intereses"]),
        proxima_cuota=proxima_cuota_tras_pago(
            bool(pasivo["es_tarjeta"]), pasivo["proxima_cuota"], nuevo_saldo, avanzar_cuota, pasivo.get("dia_cuota")
        ),
        tx={
            "fecha": fecha, "tipo": "transfer", "categoria": CATEGORIAS_SISTEMA["transfer"]["pago_pasivo"],
            "descripcion": descripcion_pago(
                pasivo["nombre"], desglose["capital"], desglose["intereses"],
                "liquidar" if liquidar else "cuota" if avanzar_cuota else "abono",
            ),
            "monto": total_pagado, "notas": notas,
            "costo": pesos(total_pagado - (pasivo["saldo_actual"] - nuevo_saldo)),
        },
    )


def saldo_tras_adelanto(
    cupo: Optional[float], nuevo_saldo: Optional[float], disponible_nuevo: Optional[float]
) -> float:
    if nuevo_saldo is not None:
        return nuevo_saldo
    if not cupo:
        raise ErrorDeDominio("La tarjeta no tiene cupo definido")
    return cupo - disponible_nuevo


def tx_credito_recibido(pasivo: dict) -> dict:
    return {
        "fecha": pasivo["fecha_inicio"], "tipo": "ingreso", "categoria": CATEGORIAS_SISTEMA["ingreso"]["credito_recibido"],
        "descripcion": descripcion_credito(pasivo["nombre"]),
        "monto": pasivo["monto_inicial"] or pasivo["saldo_actual"], "notas": "",
    }


def validar_cambio_de_tipo(es_tarjeta_actual: bool, es_tarjeta_nuevo: bool, tiene_tx_ligadas: bool) -> None:
    if es_tarjeta_actual != es_tarjeta_nuevo and tiene_tx_ligadas:
        raise ErrorDeDominio("No se puede cambiar el tipo de un pasivo que tiene movimientos ligados")


@dataclass(frozen=True)
class CambioInversion:
    cambios: dict
    tx: Optional[dict] = None
    borrar: bool = False


def aplicar_valor(nuevo_valor: float, fecha: str) -> dict:
    return {"valor_actual": nuevo_valor, "valor_actualizado_en": fecha}


def aplicar_rendimiento(
    inv: dict, monto: float, fecha: str, notas: str, capitaliza: bool, registrar_tx: bool
) -> CambioInversion:
    if capitaliza:
        return CambioInversion(aplicar_valor(pesos(inv["valor_actual"] + monto), fecha))
    tx = asientos.tx_rendimiento(inv["nombre"], monto, fecha, notas) if registrar_tx else None
    return CambioInversion({}, tx)


def aplicar_aporte(
    inv: dict, monto: float, nuevo_valor: Optional[float], fecha: str, notas: str, registrar_tx: bool
) -> CambioInversion:
    if nuevo_valor is None:
        nuevo_valor = pesos(valor_estimado_tras_aporte(inv["valor_actual"], monto))
    cambios = {"monto_invertido": pesos(inv["monto_invertido"] + monto), **aplicar_valor(nuevo_valor, fecha)}
    tx = asientos.tx_aporte(inv["nombre"], monto, fecha, notas) if registrar_tx else None
    return CambioInversion(cambios, tx)


def aplicar_retiro(
    inv: dict, tipo: str, monto: float, saldo_queda: Optional[float], fecha: str, notas: str, registrar_tx: bool
) -> CambioInversion:
    validar_retiro(inv["valor_actual"], tipo, monto, saldo_queda)
    if tipo == "total":
        prefijo, cambios, borrar = "retiro_total", {}, True
    else:
        prefijo, borrar = "retiro_parcial", False
        cambios = {
            "valor_actual": saldo_queda,
            "monto_invertido": invertido_tras_retiro(inv["valor_actual"], inv["monto_invertido"], monto),
            "valor_actualizado_en": fecha,
        }
    tx = asientos.tx_retiro(prefijo, inv["nombre"], monto, fecha, notas) if registrar_tx else None
    return CambioInversion(cambios, tx, borrar)


# editar el monto mueve la cartera pero no la deuda: pagar de más cuesta, recibir de más descuenta costo
_SIGNO_COSTO = {
    ("transfer", CATEGORIAS_SISTEMA["transfer"]["pago_pasivo"]): 1,
    ("ingreso", CATEGORIAS_SISTEMA["ingreso"]["avance_tarjeta"]): -1,
}


def costo_tras_editar(anterior: dict, datos: dict) -> float:
    naturaleza = (anterior["tipo"], anterior["categoria"])
    if naturaleza != (datos["tipo"], datos["categoria"]):
        return 0
    return pesos(anterior["costo"] + _SIGNO_COSTO.get(naturaleza, 0) * (datos["monto"] - anterior["monto"]))


def alternar_activo(rec: dict) -> bool:
    return not rec["activo"]
