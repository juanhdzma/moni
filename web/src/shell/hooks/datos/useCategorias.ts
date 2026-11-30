import { useCallback, useMemo } from 'react'
import { agregarCategoria, quitarCategoria, type AlAfectar } from '@/lib/api'
import { errMsg } from '@/lib/format'
import { useData } from '@/shell/providers/DataProvider'
import type { Categorias, TipoTx } from '@/types'
import { useSinRepetir } from '@/shell/hooks/acciones/useSinRepetir'

interface CategoriasApi {
  categorias: Categorias
  addCategoria: (tipo: TipoTx, nombre: string, alFallar?: (mensaje: string) => void) => Promise<boolean>
  removeCategoria: (tipo: TipoTx, nombre: string) => Promise<void>
}

export function useCategorias(): CategoriasApi {
  const { estado, mutar: aplicar, conBanner } = useData()

  const sinRepetir = useSinRepetir()

  const mutar = useCallback(
    async (clave: string, cambio: (onAfectadas: AlAfectar) => Promise<unknown>, alFallar?: (mensaje: string) => void) => {
      let ok = false
      await sinRepetir(async () => {
        if (!alFallar) {
          ok = await conBanner(() => aplicar(cambio))
          return
        }
        try {
          await aplicar(cambio)
          ok = true
        } catch (err) {
          alFallar(errMsg(err))
        }
      }, clave)
      return ok
    },
    [aplicar, conBanner, sinRepetir],
  )

  const addCategoria = useCallback(
    (tipo: TipoTx, nombre: string, alFallar?: (mensaje: string) => void) =>
      mutar(`agregar:${tipo}:${nombre}`, (o) => agregarCategoria(tipo, nombre, o), alFallar),
    [mutar],
  )

  const removeCategoria = useCallback(
    async (tipo: TipoTx, nombre: string) => {
      await mutar(`quitar:${tipo}:${nombre}`, (o) => quitarCategoria(tipo, nombre, o))
    },
    [mutar],
  )

  return useMemo(
    () => ({ categorias: estado.categorias, addCategoria, removeCategoria }),
    [estado.categorias, addCategoria, removeCategoria],
  )
}
