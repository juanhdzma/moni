import { FormValor } from '@/controls/forms/FormValor'
import { previewValorInversion, valorarInversion } from '@/lib/api'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import type { Inversion } from '@/types'
import { useEditarInversion } from './openers'
import { TEXTOS } from '@/lib/textos'

export function ValorForm({ inv }: { inv: Inversion }) {
  const { cop } = useMoneda()
  const editar = useEditarInversion(inv)

  return (
    <FormValor
      panel={{ izquierda: { label: TEXTOS.inversion.ultimo_valor, valor: cop(inv.valor_actual) }, derecha: { label: TEXTOS.comun.invertido, valor: cop(inv.monto_invertido) } }}
      label={TEXTOS.inversion.label_nuevo_valor}
      variacion={{ id: 'inv-value-preview', idDelta: 'inv-delta', idTotal: 'inv-total-gain', labelTotal: TEXTOS.inversion.ganancia_total }}
      previsualizar={(nuevo) => previewValorInversion(inv.id, nuevo)}
      valorar={(body, o) => valorarInversion(inv.id, body, o)}
      onEdit={editar}
      editLabel={TEXTOS.inversion.titulo_edicion}
    />
  )
}
