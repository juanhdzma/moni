import { useState } from 'react'
import { KeyRound, LogOut, MonitorSmartphone } from 'lucide-react'
import { Cargando } from '@/components/Skeleton'
import { StatusMessage } from '@/controls/forms/FormStatus'
import { borrarPasskey, cargarPasskeys, cargarSesiones, revocarSesion, type Passkey, type Sesion } from '@/lib/seguridad/auth'
import { registrarPasskey } from '@/lib/seguridad/passkeys'
import { usePasskeysDisponibles } from '@/shell/hooks/datos/usePasskeysDisponibles'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useStatus } from '@/shell/hooks/formulario/useStatus'
import { useVista } from '@/shell/hooks/datos/useVista'
import { useAuth } from '@/shell/providers/AuthProvider'
import { useModal } from '@/shell/providers/ModalProvider'
import { ConfirmarClave } from './ConfirmarClave'
import { Fila, FilaAccion, Grupo } from './Filas'
import { TEXTOS } from '@/lib/textos'

interface Cuenta {
  passkeys: Passkey[]
  sesiones: Sesion[]
}

const cargarCuenta = async (): Promise<Cuenta> => {
  const [passkeys, sesiones] = await Promise.all([cargarPasskeys(), cargarSesiones()])
  return { passkeys, sesiones }
}

export function Seguridad() {
  const { salir } = useAuth()
  const { openModal } = useModal()
  const meta = useMeta()
  const [refresco, setRefresco] = useState(0)
  const disponible = usePasskeysDisponibles()
  const [nombreEscrito, setNombre] = useState<string | null>(null)
  const nombre = nombreEscrito ?? meta.dispositivo
  const { cls, msg, ok: estadoOk, err: estadoErr } = useStatus()
  const { data: cuenta, loading } = useVista(`seguridad:${refresco}`, cargarCuenta, [], true)

  const eliminar = (p: Passkey) =>
    openModal(
      TEXTOS.seguridad.eliminar_passkey,
      <ConfirmarClave
        etiqueta={TEXTOS.seguridad.eliminar_passkey}
        peligro
        descripcion={p.confirmar_eliminar}
        onConfirmar={async (clave) => {
          await borrarPasskey(p.id, clave)
          estadoOk(TEXTOS.seguridad.passkey_eliminada)
          setRefresco((n) => n + 1)
        }}
      />,
    )

  const revocar = (s: Sesion) =>
    openModal(
      TEXTOS.seguridad.revocar_sesion,
      <ConfirmarClave
        etiqueta={TEXTOS.seguridad.revocar_sesion}
        peligro
        descripcion={s.confirmar_eliminar}
        onConfirmar={async (clave) => {
          await revocarSesion(s.id, clave)
          estadoOk(TEXTOS.seguridad.sesion_revocada)
          setRefresco((n) => n + 1)
        }}
      />,
    )

  const agregar = () => {
    const limpio = nombre.trim()
    if (!limpio) return
    openModal(
      TEXTOS.seguridad.agregar_passkey,
      <ConfirmarClave
        etiqueta={TEXTOS.seguridad.agregar_passkey}
        descripcion={meta.textos.seguridad.confirmar_agregar.replace('{nombre}', () => limpio)}
        onConfirmar={async (clave) => {
          await registrarPasskey(limpio, clave)
          estadoOk(TEXTOS.seguridad.passkey_activada)
          setRefresco((n) => n + 1)
        }}
      />,
    )
  }

  return (
    <div>
      <div className="space-y-5">
        <Grupo id="seguridad-passkey" titulo="Passkeys">
          {loading && !cuenta && <div className="p-4"><Cargando /></div>}
          {cuenta?.passkeys.map((p) => (
            <Fila key={p.id} icono={KeyRound} titulo={p.nombre} detalle={p.detalle}>
              <button type="button" className="btn btn-dim btn-sm" onClick={() => eliminar(p)}>
                {TEXTOS.comun.eliminar}
              </button>
            </Fila>
          ))}
          {disponible ? (
            <div className="flex flex-wrap gap-2 p-3">
              <input
                className="form-input min-w-40 flex-1"
                type="text"
                id="seguridad-nombre"
                aria-label="Nombre del dispositivo"
                maxLength={meta.limites.nombre}
                value={nombre}
                onChange={(e) => setNombre(e.target.value)}
              />
              <button type="button" className="btn btn-accent" onClick={agregar}>
                {TEXTOS.seguridad.agregar_passkey}
              </button>
            </div>
          ) : (
            <p className="p-4 text-xs text-muted-foreground">{TEXTOS.seguridad.sin_soporte}</p>
          )}
        </Grupo>

        <Grupo id="seguridad-sesiones" titulo="Sesiones">
          {loading && !cuenta && <div className="p-4"><Cargando /></div>}
          {cuenta?.sesiones.map((s) => (
            <Fila key={s.id} icono={MonitorSmartphone} titulo={<span className="block truncate">{s.titulo}</span>} detalle={s.detalle}>
              {!s.actual && (
                <button type="button" className="btn btn-dim btn-sm" onClick={() => revocar(s)}>
                  Revocar
                </button>
              )}
            </Fila>
          ))}
          <FilaAccion icono={LogOut} peligro onClick={() => void salir().catch((err: unknown) => estadoErr(err))}>
            Cerrar sesión
          </FilaAccion>
        </Grupo>
      </div>
      <StatusMessage cls={cls} msg={msg} id="settings-seguridad-status" className="mx-1 min-h-0 not-empty:mt-2" />
    </div>
  )
}
