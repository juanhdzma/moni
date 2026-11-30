from pydantic import BaseModel


class TextosRetiro(BaseModel):
    label_tipo: str
    label_monto_total: str
    hint_monto_total: str
    label_monto_parcial: str
    label_saldo_queda: str
    hint_saldo_queda: str
    label_fecha: str
    placeholder_notas: str
    guardar: str


class TextosAdelanto(BaseModel):
    label_debes: str
    label_disponible: str
    label_monto: str
    hint_monto: str
    label_disponible_nuevo: str
    placeholder_disponible_nuevo: str
    label_saldo_nuevo: str
    placeholder_saldo_nuevo: str
    label_pasivo_total: str
    label_comision: str
    label_fecha: str
    placeholder_notas: str
    label_registrar: str
    guardar: str


class TextosPago(BaseModel):
    label_saldo_pendiente: str
    label_cuota_mensual: str
    label_monto: str
    label_saldo_nuevo: str
    placeholder_saldo_nuevo: str
    label_capital: str
    label_intereses: str
    label_fecha: str
    label_editar: str


class TextosMaterializar(BaseModel):
    ayuda_monto: str
    guardar: str


class TextosActivo(BaseModel):
    placeholder_nombre: str
    label_valor_inicial_nuevo: str
    label_valor_inicial_edicion: str
    label_valor_actual: str
    placeholder_valor_actual: str
    label_fecha: str
    guardar: str


class TextosRegistro(BaseModel):
    titulo: str
    label_crear_tx: str
    hint_crear_tx: str
    label_registrar_tx: str
    hint_registrar_tx: str


class TextosPorCobrar(BaseModel):
    placeholder_nombre: str
    label_monto_prestado: str
    label_saldo: str
    hint_saldo: str
    label_fecha: str
    label_fecha_cobro: str
    label_notas: str
    label_monto_cobro: str
    label_monto_prestar: str
    label_fecha_movimiento: str
    guardar: str
    guardar_cobro: str
    guardar_prestar: str


class TextosCampos(BaseModel):
    label_nombre: str


class TextosPasivo(BaseModel):
    placeholder_nombre_tarjeta: str
    placeholder_nombre_prestamo: str
    label_monto_inicial: str
    label_monto_credito: str
    label_cupo: str
    label_franquicia: str
    label_pasivo_tarjeta: str
    label_saldo: str
    hint_pasivo_tarjeta: str
    label_tasa: str
    label_cuota_mensual: str
    label_fecha_inicio: str
    label_proxima_cuota: str


class TextosInversion(BaseModel):
    placeholder_nombre: str
    label_tipo: str
    label_monto_invertido: str
    label_valor_actual: str
    label_tasa: str
    label_pago: str
    label_dia_pago: str
    placeholder_dia_pago: str
    label_fecha_inicio: str
    label_mensual_esperado: str
    hint_rendimiento_esperado: str
    label_destino_rendimiento: str


class TextosNotificaciones(BaseModel):
    no_soportado: str
    como_funciona: str
    activar: str
    desactivar: str
    enviar_prueba: str
    activadas: str
    desactivadas: str
    prueba_enviada: str


class TextosTransacciones(BaseModel):
    titulo_panel: str
    boton_nuevo: str
    aria_filtros: str
    aria_mes: str
    aria_tipo: str
    aria_categoria: str
    todos_meses: str
    todos_tipos: str
    todas_categorias: str
    label_pagado_con: str
    sin_categorias: str


class TextosBackup(BaseModel):
    titulo: str
    exportar: str
    importar: str
    hint: str
    titulo_modal: str
    etiqueta_confirmar: str
    descripcion_confirmar: str
    archivo_invalido: str


class TextosPeligro(BaseModel):
    titulo: str
    boton: str
    nota: str
    titulo_modal: str
    etiqueta_confirmar: str
    descripcion_confirmar: str
    label_palabra: str
    error_palabra: str


class TextosSeguridad(BaseModel):
    sin_soporte: str
    confirmar_agregar: str
    passkey_activada: str
    passkey_eliminada: str
    sesion_revocada: str


class TextosMeta(BaseModel):
    moneda_codigo: str
    desactualizado: str
    retiro: TextosRetiro
    adelanto: TextosAdelanto
    pago: TextosPago
    materializar: TextosMaterializar
    activo: TextosActivo
    registro: TextosRegistro
    campos: TextosCampos
    por_cobrar: TextosPorCobrar
    pasivo: TextosPasivo
    inversion: TextosInversion
    notificaciones: TextosNotificaciones
    transacciones: TextosTransacciones
    backup: TextosBackup
    peligro: TextosPeligro
    seguridad: TextosSeguridad
