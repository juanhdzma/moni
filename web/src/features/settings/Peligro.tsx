import { useState } from 'react'
import { Trash2 } from 'lucide-react'
import { TextoField } from '@/controls/inputs/Campo'
import { vaciarDatos } from '@/lib/api'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useData } from '@/shell/providers/DataProvider'
import { useModal } from '@/shell/providers/ModalProvider'
import type { Meta } from '@/types'
import { ConfirmarClave } from './ConfirmarClave'
import { FilaAccion, Grupo } from './Filas'
import { TEXTOS } from '@/lib/textos'

function TruncateConfirm({ meta }: { meta: Meta }) {
  const { mutar } = useData()
  const [val, setVal] = useState('')
  const { palabra } = meta.truncate
  const datos = meta.textos.peligro

  return (
    <ConfirmarClave
      peligro
      etiqueta={TEXTOS.peligro.etiqueta_confirmar}
      descripcion={datos.descripcion_confirmar}
      validar={() => (val.trim() === palabra ? null : datos.error_palabra)}
      onConfirmar={(clave) => mutar((onAfectadas) => vaciarDatos(clave, onAfectadas))}
      extra={
        <TextoField id="m-confirm-truncate" label={datos.label_palabra} placeholder={palabra} autoComplete="off" value={val} onChange={setVal} />
      }
    />
  )
}

export function Peligro() {
  const { openModal } = useModal()
  const meta = useMeta()

  return (
    <Grupo id="settings-danger-card" titulo={TEXTOS.peligro.titulo} nota={meta?.textos.peligro.nota}>
      <FilaAccion
        icono={Trash2}
        peligro
        disabled={!meta}
        onClick={() => meta && openModal(TEXTOS.peligro.titulo_modal, <TruncateConfirm meta={meta} />)}
      >
        {TEXTOS.peligro.boton}
      </FilaAccion>
    </Grupo>
  )
}
