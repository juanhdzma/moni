import { useCallback, useEffect, useRef, useState } from 'react'
import { Bell, ScanFace } from 'lucide-react'
import { ClaveField } from '@/controls/inputs/ClaveField'
import { ErrorTexto } from '@/controls/forms/FormStatus'
import { useAtrapaFoco } from '@/controls/forms/useAtrapaFoco'
import { ApiError } from '@/lib/api'
import { TEXTOS } from '@/lib/textos'
import {
  dispositivoTienePasskey,
  esCancelacion,
  marcarOfertaMostrada,
  ofertaYaMostrada,
  passkeysDisponibles,
  registrarPasskey,
} from '@/lib/seguridad/passkeys'
import { errMsg } from '@/lib/format'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useData } from '@/shell/providers/DataProvider'
import { activarPush, pushSoportado, suscripcionActual } from '@/lib/seguridad/push'

type Pendiente = 'passkey' | 'push'

async function pendientes(): Promise<Pendiente[]> {
  const lista: Pendiente[] = []
  if (!dispositivoTienePasskey() && (await passkeysDisponibles())) lista.push('passkey')
  if (pushSoportado() && Notification.permission !== 'denied' && !(await suscripcionActual())) lista.push('push')
  return lista
}

const OFERTAS: Record<Pendiente, { titulo: string; detalle: string; boton: string; Icono: typeof Bell }> = {
  passkey: { titulo: TEXTOS.seguridad.entrar_passkey, detalle: TEXTOS.login.detalle_passkey, boton: TEXTOS.login.boton_passkey, Icono: ScanFace },
  push: { titulo: TEXTOS.notificaciones.titulo, detalle: TEXTOS.login.detalle_push, boton: TEXTOS.login.boton_push, Icono: Bell },
}

export function ActivarDispositivo() {
  const [faltan, setFaltan] = useState<Pendiente[]>([])
  const [oculto, setOculto] = useState(false)
  const [error, setError] = useState('')
  const meta = useMeta()
  const { showBanner } = useData()
  const [enviando, setEnviando] = useState(false)
  const [clave, setClave] = useState('')
  const dialogoRef = useRef<HTMLDivElement>(null)
  const ocultar = useCallback(() => setOculto(true), [])
  const visible = !oculto && faltan.length > 0
  useAtrapaFoco(dialogoRef, visible, ocultar)

  useEffect(() => {
    if (ofertaYaMostrada()) return
    let vigente = true
    void pendientes()
      .then((lista) => {
        if (!vigente || lista.length === 0) return
        marcarOfertaMostrada()
        setFaltan(lista)
      })
      .catch((err: unknown) => showBanner(errMsg(err)))
    return () => {
      vigente = false
    }
  }, [showBanner])

  useEffect(() => {
    dialogoRef.current?.querySelector<HTMLElement>('input, button:not([disabled])')?.focus()
  }, [faltan.length])

  if (!visible) return null

  const activar = async (cual: Pendiente) => {
    setEnviando(true)
    setError('')
    try {
      if (cual === 'passkey') await registrarPasskey(meta.dispositivo, clave)
      else await activarPush()
      setFaltan((f) => f.filter((x) => x !== cual))
    } catch (err) {
      if (!esCancelacion(err)) setError(err instanceof ApiError ? err.message : TEXTOS.login.error_activar)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 p-4 backdrop-blur-sm">
      <div
        ref={dialogoRef}
        role="dialog"
        aria-modal="true"
        aria-label={TEXTOS.notificaciones.activar}
        className="w-full max-w-md space-y-5 rounded-3xl border bg-card p-6 text-card-foreground shadow-xl"
      >
        <h2 className="text-2xl font-semibold">{TEXTOS.login.activar_titulo}</h2>
        <div className="space-y-4">
          {faltan.map((cual) => {
            const { titulo, detalle, boton, Icono } = OFERTAS[cual]
            return (
              <div key={cual} className="flex flex-col gap-3 rounded-2xl border p-4">
                <div className="flex items-center gap-3">
                  <Icono className="size-10 shrink-0" aria-hidden="true" />
                  <div>
                    <div className="text-lg font-medium">{titulo}</div>
                    <p className="text-sm text-muted-foreground">{detalle}</p>
                  </div>
                </div>
                {cual === 'passkey' && (
                  <ClaveField id="activar-clave" label={TEXTOS.login.clave_confirmar} className="mb-0" maxLength={meta.limites.clave} value={clave} onChange={setClave} />
                )}
                <button
                  type="button"
                  className="btn btn-accent w-full py-4 text-base"
                  disabled={enviando || (cual === 'passkey' && !clave)}
                  onClick={() => void activar(cual)}
                >
                  {boton}
                </button>
              </div>
            )
          })}
        </div>
        {error && <ErrorTexto>{error}</ErrorTexto>}
        <button type="button" className="btn btn-dim w-full" onClick={() => setOculto(true)}>
          {TEXTOS.login.ahora_no}
        </button>
      </div>
    </div>
  )
}
