import { useState, type FormEvent } from 'react'
import { ScanFace } from 'lucide-react'
import { Cargando } from '@/components/Skeleton'
import { ErrorTexto } from '@/controls/forms/FormStatus'
import { ClaveField } from '@/controls/inputs/ClaveField'
import { usePasskeysDisponibles } from '@/shell/hooks/datos/usePasskeysDisponibles'
import { ApiError } from '@/lib/api'
import { esCancelacion } from '@/lib/seguridad/passkeys'
import { useAuth } from '@/shell/providers/AuthProvider'
import { TEXTOS } from '@/lib/textos'

const mensajeDe = (err: unknown, generico: string): string => (err instanceof ApiError ? err.message : generico)

export function Login() {
  const { fase, errorDeArranque, recargar } = useAuth()

  if (fase === 'cargando') {
    return (
      <main className="grid min-h-dvh place-items-center bg-background p-4" aria-busy="true">
        <Cargando className="max-w-48" />
      </main>
    )
  }

  if (fase === 'error') {
    return (
      <main className="grid min-h-dvh place-items-center bg-background p-4">
        <div className="w-full max-w-sm space-y-3 text-center">
          <p className="text-sm text-muted-foreground" role="alert">{errorDeArranque}</p>
          <button type="button" className="btn btn-dim" onClick={() => void recargar()}>
            {TEXTOS.comun.reintentar}
          </button>
        </div>
      </main>
    )
  }

  if (fase === 'sin_configurar') {
    return (
      <main className="grid min-h-dvh place-items-center bg-background p-4">
        <p className="max-w-sm text-center text-sm text-muted-foreground" role="alert">
          Autenticación sin configurar. Define MONI_PASSWORD_HASH en el servidor.
        </p>
      </main>
    )
  }

  return <Formulario />
}

function Formulario() {
  const { tienePasskeys, claveLargoMax, textoBloqueo, entrar, entrarConPasskey } = useAuth()
  const [clave, setClave] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState('')
  const passkey = usePasskeysDisponibles(tienePasskeys)

  const enviar = async (e: FormEvent) => {
    e.preventDefault()
    if (!clave || enviando) return
    setEnviando(true)
    setError('')
    try {
      await entrar(clave)
    } catch (err) {
      setError(mensajeDe(err, 'No se pudo iniciar sesión. Intenta de nuevo.'))
      setClave('')
    } finally {
      setEnviando(false)
    }
  }

  const conPasskey = async () => {
    if (enviando) return
    setEnviando(true)
    setError('')
    try {
      await entrarConPasskey()
    } catch (err) {
      if (!esCancelacion(err)) setError(mensajeDe(err, 'No se pudo verificar la passkey'))
    } finally {
      setEnviando(false)
    }
  }

  return (
    <main className="grid min-h-dvh place-items-center bg-background p-4">
      <form className="w-full max-w-sm space-y-4 rounded-2xl border bg-card p-6 text-card-foreground" onSubmit={(e) => void enviar(e)}>
        <h1 className="text-lg font-semibold">Moni</h1>
        {textoBloqueo && <ErrorTexto>{textoBloqueo}</ErrorTexto>}
        <ClaveField id="login-clave" maxLength={claveLargoMax} autoFocus value={clave} onChange={setClave} />
        {error && !textoBloqueo && <ErrorTexto>{error}</ErrorTexto>}
        <button type="submit" className="btn btn-accent w-full" disabled={!clave || enviando}>
          Entrar
        </button>
        {passkey && (
          <button type="button" className="btn btn-dim flex w-full items-center justify-center gap-2" disabled={enviando} onClick={() => void conPasskey()}>
            <ScanFace className="size-4" aria-hidden="true" />
            {TEXTOS.seguridad.entrar_passkey}
          </button>
        )}
      </form>
    </main>
  )
}
