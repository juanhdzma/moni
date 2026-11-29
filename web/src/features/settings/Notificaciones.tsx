import { useEffect, useState } from 'react'
import { Hint, StatusMessage } from '@/controls/forms/FormStatus'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useStatus } from '@/shell/hooks/formulario/useStatus'
import { activarPush, desactivarPush, probarPush, pushSoportado, suscripcionActual } from '@/lib/seguridad/push'

export function Notificaciones() {
  const soportado = pushSoportado()
  const [activas, setActivas] = useState(false)
  const meta = useMeta()
  const status = useStatus()
  const t = meta?.textos.notificaciones

  useEffect(() => {
    if (!soportado) return
    void suscripcionActual().then((s) => setActivas(s !== null))
  }, [soportado])

  const correr = async (fn: () => Promise<unknown>, ok: string | undefined, activasDespues?: boolean) => {
    try {
      await fn()
      if (activasDespues !== undefined) setActivas(activasDespues)
      if (ok) status.ok(ok)
    } catch (err) {
      status.err(err)
    }
  }

  if (!soportado) {
    return (
      <Hint className="mt-2">
        {t?.no_soportado}
      </Hint>
    )
  }

  return (
    <>
      <div className="mb-3 text-sm text-muted-foreground">
        {meta?.push.frase}
      </div>
      <div className="mb-3 text-xs text-muted-foreground">
        {t?.como_funciona}
      </div>
      <div className="flex flex-wrap items-center gap-2">
        {activas ? (
          <>
            <button type="button" className="btn btn-dim btn-sm" onClick={() => void correr(desactivarPush, t?.desactivadas, false)}>
              {t?.desactivar}
            </button>
            <button type="button" className="btn btn-dim btn-sm" onClick={() => void correr(probarPush, t?.prueba_enviada)}>
              {t?.enviar_prueba}
            </button>
          </>
        ) : (
          <button type="button" className="btn btn-accent btn-sm" onClick={() => void correr(activarPush, t?.activadas, true)}>
            {t?.activar}
          </button>
        )}
      </div>
      <StatusMessage cls={status.cls} msg={status.msg} id="settings-notificaciones-status" />
    </>
  )
}
