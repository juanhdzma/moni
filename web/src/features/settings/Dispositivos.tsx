import { TEXTOS } from '@/lib/textos'
import { Smartphone } from 'lucide-react'
import { ErrorTexto, StatusMessage } from '@/controls/forms/FormStatus'
import { borrarSuscripcion, cargarSuscripciones, desactivarPush, type SuscripcionPush } from '@/lib/seguridad/push'
import { ConfirmModal } from '@/controls/forms/ConfirmModal'
import { useListaRefrescable } from '@/shell/hooks/datos/useListaRefrescable'
import { useModal } from '@/shell/providers/ModalProvider'
import { Fila, Grupo } from './Filas'

export function Dispositivos({ refresco, onQuitadoActual }: { refresco: number; onQuitadoActual: () => void }) {
  const { openModal, closeModal } = useModal()
  const { data, error, status: { cls, msg, ok, err }, refrescar } = useListaRefrescable('push-suscripciones', cargarSuscripciones, refresco)

  const quitar = async (s: SuscripcionPush) => {
    closeModal()
    try {
      if (s.actual) {
        await desactivarPush()
        onQuitadoActual()
      } else {
        await borrarSuscripcion(s.id)
      }
      ok(TEXTOS.settings.dispositivo_eliminado)
      refrescar()
    } catch (e) {
      err(e)
    }
  }

  const confirmar = (s: SuscripcionPush) =>
    openModal(TEXTOS.settings.quitar_dispositivo, <ConfirmModal mensaje={s.confirmar_eliminar} onConfirmar={() => void quitar(s)} onCancelar={closeModal} />)

  return (
    <div>
      <Grupo id="settings-dispositivos" titulo={TEXTOS.settings.dispositivos_suscritos}>
        {data?.map((s) => (
          <Fila key={s.id} icono={Smartphone} titulo={<span className="block truncate">{s.titulo}</span>} detalle={s.detalle}>
            <button type="button" className="btn btn-dim btn-sm" aria-label={s.aria_quitar} onClick={() => confirmar(s)}>
              {TEXTOS.comun.quitar}
            </button>
          </Fila>
        ))}
        {error && <ErrorTexto className="p-4 text-xs">{error}</ErrorTexto>}
        {data?.length === 0 && <p className="p-4 text-xs text-muted-foreground">{TEXTOS.settings.sin_dispositivos}</p>}
      </Grupo>
      <StatusMessage cls={cls} msg={msg} id="settings-dispositivos-status" className="mx-1 min-h-0 not-empty:mt-2" />
    </div>
  )
}
