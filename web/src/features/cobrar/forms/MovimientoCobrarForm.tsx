import { useState } from 'react'
import { MovimientoCampos } from '@/controls/forms/FormFields'
import { FormFooter } from '@/controls/forms/FormFooter'
import { FormModal } from '@/controls/forms/FormModal'
import { ModalPanel } from '@/controls/forms/ModalPanel'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { prestarMas, registrarCobro } from '@/lib/api'
import { parseMoney } from '@/lib/format'
import { useGuardar } from '@/shell/hooks/acciones/useGuardar'
import { useMutations } from '@/shell/hooks/acciones/useMutations'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useEtiquetaMoneda } from '@/shell/hooks/datos/useMonedaCodigo'
import { useCamposMovimiento } from '@/shell/hooks/formulario/useCamposMovimiento'
import type { PorCobrar } from '@/types'

export function MovimientoCobrarForm({ fila, modo }: { fila: PorCobrar; modo: 'cobro' | 'prestar' }) {
  const { cop } = useMoneda()
  const { accion } = useMutations()
  const guardar = useGuardar()
  const conMoneda = useEtiquetaMoneda()
  const t = useMeta()?.textos.por_cobrar
  const campos = useCamposMovimiento()
  const [monto, setMonto] = useState('')
  const esCobro = modo === 'cobro'

  const save = async () => {
    const body = { monto: parseMoney(monto), ...campos.cuerpo() }
    const enviar = esCobro ? registrarCobro : prestarMas
    await guardar(() => accion((o) => enviar(fila.id, body, o)))
  }

  return (
    <FormModal>
      <ModalPanel izquierda={{ label: t?.label_saldo ?? '', valor: cop(fila.saldo_actual), clase: 'text-inversiones-text' }} />
      <MoneyField id="m-monto" label={conMoneda(esCobro ? t?.label_monto_cobro : t?.label_monto_prestar)} value={monto} onChange={setMonto} />
      <MovimientoCampos campos={campos} fechaLabel={t?.label_fecha_movimiento ?? ''} notasPlaceholder="" />
      <FormFooter saveLabel={(esCobro ? t?.guardar_cobro : t?.guardar_prestar) ?? ''} onSave={() => void save()} />
    </FormModal>
  )
}
