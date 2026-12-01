import { FormValor } from '@/controls/forms/FormValor'
import { previewValorInversion, valorarInversion } from '@/lib/api'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import type { Inversion } from '@/types'
import { useEditarInversion } from './openers'

export function ValorForm({ inv }: { inv: Inversion }) {
  const { cop } = useMoneda()
  const editar = useEditarInversion(inv)

  return (
    <FormValor
      panel={{ izquierda: { label: 'Último valor', valor: cop(inv.valor_actual) }, derecha: { label: 'Invertido', valor: cop(inv.monto_invertido) } }}
      label="Nuevo valor total"
      variacion={{ id: 'inv-value-preview', idDelta: 'inv-delta', idTotal: 'inv-total-gain', labelTotal: 'Ganancia total vs invertido' }}
      previsualizar={(nuevo) => previewValorInversion(inv.id, nuevo)}
      valorar={(body, o) => valorarInversion(inv.id, body, o)}
      onEdit={editar}
      editLabel="Editar inversión"
    />
  )
}
