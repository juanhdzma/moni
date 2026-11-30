import { useState } from 'react'
import { FechaField, FechaNotas } from '@/controls/forms/FormFields'
import { FormFooter } from '@/controls/forms/FormFooter'
import { FormModal } from '@/controls/forms/FormModal'
import { CrearTxToggle } from '@/controls/inputs/OpcionesRegistro'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { NombreField } from '@/controls/inputs/NombreField'
import { entero, parseMoney, soloFecha } from '@/lib/format'
import { useGuardarEntidad } from '@/shell/hooks/acciones/useGuardarEntidad'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useEtiquetaMoneda } from '@/shell/hooks/datos/useMonedaCodigo'
import { useData } from '@/shell/providers/DataProvider'
import type { CobrarIn, PorCobrar } from '@/types'

export function PorCobrarForm({ fila, yaExistia = false }: { fila: PorCobrar | null; yaExistia?: boolean }) {
  const { hoy } = useData().estado
  const t = useMeta()?.textos.por_cobrar
  const conMoneda = useEtiquetaMoneda()
  const [esNuevo, setEsNuevo] = useState(!yaExistia)
  const { guardar, eliminar, esEdicion, etiquetaGuardar } = useGuardarEntidad('cobrar', {
    item: fila,
    mensajeEliminar: fila?.textos.confirmar_eliminar,
    conNuevo: (d) => ({ ...d, crear_tx: esNuevo }),
  })
  const [nombre, setNombre] = useState(fila?.nombre ?? '')
  const [prestado, setPrestado] = useState(fila ? entero(fila.monto_prestado) : '')
  const [saldo, setSaldo] = useState(fila ? entero(fila.saldo_actual) : '')
  const [fecha, setFecha] = useState(soloFecha(fila?.fecha) || hoy)
  const [fechaCobro, setFechaCobro] = useState(soloFecha(fila?.fecha_cobro) || '')
  const [notas, setNotas] = useState(fila?.notas ?? '')

  const save = async () => {
    const data: CobrarIn = {
      nombre: nombre.trim(),
      monto_prestado: parseMoney(prestado),
      fecha,
      fecha_cobro: fechaCobro,
      notas: notas.trim(),
      ...(saldo.trim() !== '' && { saldo_actual: parseMoney(saldo) }),
    }
    await guardar(data)
  }

  return (
    <FormModal>
      <NombreField value={nombre} onChange={setNombre} placeholder={t?.placeholder_nombre} />
      <MoneyField id="m-prestado" label={conMoneda(t?.label_monto_prestado)} value={prestado} onChange={setPrestado} />
      {esEdicion && <MoneyField id="m-saldo" label={conMoneda(t?.label_saldo)} value={saldo} onChange={setSaldo} hint={t?.hint_saldo} />}
      <FechaField id="m-fecha-prestamo" label={t?.label_fecha ?? ''} value={fecha} onChange={setFecha} type="date" />
      <FechaNotas
        fechaId="m-fecha-cobro"
        fechaType="date"
        fechaLabel={t?.label_fecha_cobro ?? ''}
        fecha={fechaCobro}
        onFecha={setFechaCobro}
        notas={notas}
        onNotas={setNotas}
        notasPlaceholder=""
      />
      {!esEdicion && <CrearTxToggle checked={esNuevo} onChange={setEsNuevo} />}
      <FormFooter saveLabel={etiquetaGuardar(t?.guardar)} onSave={() => void save()} onDelete={eliminar} />
    </FormModal>
  )
}
