import { Variacion } from '@/components/Monto'
import { FormValor } from '@/controls/forms/FormValor'
import { previewValorActivo, valorarActivo } from '@/lib/api'
import { TEXTOS } from '@/lib/textos'
import { useCerrarYAbrir } from '@/shell/hooks/acciones/openers'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import type { Activo } from '@/types'
import { openActivoFormById } from './openers'

export function ActivoValorForm({ activo: a }: { activo: Activo }) {
  const { cop } = useMoneda()
  const editar = useCerrarYAbrir((ctx) => openActivoFormById(ctx, a.id))

  return (
    <FormValor
      panel={{ izquierda: { label: TEXTOS.valor_actual, valor: cop(a.valor_actual) }, derecha: { label: TEXTOS.activo.vs_precio_inicial, valor: <Variacion valor={a.cambio} tono={a.cambio_tono} signo={a.cambio_signo} porcentaje={a.cambio_pct} /> } }}
      label={TEXTOS.activo.label_nuevo_valor}
      variacion={{ id: 'activo-update-preview', idDelta: 'activo-delta', idTotal: 'activo-total', labelTotal: TEXTOS.activo.variacion_vs_inicial }}
      previsualizar={(nuevo) => previewValorActivo(a.id, nuevo)}
      valorar={(body, o) => valorarActivo(a.id, body, o)}
      onEdit={editar}
      editLabel={TEXTOS.activo.titulo_edicion}
    />
  )
}
