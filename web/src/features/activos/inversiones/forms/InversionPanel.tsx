import { ModalPanel } from '@/controls/forms/ModalPanel'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import type { Inversion } from '@/types'
import { TEXTOS } from '@/lib/textos'

export function InversionPanel({ inv }: { inv: Inversion }) {
  const { cop } = useMoneda()
  return (
    <ModalPanel
      izquierda={{ label: TEXTOS.valor_actual, valor: cop(inv.valor_actual), clase: 'text-inversiones-text' }}
      derecha={{ label: TEXTOS.comun.invertido, valor: cop(inv.monto_invertido) }}
    />
  )
}
