import { useState } from 'react'
import { KeyRound, LogOut, MonitorSmartphone } from 'lucide-react'
import { Cargando } from '@/components/Skeleton'
import { StatusMessage } from '@/controls/forms/FormStatus'
import { borrarPasskey, cargarPasskeys, cargarSesiones, revocarSesion, type Passkey, type Sesion } from '@/lib/seguridad/auth'
import { registrarPasskey } from '@/lib/seguridad/passkeys'
import { usePasskeysDisponibles } from '@/shell/hooks/datos/usePasskeysDisponibles'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useListaRefrescable } from '@/shell/hooks/datos/useListaRefrescable'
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
  const disponible = usePasskeysDisponibles()
  const [nombreEscrito, setNombre] = useState<string | null>(null)
  const nombre = nombreEscrito ?? meta.dispositivo
  const { data: cuenta, loading, status: { cls, msg, ok: estadoOk, err: estadoErr }, refrescar } = useListaRefrescable('seguridad', cargarCuenta)

  const confirmar = (titulo: string, descripcion: string, accion: (clave: string) => Promise<unknown>, exito: string, peligro = false) =>
    openModal(
      titulo,
      <ConfirmarClave
        etiqueta={titulo}
        peligro={peligro}
        descripcion={descripcion}
        onConfirmar={async (clave) => {
          await accion(clave)
          estadoOk(exito)
          refrescar()
        }}
      />,
    )

  const eliminar = (p: Passkey) =>
    confirmar(TEXTOS.seguridad.eliminar_passkey, p.confirmar_eliminar, (clave) => borrarPasskey(p.id, clave), TEXTOS.seguridad.passkey_eliminada, true)

  const revocar = (s: Sesion) =>
    confirmar(TEXTOS.seguridad.revocar_sesion, s.confirmar_eliminar, (clave) => revocarSesion(s.id, clave), TEXTOS.seguridad.sesion_revocada, true)

  const agregar = () => {
    const limpio = nombre.trim()
    if (!limpio) return
    confirmar(
      TEXTOS.seguridad.agregar_passkey,
      meta.textos.seguridad.confirmar_agregar.replace('{nombre}', () => limpio),
      (clave) => registrarPasskey(limpio, clave),
      TEXTOS.seguridad.passkey_activada,
    )
  }

  return (
    <div>
      <div className="space-y-5">
        <Grupo id="seguridad-passkey" titulo={TEXTOS.settings.passkeys}>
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
                aria-label={TEXTOS.settings.nombre_dispositivo}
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

        <Grupo id="seguridad-sesiones" titulo={TEXTOS.settings.sesiones}>
          {loading && !cuenta && <div className="p-4"><Cargando /></div>}
          {cuenta?.sesiones.map((s) => (
            <Fila key={s.id} icono={MonitorSmartphone} titulo={<span className="block truncate">{s.titulo}</span>} detalle={s.detalle}>
              {!s.actual && (
                <button type="button" className="btn btn-dim btn-sm" onClick={() => revocar(s)}>
                  {TEXTOS.comun.revocar}
                </button>
              )}
            </Fila>
          ))}
          <FilaAccion icono={LogOut} peligro onClick={() => void salir().catch((err: unknown) => estadoErr(err))}>
            {TEXTOS.settings.cerrar_sesion}
          </FilaAccion>
        </Grupo>
      </div>
      <StatusMessage cls={cls} msg={msg} id="settings-seguridad-status" className="mx-1 min-h-0 not-empty:mt-2" />
    </div>
  )
}
