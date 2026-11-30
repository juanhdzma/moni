import { useCallback, useMemo } from 'react'
import { actualizarEntidad, borrarEntidad, crearEntidad, type OpcionesMutacion } from '@/lib/api'
import type { CrudEntity, CrudPayloads } from '@/types'
import { useData } from '@/shell/providers/DataProvider'
import { useModal } from '@/shell/providers/ModalProvider'
import { useSinRepetir } from '@/shell/hooks/acciones/useSinRepetir'

interface Identificada {
  id: number
}

interface CrudOp {
  <E extends CrudEntity>(entity: E, action: 'add', payload: CrudPayloads[E]): Promise<void>
  <E extends CrudEntity>(entity: E, action: 'update', payload: CrudPayloads[E] & Identificada): Promise<void>
  (entity: CrudEntity, action: 'delete', payload: Identificada): Promise<void>
}

type Llamada = (opciones: OpcionesMutacion) => Promise<unknown>

interface Mutations {
  crudOp: CrudOp
  crudOpOrBanner: CrudOp
  accion: (llamar: Llamada) => Promise<void>
  accionOrBanner: (llamar: Llamada, clave?: string) => Promise<void>
}

export function useMutations(): Mutations {
  const { mutar, conBanner } = useData()
  const { closeModal, pendingOpClave, aperturaActual } = useModal()
  const sinRepetir = useSinRepetir()

  const accion = useCallback(
    async (llamar: Llamada) => {
      const opClave = pendingOpClave()
      const apertura = aperturaActual()
      await mutar(
        (onAfectadas) => llamar({ onAfectadas, opClave }),
        () => {
          if (aperturaActual() === apertura) closeModal()
        },
      )
    },
    [mutar, closeModal, pendingOpClave, aperturaActual],
  )

  const crudOp = useCallback(
    async (entity: CrudEntity, action: 'add' | 'update' | 'delete', payload: object) => {
      await accion((o) => {
        if (action === 'add') return crearEntidad(entity, payload as CrudPayloads[CrudEntity], o)
        const { id, ...body } = payload as Identificada
        return action === 'update' ? actualizarEntidad(entity, id, body as CrudPayloads[CrudEntity], o) : borrarEntidad(entity, id, o)
      })
    },
    [accion],
  )

  const crudOpOrBanner = useCallback(
    async (entity: CrudEntity, action: 'add' | 'update' | 'delete', payload: object) => {
      const clave = `${entity}:${action}:${(payload as Partial<Identificada>).id ?? ''}`
      await sinRepetir(() => conBanner(() => crudOp(entity, action, payload), { recargar: true }), clave)
    },
    [crudOp, conBanner, sinRepetir],
  )

  const accionOrBanner = useCallback(
    async (llamar: Llamada, clave?: string) => {
      await sinRepetir(() => conBanner(() => accion(llamar), { recargar: true }), clave)
    },
    [accion, conBanner, sinRepetir],
  )

  return useMemo(() => ({ crudOp, crudOpOrBanner, accion, accionOrBanner }), [crudOp, crudOpOrBanner, accion, accionOrBanner])
}
