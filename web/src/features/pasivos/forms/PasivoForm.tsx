import { useState } from 'react'
import { CrearTxToggle } from '@/controls/inputs/OpcionesRegistro'
import { Campo } from '@/controls/inputs/Campo'
import { DatePicker } from '@/controls/inputs/DatePicker'
import { FormFooter } from '@/controls/forms/FormFooter'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { NombreField } from '@/controls/inputs/NombreField'
import { Select } from '@/controls/inputs/Select'
import { TasaField } from '@/controls/inputs/TasaField'
import { TipoToggle } from '@/controls/inputs/TipoToggle'
import { entero, parseMoney, soloFecha } from '@/lib/format'
import { useGuardarEntidad } from '@/shell/hooks/acciones/useGuardarEntidad'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useEtiquetaMoneda } from '@/shell/hooks/datos/useMonedaCodigo'
import type { Pasivo, PasivoIn, TasaTipo } from '@/types'
import { FormModal } from '@/controls/forms/FormModal'

export function PasivoForm({ d, yaExistia = false }: { d: Pasivo | null; yaExistia?: boolean }) {
  const meta = useMeta()
  const t = meta?.textos.pasivo
  const conMoneda = useEtiquetaMoneda()
  const { guardar, eliminar, esEdicion: isEdit, etiquetaGuardar } = useGuardarEntidad('pasivo', {
    item: d,
    mensajeEliminar: d?.frases.confirmar_eliminar,
    conNuevo: (data) => ({ ...data, crear_tx: esNueva }),
  })
  const [claseSel, setClaseSel] = useState<NonNullable<PasivoIn['clase_pasivo']> | null>(null)
  const clase = claseSel ?? d?.clase_pasivo ?? meta?.defaults.clase_pasivo ?? ''
  const esTarjeta = meta?.clases_pasivo.find((c) => c.value === clase)?.es_tarjeta ?? false
  const [nombre, setNombre] = useState(d?.nombre || '')
  const [montoIni, setMontoIni] = useState(d ? entero(d.monto_inicial) : '')
  const [cupo, setCupo] = useState(d ? entero(d.cupo) : '')
  const [franquicia, setFranquicia] = useState<string | null>(d?.franquicia || null)
  const [saldo, setSaldo] = useState(d ? entero(d.saldo_actual) : '')
  const [tasa, setTasa] = useState(d?.tasa_ea ? String(d.tasa_ea) : '')
  const [tipoTasa, setTipoTasa] = useState<TasaTipo | ''>(meta?.defaults.tipo_tasa ?? '')
  const [cuota, setCuota] = useState(d ? entero(d.cuota_mensual) : '')
  const [fechaIni, setFechaIni] = useState(soloFecha(d?.fecha_inicio))
  const [proxima, setProxima] = useState(soloFecha(d?.proxima_cuota))
  const [esNueva, setEsNueva] = useState(!yaExistia)

  const franquiciaActual = franquicia ?? meta?.defaults.franquicia ?? ''
  const tasaVal = parseFloat(tasa) || 0
  const tasaNoDefault = tasaVal > 0 && tipoTasa !== meta?.defaults.tipo_tasa

  const save = async () => {
    const data: PasivoIn = {
      nombre: nombre.trim(),
      monto_inicial: parseMoney(montoIni),
      saldo_actual: parseMoney(saldo),
      tasa_ea: tasaVal,
      cuota_mensual: parseMoney(cuota),
      fecha_inicio: fechaIni,
      proxima_cuota: proxima,
      clase_pasivo: clase || undefined,
      cupo: parseMoney(cupo),
      franquicia: franquiciaActual as PasivoIn['franquicia'],
      ...(tasaNoDefault && tipoTasa && { tasa_tipo: tipoTasa }),
    }
    await guardar(data)
  }

  return (
    <FormModal>
      <TipoToggle value={clase} opciones={meta?.clases_pasivo ?? []} onChange={setClaseSel} />
      <NombreField value={nombre} onChange={setNombre} placeholder={esTarjeta ? t?.placeholder_nombre_tarjeta : t?.placeholder_nombre_prestamo} />
      {!esTarjeta && (
        <div id="wrap-monto-ini">
          <MoneyField id="m-monto-ini" label={conMoneda(isEdit ? t?.label_monto_inicial : t?.label_monto_credito)} value={montoIni} onChange={setMontoIni} />
        </div>
      )}
      {esTarjeta && (
        <div id="wrap-cupo">
          <MoneyField id="m-cupo" label={conMoneda(t?.label_cupo)} value={cupo} onChange={setCupo} />
          <Campo id="m-franquicia" label={t?.label_franquicia ?? ''}>
            <Select id="m-franquicia" value={franquiciaActual} onChange={setFranquicia} options={meta?.franquicias ?? []} />
          </Campo>
        </div>
      )}
      <MoneyField
        id="m-saldo"
        label={conMoneda(esTarjeta ? t?.label_pasivo_tarjeta : t?.label_saldo)}
        value={saldo}
        onChange={setSaldo}
        hint={esTarjeta ? t?.hint_pasivo_tarjeta : undefined}
      />
      {!esTarjeta && (
        <div id="wrap-prestamo-fields">
          <TasaField label={t?.label_tasa ?? ''} value={tasa} onChange={setTasa} tipo={tipoTasa} onTipo={setTipoTasa} placeholder="24" />
          <MoneyField id="m-cuota" label={t?.label_cuota_mensual ?? ''} value={cuota} onChange={setCuota} />
          <div className="form-row-2">
            <Campo id="m-fecha-ini" label={t?.label_fecha_inicio ?? ''}>
              <DatePicker id="m-fecha-ini" value={fechaIni} onChange={setFechaIni} />
            </Campo>
            <Campo id="m-proxima" label={t?.label_proxima_cuota ?? ''}>
              <DatePicker id="m-proxima" value={proxima} onChange={setProxima} />
            </Campo>
          </div>
        </div>
      )}
      {!esTarjeta && <div id="wrap-advanced">{!isEdit && <CrearTxToggle checked={esNueva} onChange={setEsNueva} />}</div>}
      <FormFooter saveLabel={etiquetaGuardar('Agregar pasivo')} onSave={() => void save()} onDelete={eliminar} />
    </FormModal>
  )
}
