import { useState } from 'react'
import { Smartphone } from 'lucide-react'
import { StatusMessage } from '@/controls/forms/FormStatus'
import { borrarSuscripcion, cargarSuscripciones, desactivarPush, type SuscripcionPush } from '@/lib/seguridad/push'
import { ConfirmModal } from '@/shell/hooks/acciones/ConfirmModal'
import { useVista } from '@/shell/hooks/datos/useVista'
import { useStatus } from '@/shell/hooks/formulario/useStatus'
import { useModal } from '@/shell/providers/ModalProvider'
import { Fila, Grupo } from './Filas'

export function Dispositivos({ refresco, onQuitadoActual }: { refresco: number; onQuitadoActual: () => void }) {
  const { openModal, closeModal } = useModal()
  const [quitados, setQuitados] = useState(0)
  const { cls, msg, ok, err } = useStatus()
  const { data, error } = useVista(`push-suscripciones:${refresco}:${quitados}`, cargarSuscripciones, [], true)

  const quitar = async (s: SuscripcionPush) => {
    closeModal()
    try {
      if (s.actual) {
        await desactivarPush()
        onQuitadoActual()
      } else {
        await borrarSuscripcion(s.id)
      }
      ok('Dispositivo eliminado')
      setQuitados((n) => n + 1)
    } catch (e) {
      err(e)
    }
  }

  const confirmar = (s: SuscripcionPush) =>
    openModal('Quitar dispositivo', <ConfirmModal mensaje={s.confirmar_eliminar} onConfirmar={() => void quitar(s)} onCancelar={closeModal} />)

  return (
    <div>
      <Grupo id="settings-dispositivos" titulo="Dispositivos suscritos">
        {data?.map((s) => (
          <Fila key={s.id} icono={Smartphone} titulo={<span className="block truncate">{s.titulo}</span>} detalle={s.detalle}>
            <button type="button" className="btn btn-dim btn-sm" aria-label={s.aria_quitar} onClick={() => confirmar(s)}>
              Quitar
            </button>
          </Fila>
        ))}
        {error && (
          <p role="alert" className="p-4 text-xs text-pasivos">
            {error}
          </p>
        )}
        {data?.length === 0 && <p className="p-4 text-xs text-muted-foreground">Ningún dispositivo está suscrito.</p>}
      </Grupo>
      <StatusMessage cls={cls} msg={msg} id="settings-dispositivos-status" className="mx-1 min-h-0 not-empty:mt-2" />
    </div>
  )
}
