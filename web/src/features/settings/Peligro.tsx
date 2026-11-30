import { useState } from 'react'
import { Trash2 } from 'lucide-react'
import { Campo } from '@/controls/inputs/Campo'
import { vaciarDatos } from '@/lib/api'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useData } from '@/shell/providers/DataProvider'
import { useModal } from '@/shell/providers/ModalProvider'
import type { Meta } from '@/types'
import { ConfirmarClave } from './ConfirmarClave'
import { FilaAccion, Grupo } from './Filas'

function TruncateConfirm({ meta }: { meta: Meta }) {
  const { mutar } = useData()
  const [val, setVal] = useState('')
  const { palabra } = meta.truncate
  const t = meta.textos.peligro

  return (
    <ConfirmarClave
      peligro
      etiqueta={t.etiqueta_confirmar}
      descripcion={t.descripcion_confirmar}
      validar={() => (val.trim() === palabra ? null : t.error_palabra)}
      onConfirmar={(clave) => mutar((onAfectadas) => vaciarDatos(clave, onAfectadas))}
      extra={
        <Campo id="m-confirm-truncate" label={t.label_palabra}>
          <input
            className="form-input"
            type="text"
            id="m-confirm-truncate"
            placeholder={palabra}
            autoComplete="off"
            value={val}
            onChange={(e) => setVal(e.target.value)}
          />
        </Campo>
      }
    />
  )
}

export function Peligro() {
  const { openModal } = useModal()
  const meta = useMeta()
  const t = meta?.textos.peligro

  return (
    <Grupo id="settings-danger-card" titulo={t?.titulo} nota={t?.nota}>
      <FilaAccion
        icono={Trash2}
        peligro
        disabled={!meta}
        onClick={() => meta && openModal(meta.textos.peligro.titulo_modal, <TruncateConfirm meta={meta} />)}
      >
        {t?.boton}
      </FilaAccion>
    </Grupo>
  )
}
