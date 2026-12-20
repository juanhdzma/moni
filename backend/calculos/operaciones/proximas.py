import datetime
import re

from ..base.fechas import mes_corto, parse_fecha, texto_dias
from ..catalogo.constantes import ID_MAX, tiene_saldo
from ..base.errores import ErrorDeDominio
from ..base.formato import cop, frase, plural, signo_de, tono_de_valor
from .finanzas import proxima_fecha_del_dia, rendimiento_esperado
from .frecuencias import frecuencia_label, proxima_fecha_recurrente
from .sugerencias_pago import monto_cuota

PROX_OP_ADELANTE_DIAS = 45
PROX_OP_MAX_ITEMS = 20
PROX_OP_VISIBLES = 5


FUENTES_OPS = {"pasivo": "pasivos", "inversion": "inversiones", "recurrente": "recurrentes", "cobro": "por_cobrar"}
_CLAVE_OP_RE = re.compile(rf"^({'|'.join(FUENTES_OPS)}):(\d{{1,16}}):(\d{{4}}-\d{{2}}-\d{{2}})$")


TIPO_OP = {"pasivo": "Cuota", "inversion": "Rendimiento", "recurrente": "Recurrente", "cobro": "Cobro"}
TEXTO_SIN_FUENTE = "ya no existe"
TEXTO_VACIO_OCULTAS = "Ninguna operación oculta."


def texto_op_oculta(tipo: str, nombre: str | None, fecha: str) -> str:
    d = parse_fecha(fecha)
    legible = fecha if d is None else f"{d.day} {mes_corto(d.month)} {d.year}"
    return f"{TIPO_OP.get(tipo, tipo)} · {nombre or TEXTO_SIN_FUENTE} · {legible}"


def clave_op(tipo: str, fuente_id: int, fecha_iso: str) -> str:
    return f"{tipo}:{fuente_id}:{fecha_iso}"


def parse_clave(clave: str) -> tuple[str, int, str]:
    m = _CLAVE_OP_RE.match(clave or "")
    if not m or int(m.group(2)) > ID_MAX or parse_fecha(m.group(3)) is None:
        raise ErrorDeDominio("Operación inválida")
    return m.group(1), int(m.group(2)), m.group(3)


def _candidato(fecha: datetime.date, etiqueta: str, sub: str, monto: float, tipo: str, fuente_id: int) -> dict:
    iso = fecha.isoformat()
    return {
        "fecha": fecha,
        "fecha_iso": iso,
        "etiqueta": etiqueta,
        "sub": sub,
        "monto": monto,
        "tipo": tipo,
        "fuente_id": fuente_id,
        "clave": clave_op(tipo, fuente_id, iso),
    }


def calcular_proximas_operaciones(pasivos: list, inversiones: list, recurrentes: list, hoy: datetime.date, por_cobrar: list = ()) -> list[dict]:
    limite = hoy + datetime.timedelta(days=PROX_OP_ADELANTE_DIAS)
    ops = []

    for d in pasivos:
        if not (tiene_saldo(d) and d.get("proxima_cuota")):
            continue
        f = parse_fecha(d["proxima_cuota"])
        if f and f <= limite:
            ops.append(_candidato(f, d["nombre"], "Cuota pasivo", -monto_cuota(d["saldo_actual"], d["cuota_mensual"]), "pasivo", d["id"]))

    for i in inversiones:
        if not (i["tipo"] == "fija" and i.get("pago") == "mensual" and i.get("dia_pago") and i.get("tasa_ea")):
            continue
        f = proxima_fecha_del_dia(i["dia_pago"], hoy)
        ops.append(_candidato(f, i["nombre"], "Rendimiento", rendimiento_esperado(i), "inversion", i["id"]))

    for r in recurrentes:
        if not (r["activo"] and r.get("fecha_inicio")):
            continue
        f = proxima_fecha_recurrente(r["fecha_inicio"], r["frecuencia"], hoy)
        if f and f <= limite:
            monto = r["monto"] if r["tipo"] == "ingreso" else -r["monto"]
            ops.append(_candidato(f, r["nombre"], frecuencia_label(r["frecuencia"]), monto, "recurrente", r["id"]))

    for c in por_cobrar:
        if not (tiene_saldo(c) and c.get("fecha_cobro")):
            continue
        f = parse_fecha(c["fecha_cobro"])
        if f and f <= limite:
            ops.append(_candidato(f, c["nombre"], "Cobro pendiente", c["saldo_actual"], "cobro", c["id"]))

    return sorted(ops, key=lambda o: o["fecha"])


def _frase_proximas(vencidas: int, salen_total: float) -> dict:
    por_pagar = (cop(salen_total), "fuerte")
    alcance = ", contando solo el próximo pago de cada cosa."
    if vencidas:
        pagos = (plural(vencidas, "pago vencido", "pagos vencidos"), "negativo")
        return frase("Tienes ", pagos, " y ", por_pagar, f" por pagar en {PROX_OP_ADELANTE_DIAS} días{alcance}")
    return frase(por_pagar, f" por pagar en los próximos {PROX_OP_ADELANTE_DIAS} días{alcance}")


def sin_ocultas(candidatas: list[dict], ocultas: set[str]) -> list[dict]:
    return [c for c in candidatas if c["clave"] not in ocultas]


def en_ventana(candidatas: list[dict], hoy: datetime.date, dias: int) -> list[dict]:
    return [c for c in candidatas if hoy <= c["fecha"] <= hoy + datetime.timedelta(days=dias)]


def armar_proximas(candidatas: list[dict], hoy: datetime.date) -> dict:
    items = []
    for c in candidatas:
        dias = (c["fecha"] - hoy).days
        items.append(
            {
                "clave": c["clave"],
                "tipo": c["tipo"],
                "fuente_id": c["fuente_id"],
                "fecha": c["fecha_iso"],
                "dia": c["fecha"].day,
                "mes_corto": mes_corto(c["fecha"].month),
                "etiqueta": c["etiqueta"],
                "aria_omitir": f"No tomar esta vez: {c['etiqueta']}",
                "aria_registrar": f"Registrar: {c['etiqueta']}",
                "sub": c["sub"],
                "monto": c["monto"],
                "sin_monto": c["monto"] == 0,
                "monto_tono": tono_de_valor(c["monto"]),
                "monto_signo": signo_de(c["monto"]),
                "texto_dias": texto_dias(dias),
                "vencida": dias < 0,
            }
        )
    vencidas = sum(1 for i in items if i["vencida"] and i["monto"] <= 0)
    salen_total = sum(-i["monto"] for i in items if i["monto"] < 0)
    restantes = items[PROX_OP_VISIBLES:PROX_OP_MAX_ITEMS]
    return {
        "items": items[:PROX_OP_VISIBLES],
        "todas": items[:PROX_OP_MAX_ITEMS],
        "texto_ver_todas": f"Ver las {len(items[:PROX_OP_MAX_ITEMS])}" if restantes else None,
        "texto_ver_menos": "Ver menos" if restantes else None,
        "frase": _frase_proximas(vencidas, salen_total) if items else None,
        "texto_vacio": f"Sin operaciones en los próximos {PROX_OP_ADELANTE_DIAS} días.",
    }


def claves_vigentes(candidatas: list[dict]) -> set[str]:
    return {c["clave"] for c in candidatas}
