import { useEffect, useState } from 'react'
import { Send, Bell } from 'lucide-react'
import { Hint, StatusMessage } from '@/controls/forms/FormStatus'
import { useSinRepetir } from '@/shell/hooks/acciones/useSinRepetir'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useStatus } from '@/shell/hooks/formulario/useStatus'
import { cn } from '@/lib/utils'
import { activarPush, desactivarPush, probarPush, pushSoportado, suscripcionActual } from '@/lib/seguridad/push'
import { Dispositivos } from './Dispositivos'
import { Fila, FilaAccion, Grupo } from './Filas'
import { TEXTOS } from '@/lib/textos'

export function Notificaciones() {
  const soportado = pushSoportado()
  const [activas, setActivas] = useState(false)
  const meta = useMeta()
  const status = useStatus()
  const sinRepetir = useSinRepetir()
  const [refresco, setRefresco] = useState(0)
  const t = TEXTOS.notificaciones

  const { err: mostrarError } = status

  useEffect(() => {
    if (!soportado) return
    void suscripcionActual()
      .then((s) => setActivas(s !== null))
      .catch(mostrarError)
  }, [soportado, mostrarError])

  const correr = async (fn: () => Promise<unknown>, ok: string | undefined, activasDespues?: boolean) => {
    try {
      await fn()
      if (activasDespues !== undefined) {
        setActivas(activasDespues)
        setRefresco((n) => n + 1)
      }
      if (ok) status.ok(ok)
    } catch (err) {
      status.err(err)
    }
  }

  const dispositivos = <Dispositivos refresco={refresco} onQuitadoActual={() => setActivas(false)} />

  if (!soportado) {
    return (
      <div className="space-y-5">
        <Hint className="mx-1">{t.no_soportado}</Hint>
        {dispositivos}
      </div>
    )
  }

  const alternar = () =>
    void sinRepetir(() => (activas ? correr(desactivarPush, t.desactivadas, false) : correr(activarPush, t.activadas, true)))

  return (
    <div>
      <Grupo nota={t.como_funciona}>
        <Fila icono={Bell} titulo={<span id="settings-push-titulo">{t.activar}</span>} detalle={meta?.push.frase}>
          <button
            type="button"
            role="switch"
            aria-checked={activas}
            aria-labelledby="settings-push-titulo"
            onClick={alternar}
            className="relative h-6 w-10 shrink-0 cursor-pointer rounded-full bg-muted-foreground transition-colors after:absolute after:-inset-2.5 aria-checked:bg-inversiones"
          >
            <span aria-hidden="true" className={cn('absolute top-0.5 left-0.5 size-5 rounded-full bg-card shadow-sm transition-transform', activas && 'translate-x-4')} />
          </button>
        </Fila>
        {activas && (
          <FilaAccion icono={Send} onClick={() => void sinRepetir(() => correr(probarPush, t.prueba_enviada), 'prueba')}>
            {t.enviar_prueba}
          </FilaAccion>
        )}
      </Grupo>
      <StatusMessage cls={status.cls} msg={status.msg} id="settings-notificaciones-status" className="mx-1 min-h-0 not-empty:mt-2" />
      <div className="mt-5">{dispositivos}</div>
    </div>
  )
}
