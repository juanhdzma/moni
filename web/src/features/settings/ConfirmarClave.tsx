import { TEXTOS } from '@/lib/textos'
import { useState, type ReactNode } from 'react'
import { ApiError } from '@/lib/api'
import { errMsg } from '@/lib/format'
import { ClaveField } from '@/controls/inputs/ClaveField'
import { FormFooter } from '@/controls/forms/FormFooter'
import { FormModal } from '@/controls/forms/FormModal'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useModal } from '@/shell/providers/ModalProvider'
import { useGuardar } from '@/shell/hooks/acciones/useGuardar'

interface Props {
  descripcion: ReactNode
  etiqueta: string
  peligro?: boolean
  extra?: ReactNode
  validar?: () => string | null
  onConfirmar: (clave: string) => Promise<unknown>
}

const mensajeDe = (err: unknown): string => (err instanceof ApiError && err.textoBloqueo ? err.textoBloqueo : errMsg(err))

export function ConfirmarClave({ descripcion, etiqueta, peligro = false, extra, validar, onConfirmar }: Props) {
  const { closeModal, setModalStatus } = useModal()
  const guardar = useGuardar()
  const [clave, setClave] = useState('')
  const limiteClave = useMeta().limites.clave

  const confirmar = () => {
    const invalido = validar?.()
    if (invalido) {
      setModalStatus('err', invalido)
      return
    }
    void guardar(
      async (sigueAbierto) => {
        await onConfirmar(clave)
        if (sigueAbierto()) closeModal()
      },
      { estado: TEXTOS.comun.procesando, mensaje: mensajeDe },
    )
  }

  return (
    <FormModal>
      <div className="mb-4 text-sm text-muted-foreground">{descripcion}</div>
      {extra}
      <ClaveField id="m-clave" maxLength={limiteClave} value={clave} onChange={setClave} />
      <FormFooter saveLabel={etiqueta} onSave={confirmar} peligro={peligro} />
    </FormModal>
  )
}
