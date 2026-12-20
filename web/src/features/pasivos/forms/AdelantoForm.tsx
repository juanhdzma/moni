import { useState } from 'react'
import { claseDeTono } from '@/components/tono'
import { Breakdown, BreakdownRow } from '@/controls/desglose/Breakdown'
import { MovimientoCampos } from '@/controls/forms/FormFields'
import { FormFooter } from '@/controls/forms/FormFooter'
import { ModalPanel } from '@/controls/forms/ModalPanel'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { adelantarPasivo, previewAdelanto } from '@/lib/api'
import { montoOpcional, parseMoney } from '@/lib/format'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useCamposMovimiento } from '@/shell/hooks/formulario/useCamposMovimiento'
import { useAccionModal } from '@/shell/hooks/acciones/useGuardar'
import { usePreview } from '@/shell/hooks/datos/usePreview'
import type { Pasivo, PasivoAdelanto } from '@/types'
import { FormModal } from '@/controls/forms/FormModal'
import { TEXTOS } from '@/lib/textos'

export function AdelantoForm({ d }: { d: Pasivo }) {
  const { cop } = useMoneda()
  const enviarAccion = useAccionModal()
  const t = TEXTOS.adelanto
  const tieneCupo = d.tiene_cupo
  const [monto, setMonto] = useState('')
  const [disponible, setDisponible] = useState('')
  const [saldoNuevoIn, setSaldoNuevoIn] = useState('')
  const campos = useCamposMovimiento()

  const montoV = parseMoney(monto)
  const saldoEscrito = tieneCupo ? disponible : saldoNuevoIn
  const saldoBody = (): Pick<PasivoAdelanto, 'nuevo_saldo' | 'disponible_nuevo'> =>
    tieneCupo ? { disponible_nuevo: parseMoney(disponible) } : { nuevo_saldo: parseMoney(saldoNuevoIn) }
  const hayDato = montoOpcional(saldoEscrito) !== undefined
  const preview = usePreview(hayDato ? `${montoV}:${saldoEscrito}` : null, () =>
    previewAdelanto(d.id, { monto: montoV, ...saldoBody() }),
  )
  const comision = preview?.comision ?? 0

  const save = async () => {
    const body: Pick<PasivoAdelanto, 'monto'> & Partial<PasivoAdelanto> = {
      monto: montoV,
      ...(hayDato && saldoBody()),
      ...campos.cuerpo(),
    }
    await enviarAccion((o) => adelantarPasivo(d.id, body, o))
  }

  return (
    <FormModal>
      <ModalPanel
        izquierda={{ label: d.frases.saldo_nota ?? t.label_debes, valor: d.frases.saldo_texto, clase: claseDeTono(d.frases.saldo_tono).texto }}
        derecha={d.frases.disponible_texto ? { label: t.label_disponible, valor: d.frases.disponible_texto } : undefined}
      />
      <MoneyField id="m-monto" label={t.label_monto} value={monto} onChange={setMonto} hint={t.hint_monto} />
      {tieneCupo ? (
        <MoneyField
          id="m-disponible-nuevo"
          label={t.label_disponible_nuevo}
          value={disponible}
          onChange={setDisponible}
          placeholder={t.placeholder_disponible_nuevo}
        />
      ) : (
        <MoneyField
          id="m-saldo-nuevo"
          label={t.label_saldo_nuevo}
          value={saldoNuevoIn}
          onChange={setSaldoNuevoIn}
          placeholder={t.placeholder_saldo_nuevo}
          conSigno
        />
      )}
      <Breakdown id="adelanto-breakdown" visible={preview !== null}>
        <BreakdownRow id="adelanto-pasivo" label={t.label_pasivo_total}>
          <span className="text-pasivos">{preview ? cop(preview.nuevo_saldo) : TEXTOS.sin_dato}</span>
        </BreakdownRow>
        {comision > 0 && (
          <BreakdownRow id="adelanto-comision" label={t.label_comision}>
            <span className="text-pasivos">{cop(comision)}</span>
          </BreakdownRow>
        )}
      </Breakdown>
      <MovimientoCampos campos={campos} fechaLabel={TEXTOS.fecha_opcional} notasPlaceholder={t.placeholder_notas} registrarLabel={t.label_registrar} />
      <FormFooter saveLabel={t.guardar} onSave={() => void save()} />
    </FormModal>
  )
}
