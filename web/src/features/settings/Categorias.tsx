import { useState } from 'react'
import { X } from 'lucide-react'
import { Periodos } from '@/components/Panel'
import { IconButton } from '@/controls/forms/IconButton'
import { ConfirmModal } from '@/controls/forms/ConfirmModal'
import { useCategorias } from '@/shell/hooks/datos/useCategorias'
import { CategoriaInput } from '@/features/transacciones'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useModal } from '@/shell/providers/ModalProvider'
import type { Categorias as PorTipo, TipoTx } from '@/types'
import { Grupo } from './Filas'
import { TEXTOS } from '@/lib/textos'

function CategoriaGroup({ tipo }: { tipo: TipoTx }) {
  const { categorias, addCategoria, removeCategoria } = useCategorias()
  const cats = categorias[tipo]
  const { openModal, closeModal } = useModal()

  const confirmar = (c: PorTipo[TipoTx][number]) => {
    const quitar = () => {
      closeModal()
      void removeCategoria(tipo, c.nombre)
    }
    openModal(TEXTOS.settings.eliminar_categoria, <ConfirmModal mensaje={c.confirmar_eliminar ?? ''} onConfirmar={quitar} onCancelar={closeModal} />)
  }

  return (
    <Grupo>
      <div className="flex flex-wrap gap-1.5 p-4">
        {cats.map((c) => (
          <span className="inline-flex items-center gap-1 rounded-full border bg-muted px-2.5 py-0.5 text-xs" key={c.nombre}>
            {c.nombre}
            {c.sistema ? null : (
              <IconButton label={c.aria_eliminar ?? ''} className="relative size-6 rounded-full after:absolute after:-inset-3 sm:size-5" onClick={() => confirmar(c)}>
                <X className="size-3" aria-hidden="true" />
              </IconButton>
            )}
          </span>
        ))}
        {!cats.length && <span className="text-xs text-muted-foreground">{TEXTOS.transacciones.sin_categorias}</span>}
      </div>
      <div className="p-3">
        <CategoriaInput key={tipo} id={`settings-new-cat-${tipo}`} etiqueta={TEXTOS.comun.agregar} onAgregar={(nombre) => addCategoria(tipo, nombre)} />
      </div>
    </Grupo>
  )
}

export function Categorias() {
  const meta = useMeta()
  const { categorias } = useCategorias()
  const esTipo = (valor: string): valor is TipoTx => valor in categorias
  const tipos = meta.tipos_categoria.flatMap(({ value, label }) => (esTipo(value) ? [{ value, label }] : []))
  const [elegido, setElegido] = useState<TipoTx>()
  const tipo = elegido ?? tipos[0]?.value

  return (
    <div id="settings-categorias" className="space-y-3">
      {tipo && (
        <>
          <Periodos id="settings-categorias-tipo" label={TEXTOS.settings.tipo_categoria} options={tipos} value={tipo} onChange={setElegido} />
          <CategoriaGroup tipo={tipo} />
        </>
      )}
    </div>
  )
}
