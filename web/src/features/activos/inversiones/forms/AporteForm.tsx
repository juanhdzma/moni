import { useState } from 'react'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { aportarInversion, previewAporte } from '@/lib/api'
import { entero, parseMoney } from '@/lib/format'
import { useCamposMovimiento } from '@/shell/hooks/formulario/useCamposMovimiento'
import type { InvAporte, Inversion } from '@/types'
import { MovimientoCampos } from '@/controls/forms/FormFields'
import { FormFooter } from '@/controls/forms/FormFooter'
import { InversionPanel } from './InversionPanel'
import { useAccionModal } from '@/shell/hooks/acciones/useGuardar'
import { usePreview } from '@/shell/hooks/datos/usePreview'
import { FormModal } from '@/controls/forms/FormModal'
import { TEXTOS } from '@/lib/textos'

export function AporteForm({ inv }: { inv: Inversion }) {
  const enviarAccion = useAccionModal()
  const [monto, setMonto] = useState('')
  const [nuevoValor, setNuevoValor] = useState('')
  const campos = useCamposMovimiento()

  const aporteVal = parseMoney(monto)
  const estimado = usePreview(`a:${aporteVal}`, () => previewAporte(inv.id, aporteVal))

  const save = async () => {
    const body: InvAporte = {
      monto: parseMoney(monto),
      ...(nuevoValor ? { nuevo_valor: parseMoney(nuevoValor) } : {}),
      ...campos.cuerpo(),
    }
    await enviarAccion((o) => aportarInversion(inv.id, body, o))
  }

  return (
    <FormModal>
      <InversionPanel inv={inv} />
      <MoneyField id="m-monto" label={TEXTOS.inversion.label_monto_aporte} value={monto} onChange={setMonto} />
      <MoneyField
        id="m-nuevo-valor"
        label={TEXTOS.inversion.label_nuevo_valor_aporte}
        value={nuevoValor}
        onChange={setNuevoValor}
        placeholder={entero(estimado?.nuevo_valor_estimado ?? inv.valor_actual)}
        hint={estimado?.texto_estimado}
        hintId="add-more-hint"
      />
      <MovimientoCampos campos={campos} fechaLabel={TEXTOS.fecha_opcional} notasPlaceholder={TEXTOS.inversion.placeholder_notas_aporte} />
      <FormFooter saveLabel={TEXTOS.inversion.guardar_aporte} onSave={() => void save()} />
    </FormModal>
  )
}
