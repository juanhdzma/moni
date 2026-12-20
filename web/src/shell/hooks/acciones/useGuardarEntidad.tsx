import type { CrudEntity, CrudPayloads } from '@/types'
import { ConfirmModal } from '@/controls/forms/ConfirmModal'
import { useModal } from '@/shell/providers/ModalProvider'
import { useGuardar } from '@/shell/hooks/acciones/useGuardar'
import { useMutations } from '@/shell/hooks/acciones/useMutations'
import { TEXTOS } from '@/lib/textos'

interface Options<E extends CrudEntity> {
  item: { id: number } | null
  mensajeEliminar: string | undefined
  conNuevo?: (data: CrudPayloads[E]) => CrudPayloads[E]
}

interface GuardarEntidad<E extends CrudEntity> {
  guardar: (data: CrudPayloads[E]) => Promise<void>
  eliminar: (() => void) | undefined
  esEdicion: boolean
  etiquetaGuardar: (agregar?: string) => string
}

function useConfirmDelete(entidad: CrudEntity, fila: { id: number } | null, mensaje: string): (() => void) | undefined {
  const { crudOpOrBanner } = useMutations()
  const { pushModal, popModal, closeModal } = useModal()
  if (!fila) return undefined
  const borrar = () => {
    closeModal()
    void crudOpOrBanner(entidad, 'delete', { id: fila.id })
  }
  return () => pushModal(TEXTOS.shell.confirmar_eliminacion, <ConfirmModal mensaje={mensaje} onConfirmar={borrar} onCancelar={popModal} />)
}

export function useGuardarEntidad<E extends CrudEntity>(entidad: E, { item, mensajeEliminar, conNuevo }: Options<E>): GuardarEntidad<E> {
  const conEstado = useGuardar()
  const { crudOp } = useMutations()
  const eliminar = useConfirmDelete(entidad, item, mensajeEliminar ?? '')

  const guardar = (data: CrudPayloads[E]) =>
    conEstado(() => (item ? crudOp(entidad, 'update', { ...data, id: item.id }) : crudOp(entidad, 'add', conNuevo ? conNuevo(data) : data)))

  return {
    guardar,
    eliminar,
    esEdicion: item !== null,
    etiquetaGuardar: (agregar: string = TEXTOS.comun.agregar) => (item ? TEXTOS.shell.guardar_cambios : agregar),
  }
}
