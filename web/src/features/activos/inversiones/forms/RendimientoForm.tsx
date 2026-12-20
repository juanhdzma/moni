import { useState } from 'react'
import { registrarRendimiento } from '@/lib/api'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { entero, parseMoney } from '@/lib/format'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import type { InvRendimiento, Inversion } from '@/types'
import { MovimientoCampos } from '@/controls/forms/FormFields'
import { FormFooter } from '@/controls/forms/FormFooter'
import { ModalPanel } from '@/controls/forms/ModalPanel'
import { TipoToggle } from '@/controls/inputs/TipoToggle'
import { useEditarInversion } from './openers'
import { useCamposMovimiento } from '@/shell/hooks/formulario/useCamposMovimiento'
import { useAccionModal } from '@/shell/hooks/acciones/useGuardar'
import { FormModal } from '@/controls/forms/FormModal'
import { TEXTOS } from '@/lib/textos'

export function RendimientoForm({ inv }: { inv: Inversion }) {
  const { cop } = useMoneda()
  const enviarAccion = useAccionModal()
  const editar = useEditarInversion(inv)
  const meta = useMeta()
  const t = TEXTOS.inversion
  const destinos = meta.destinos_rendimiento
  const expected = inv.rendimiento_esperado ?? 0
  const [monto, setMonto] = useState(expected ? entero(expected) : '')
  const [eleccion, setEleccion] = useState<string | null>(null)
  const destino = destinos.find((d) => (eleccion === null ? d.capitaliza === inv.capitaliza_default : d.value === eleccion))
  const capitaliza = destino?.capitaliza ?? inv.capitaliza_default
  const campos = useCamposMovimiento()

  const save = async () => {
    const body: InvRendimiento = {
      monto: parseMoney(monto),
      capitaliza,
      ...campos.cuerpo(),
      ...(capitaliza && { registrar_tx: false }),
    }
    await enviarAccion((o) => registrarRendimiento(inv.id, body, o))
  }

  return (
    <FormModal>
      <ModalPanel
        izquierda={{ label: TEXTOS.valor_actual, valor: cop(inv.valor_actual), clase: 'text-inversiones-text' }}
        derecha={
          inv.texto_tasa
            ? {
                label: t.label_mensual_esperado,
                valor: cop(expected),
                clase: 'text-inversiones-text',
                detalle: inv.texto_tasa,
              }
            : undefined
        }
      />
      <MoneyField
        id="m-monto"
        label={TEXTOS.inversion.label_monto_rendimiento}
        value={monto}
        onChange={setMonto}
        hint={expected ? t.hint_rendimiento_esperado : undefined}
      />
      <TipoToggle
        label={t.label_destino_rendimiento}
        value={destino?.value ?? ''}
        opciones={destinos}
        ids={{ cuenta: 'rend-cuenta', capitaliza: 'rend-capitaliza' }}
        hintId="rend-hint"
        hint={destino?.hint}
        onChange={setEleccion}
      />
      <MovimientoCampos campos={campos} fechaLabel={TEXTOS.fecha_opcional} notasPlaceholder={TEXTOS.inversion.placeholder_notas_rendimiento} conRegistrar={!capitaliza} />
      <FormFooter saveLabel={TEXTOS.comun.registrar} onSave={() => void save()} onEdit={editar} editLabel={TEXTOS.inversion.titulo_edicion} />
    </FormModal>
  )
}
