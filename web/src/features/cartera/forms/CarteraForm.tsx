import { useState } from 'react'
import { FormFooter } from '@/controls/forms/FormFooter'
import { FormModal } from '@/controls/forms/FormModal'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { guardarCartera } from '@/lib/api'
import { entero, parseMoney } from '@/lib/format'
import { useGuardar } from '@/shell/hooks/acciones/useGuardar'
import { useMutations } from '@/shell/hooks/acciones/useMutations'
import { useEtiquetaMoneda } from '@/shell/hooks/datos/useMonedaCodigo'
import type { Cartera } from '@/types'

export function CarteraForm({ cartera }: { cartera: Cartera }) {
  const { accion } = useMutations()
  const guardar = useGuardar()
  const conMoneda = useEtiquetaMoneda()
  const [saldo, setSaldo] = useState(cartera.saldo > 0 ? entero(cartera.saldo) : '')
  const save = () => void guardar(() => accion((o) => guardarCartera(parseMoney(saldo), o)))

  return (
    <FormModal>
      <MoneyField id="m-saldo-cartera" label={conMoneda(cartera.label)} value={saldo} onChange={setSaldo} hint={cartera.ayuda} />
      <FormFooter saveLabel="Guardar" onSave={save} />
    </FormModal>
  )
}
