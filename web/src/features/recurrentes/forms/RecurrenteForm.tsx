import { useState } from 'react'
import { Campo } from '@/controls/inputs/Campo'
import { FechaNotas } from '@/controls/forms/FormFields'
import { FormFooter } from '@/controls/forms/FormFooter'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { NombreField } from '@/controls/inputs/NombreField'
import { Select } from '@/controls/inputs/Select'
import { TipoToggle } from '@/controls/inputs/TipoToggle'
import { entero, parseMoney, soloFecha } from '@/lib/format'
import { useGuardarEntidad } from '@/shell/hooks/acciones/useGuardarEntidad'
import { useEtiquetaMoneda } from '@/shell/hooks/datos/useMonedaCodigo'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import type { Meta, RecIn, Recurrente, TipoRec } from '@/types'
import { FormModal } from '@/controls/forms/FormModal'

export function RecurrenteForm({ item }: { item: Recurrente | null }) {
  const meta = useMeta()
  return meta ? <RecurrenteCampos item={item} meta={meta} /> : null
}

function RecurrenteCampos({ item, meta }: { item: Recurrente | null; meta: Meta }) {
  const conMoneda = useEtiquetaMoneda()
  const { guardar, eliminar, etiquetaGuardar } = useGuardarEntidad('rec', { item, mensajeEliminar: item?.textos.confirmar_eliminar })
  const [nombre, setNombre] = useState(item?.nombre || '')
  const [tipo, setTipo] = useState<TipoRec>(item?.tipo ?? meta.defaults.tipo_tx)
  const [monto, setMonto] = useState(item ? entero(item.monto) : '')
  const [frecuencia, setFrecuencia] = useState<string>(item?.frecuencia || meta.defaults.frecuencia_recurrente)
  const [fecha, setFecha] = useState(soloFecha(item?.fecha_inicio))
  const [notas, setNotas] = useState(item?.notas || '')

  const save = async () => {
    const data: RecIn = {
      nombre: nombre.trim(),
      tipo,
      monto: parseMoney(monto),
      frecuencia: frecuencia as RecIn['frecuencia'],
      fecha_inicio: fecha,
      notas: notas.trim(),
    }
    await guardar(data)
  }

  return (
    <FormModal>
      <NombreField value={nombre} onChange={setNombre} placeholder="Ej. Netflix" />
      <TipoToggle
        value={tipo}
        opciones={meta.tipos_manuales}
        idPrefix="rt"
        onChange={setTipo}
      />
      <div className="form-row-2">
        <MoneyField id="m-monto" label={conMoneda('Monto')} value={monto} onChange={setMonto} />
        <Campo id="m-frecuencia" label="Frecuencia">
          <Select id="m-frecuencia" value={frecuencia} onChange={setFrecuencia} options={meta.frecuencias} />
        </Campo>
      </div>
      <FechaNotas fechaType="date" fechaLabel="Fecha inicio (opcional)" fecha={fecha} onFecha={setFecha} notas={notas} onNotas={setNotas} notasPlaceholder="" />
      <FormFooter saveLabel={etiquetaGuardar()} onSave={() => void save()} onDelete={eliminar} />
    </FormModal>
  )
}
