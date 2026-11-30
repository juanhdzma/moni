// Generado por `npm run gen:types` con la respuesta de GET /api/meta. No lo edites a mano.
import type { Meta } from '@/types'

export const META: Meta = {
  "frecuencias": [
    {
      "value": "semanal",
      "label": "Semanal"
    },
    {
      "value": "mensual",
      "label": "Mensual"
    },
    {
      "value": "bimestral",
      "label": "Bimestral"
    },
    {
      "value": "trimestral",
      "label": "Trimestral"
    },
    {
      "value": "semestral",
      "label": "Semestral"
    },
    {
      "value": "anual",
      "label": "Anual"
    }
  ],
  "franquicias": [
    {
      "value": "Visa",
      "label": "Visa"
    },
    {
      "value": "Mastercard",
      "label": "Mastercard"
    },
    {
      "value": "Amex",
      "label": "Amex"
    },
    {
      "value": "Otra",
      "label": "Otra"
    },
    {
      "value": "",
      "label": "Ninguna"
    }
  ],
  "tipos_manuales": [
    {
      "value": "ingreso",
      "label": "Ingreso",
      "editable": true,
      "permite_tarjeta": false
    },
    {
      "value": "gasto",
      "label": "Gasto",
      "editable": true,
      "permite_tarjeta": true
    }
  ],
  "tipos_categoria": [
    {
      "value": "ingreso",
      "label": "Ingresos",
      "tono": "ingreso"
    },
    {
      "value": "gasto",
      "label": "Gastos",
      "tono": "gasto"
    },
    {
      "value": "transfer",
      "label": "Transferencias",
      "tono": "transfer"
    }
  ],
  "tipos_inversion": [
    {
      "value": "fija",
      "label": "Fija",
      "tono": "ingreso",
      "campos": [
        "tasa",
        "pago"
      ]
    },
    {
      "value": "variable",
      "label": "Variable",
      "tono": "gasto",
      "campos": []
    }
  ],
  "tipos_tasa": [
    {
      "value": "ea",
      "label": "EA"
    },
    {
      "value": "mv",
      "label": "MV"
    }
  ],
  "pagos_inversion": [
    {
      "value": "mensual",
      "label": "Mensual",
      "tono": "ingreso",
      "requiere_dia": true
    },
    {
      "value": "vencimiento",
      "label": "Al vencimiento",
      "tono": null,
      "requiere_dia": false
    }
  ],
  "clases_pasivo": [
    {
      "value": "prestamo",
      "label": "Préstamo",
      "es_tarjeta": false
    },
    {
      "value": "tarjeta",
      "label": "Tarjeta",
      "es_tarjeta": true
    }
  ],
  "modos_pago": [
    {
      "value": "cuota",
      "label": "Pagar cuota",
      "placeholder_notas": "Ej. Cuota #14"
    },
    {
      "value": "abono",
      "label": "Abonar",
      "placeholder_notas": "Ej. Abono extraordinario"
    },
    {
      "value": "liquidar",
      "label": "Liquidar",
      "placeholder_notas": "Liquidar el pasivo"
    }
  ],
  "tipos_retiro": [
    {
      "value": "total",
      "label": "Total",
      "tono": "ingreso",
      "pide_saldo_queda": false,
      "prellena_monto": true
    },
    {
      "value": "parcial",
      "label": "Parcial",
      "tono": null,
      "pide_saldo_queda": true,
      "prellena_monto": false
    }
  ],
  "destinos_rendimiento": [
    {
      "value": "cuenta",
      "label": "Me lo pagan",
      "tono": "ingreso",
      "hint": "Entra como ingreso a tu cartera. El valor de la inversión no cambia.",
      "capitaliza": false
    },
    {
      "value": "capitaliza",
      "label": "Capitaliza",
      "tono": null,
      "hint": "Sube el valor de la inversión. No entra plata a tu cartera.",
      "capitaliza": true
    }
  ],
  "series_evolucion": [
    {
      "value": "patrimonio",
      "label": "Patrimonio",
      "tono": "cartera"
    },
    {
      "value": "inversiones",
      "label": "Inversiones",
      "tono": "inversiones"
    }
  ],
  "columnas_transaccion": [
    {
      "label": "Fecha",
      "dir_defecto": -1,
      "oculta_en_movil": false,
      "col": "fecha",
      "ordenable": true
    },
    {
      "label": "Tipo",
      "dir_defecto": 1,
      "oculta_en_movil": true,
      "col": "tipo",
      "ordenable": true
    },
    {
      "label": "Categoría",
      "dir_defecto": 1,
      "oculta_en_movil": true,
      "col": "categoria",
      "ordenable": true
    },
    {
      "label": "Descripción",
      "dir_defecto": 1,
      "oculta_en_movil": false,
      "col": "descripcion",
      "ordenable": true
    },
    {
      "label": "Monto",
      "dir_defecto": -1,
      "oculta_en_movil": false,
      "col": "monto",
      "ordenable": true
    },
    {
      "label": "Método de pago",
      "dir_defecto": 1,
      "oculta_en_movil": false,
      "col": "metodo_pago",
      "ordenable": false
    }
  ],
  "periodos": {
    "gastos": [
      {
        "value": "1W",
        "label": "1S"
      },
      {
        "value": "1M",
        "label": "1M"
      },
      {
        "value": "3M",
        "label": "3M"
      },
      {
        "value": "6M",
        "label": "6M"
      },
      {
        "value": "1Y",
        "label": "1A"
      },
      {
        "value": "ALL",
        "label": "Todo"
      }
    ],
    "evolucion": [
      {
        "value": "3M",
        "label": "3M"
      },
      {
        "value": "6M",
        "label": "6M"
      },
      {
        "value": "1Y",
        "label": "1A"
      },
      {
        "value": "ALL",
        "label": "Todo"
      }
    ]
  },
  "defaults": {
    "frecuencia_recurrente": "mensual",
    "tipo_inversion": "fija",
    "pago_inversion": "vencimiento",
    "tipo_tasa": "ea",
    "clase_pasivo": "prestamo",
    "franquicia": "Visa",
    "tipo_retiro": "total",
    "tipo_tx": "gasto",
    "periodo_gastos": "1M",
    "periodo_evolucion": "6M",
    "serie_evolucion": "patrimonio",
    "orden_tx": {
      "col": "fecha",
      "dir": -1
    },
    "etiqueta_efectivo": "Efectivo / Débito"
  },
  "push": {
    "frase": "Aviso diario a las 8:00 de las cuotas, rendimientos, cobros y recurrentes que vencen hoy o mañana."
  },
  "limites": {
    "nombre": 40,
    "descripcion": 120,
    "notas": 200,
    "dia_pago_max": 31,
    "clave": 256,
    "categoria": 25
  },
  "truncate": {
    "palabra": "BORRAR"
  },
  "moneda": {
    "codigo": "COP",
    "simbolo": "$"
  },
  "textos": {
    "peligro": {
      "nota": "Esto borra permanentemente: pasivos, inversiones, bienes, recurrentes, préstamos por cobrar, transacciones, saldos de cartera, categorías y operaciones ocultas. Se conservan las suscripciones push. No se puede deshacer.",
      "descripcion_confirmar": "Esto borra permanentemente: pasivos, inversiones, bienes, recurrentes, préstamos por cobrar, transacciones, saldos de cartera, categorías y operaciones ocultas. Se conservan las suscripciones push. Esta acción no se puede deshacer.",
      "label_palabra": "Escribe BORRAR para confirmar",
      "error_palabra": "Escribe BORRAR (en mayúsculas) para confirmar"
    },
    "seguridad": {
      "confirmar_agregar": "Confirma con tu clave para activar la passkey en «{nombre}»."
    }
  },
  "dispositivo": "Este dispositivo",
  "entidades": [
    "transacciones",
    "pasivos",
    "inversiones",
    "activos",
    "recurrentes",
    "porCobrar",
    "categorias",
    "opsOcultas",
    "cartera",
    "intro"
  ],
  "entidades_del_bootstrap": [
    "activos",
    "inversiones",
    "categorias",
    "intro"
  ]
}
