import { Plus } from 'lucide-react'
import { useState, type ReactNode } from 'react'
import type { TipoRec } from '@/types'
import { CategoriaInput } from './CategoriaInput'
import { useCategorias } from '@/shell/hooks/datos/useCategorias'
import { useData } from '@/shell/providers/DataProvider'
import { useModal } from '@/shell/providers/ModalProvider'
import { TEXTOS } from '@/lib/textos'

interface Props {
  tipo: TipoRec
  onCreada: (nombre: string) => void
  children: ReactNode
}

export function NuevaCategoria({ tipo, onCreada, children }: Props) {
  const { addCategoria } = useCategorias()
  const [abierta, setAbierta] = useState(false)

  const { setModalStatus, aperturaActual } = useModal()
  const { showBanner } = useData()

  const guardar = async (nombre: string) => {
    const apertura = aperturaActual()
    const ok = await addCategoria(tipo, nombre, (mensaje) => {
      if (aperturaActual() === apertura) setModalStatus('err', mensaje)
      else showBanner(mensaje)
    })
    if (ok) {
      onCreada(nombre)
      setAbierta(false)
    }
    return ok
  }

  return (
    <>
      <div className="flex items-center gap-2">
        {children}
        <button type="button" className="btn btn-dim btn-sm shrink-0" title={TEXTOS.transacciones.agregar_categoria} aria-label={TEXTOS.transacciones.agregar_categoria} onClick={() => setAbierta((o) => !o)}>
          <Plus className="size-4" aria-hidden="true" />
        </button>
      </div>
      {abierta && (
        <div id="new-cat-wrap" className="mt-2">
          <CategoriaInput id="new-cat-name" etiqueta={TEXTOS.comun.ok} autoFocus botonClassName="btn-accent btn-sm" onAgregar={guardar} />
        </div>
      )}
    </>
  )
}
