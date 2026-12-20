import { useState, type ComponentProps } from 'react'
import { BreakdownVariacion } from '@/controls/desglose/Breakdown'
import { FechaField } from '@/controls/forms/FormFields'
import { FormFooter } from '@/controls/forms/FormFooter'
import { FormModal } from '@/controls/forms/FormModal'
import { ModalPanel } from '@/controls/forms/ModalPanel'
import { MoneyField } from '@/controls/inputs/MoneyField'
import type { OpcionesMutacion } from '@/lib/api'
import { parseMoney } from '@/lib/format'
import { useAccionModal } from '@/shell/hooks/acciones/useGuardar'
import { usePreview } from '@/shell/hooks/datos/usePreview'
import type { PreviewValor } from '@/types'
import { TEXTOS } from '@/lib/textos'

type Variacion = Pick<ComponentProps<typeof BreakdownVariacion>, 'id' | 'idDelta' | 'idTotal' | 'labelTotal'>

interface Props {
  panel: ComponentProps<typeof ModalPanel>
  label: string
  variacion: Variacion
  previsualizar: (nuevo: number) => Promise<PreviewValor | null>
  valorar: (body: { nuevo_valor: number; fecha?: string }, opciones: OpcionesMutacion) => Promise<unknown>
  onEdit: () => void
  editLabel: string
}

export function FormValor({ panel, label, variacion, previsualizar, valorar, onEdit, editLabel }: Props) {
  const enviarAccion = useAccionModal()
  const [valor, setValor] = useState('')
  const [fecha, setFecha] = useState('')
  const nuevo = parseMoney(valor)
  const preview = usePreview(`${variacion.id}:${nuevo}`, () => previsualizar(nuevo))
  const save = () => void enviarAccion((o) => valorar({ nuevo_valor: nuevo, ...(fecha && { fecha }) }, o))

  return (
    <FormModal>
      <ModalPanel {...panel} />
      <MoneyField id="m-nuevo-valor" label={label} value={valor} onChange={setValor} />
      <BreakdownVariacion {...variacion} visible={preview !== null} preview={preview} />
      <FechaField id="m-fecha" label="Fecha de valoración (hoy si se omite)" value={fecha} onChange={setFecha} borrable />
      <FormFooter saveLabel={TEXTOS.comun.actualizar} onSave={save} onEdit={onEdit} editLabel={editLabel} />
    </FormModal>
  )
}
