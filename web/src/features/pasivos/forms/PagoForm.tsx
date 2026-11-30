import { useState } from 'react'
import { claseDeTono } from '@/components/tono'
import { Breakdown, BreakdownRow } from '@/controls/desglose/Breakdown'
import { MovimientoCampos } from '@/controls/forms/FormFields'
import { FormFooter } from '@/controls/forms/FormFooter'
import { ModalPanel } from '@/controls/forms/ModalPanel'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { pagarPasivo, previewPago } from '@/lib/api'
import { entero, montoOpcional, parseMoney } from '@/lib/format'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useEtiquetaMoneda } from '@/shell/hooks/datos/useMonedaCodigo'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useCerrarYAbrir } from '@/shell/hooks/acciones/openers'
import { useCamposMovimiento } from '@/shell/hooks/formulario/useCamposMovimiento'
import { useMutations } from '@/shell/hooks/acciones/useMutations'
import { useGuardar } from '@/shell/hooks/acciones/useGuardar'
import { usePreview } from '@/shell/hooks/datos/usePreview'
import type { Pasivo, PasivoPago, ModoPago } from '@/types'
import { openPasivoFormById } from './openers'
import { FormModal } from '@/controls/forms/FormModal'
import { TEXTOS } from '@/lib/textos'

export function PagoForm({ d, modo }: { d: Pasivo; modo: ModoPago }) {
  const { cop } = useMoneda()
  const editar = useCerrarYAbrir((ctx) => openPasivoFormById(ctx, d.id))
  const guardar = useGuardar()
  const { accion } = useMutations()
  const meta = useMeta()
  const infoModo = meta?.modos_pago.find((m) => m.value === modo)
  const esTarjeta = meta?.clases_pasivo.find((c) => c.value === d.clase_pasivo)?.es_tarjeta
  const t = TEXTOS.pago
  const conMoneda = useEtiquetaMoneda()
  const sugerido = d.pago[modo]
  const [monto, setMonto] = useState(sugerido.monto === null ? '' : entero(sugerido.monto))
  const [saldoNuevo, setSaldoNuevo] = useState(sugerido.nuevo_saldo === null ? '' : entero(sugerido.nuevo_saldo))
  const campos = useCamposMovimiento()

  const total = parseMoney(monto)
  const saldoNuevoN = parseMoney(saldoNuevo)
  const saldoEscrito = montoOpcional(saldoNuevo) !== undefined
  const preview = usePreview(`${total}:${saldoEscrito ? saldoNuevoN : ''}`, () =>
    previewPago(d.id, { total_pagado: total, ...(saldoEscrito && { nuevo_saldo: saldoNuevoN }) }),
  )

  const save = async () => {
    await guardar(async () => {
      const body: PasivoPago = {
        ...(saldoEscrito && { nuevo_saldo: saldoNuevoN }),
        total_pagado: total,
        ...campos.cuerpo(),
        modo,
      }
      await accion((o) => pagarPasivo(d.id, body, o))
    })
  }

  return (
    <FormModal>
      <ModalPanel
        izquierda={{ label: d.frases.saldo_nota ?? t.label_saldo_pendiente, valor: d.frases.saldo_texto, clase: claseDeTono(d.frases.saldo_tono).texto }}
        derecha={{ label: t.label_cuota_mensual, valor: cop(d.cuota_mensual) }}
      />
      <MoneyField id="m-monto" label={conMoneda(t.label_monto)} value={monto} onChange={setMonto} hint={sugerido.hint} />
      <MoneyField id="m-saldo-nuevo" label={conMoneda(t.label_saldo_nuevo)} value={saldoNuevo} onChange={setSaldoNuevo} placeholder={t.placeholder_saldo_nuevo} conSigno={esTarjeta} />
      <Breakdown id="pay-breakdown" visible={preview !== null}>
        <BreakdownRow id="pay-capital" label={t.label_capital}>
          <span className="text-inversiones-text">{preview ? cop(preview.capital) : '—'}</span>
        </BreakdownRow>
        <BreakdownRow id="pay-intereses" label={t.label_intereses}>
          <span className="text-pasivos">{preview ? cop(preview.intereses) : '—'}</span>
        </BreakdownRow>
      </Breakdown>
      <MovimientoCampos
        campos={campos}
        fechaLabel={t.label_fecha}
        notasPlaceholder={infoModo?.placeholder_notas ?? ''}
      />
      <FormFooter
        saveLabel={infoModo?.label ?? ''}
        onSave={() => void save()}
        onEdit={editar}
        editLabel={TEXTOS.pasivo.titulo_edicion}
      />
    </FormModal>
  )
}
