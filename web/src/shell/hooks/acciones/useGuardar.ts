import { TEXTOS } from '@/lib/textos'
import { errMsg } from '@/lib/format'
import { useData } from '@/shell/providers/DataProvider'
import { useModal } from '@/shell/providers/ModalProvider'
import { useMutations } from '@/shell/hooks/acciones/useMutations'
import { useSinRepetir } from '@/shell/hooks/acciones/useSinRepetir'

export function useGuardar() {
  const { setModalStatus, aperturaActual } = useModal()
  const { showBanner } = useData()
  const sinRepetir = useSinRepetir()
  return (accion: (sigueAbierto: () => boolean) => Promise<unknown>, { estado = TEXTOS.comun.guardando, mensaje = errMsg } = {}) =>
    sinRepetir(async () => {
      const apertura = aperturaActual()
      const sigueAbierto = () => aperturaActual() === apertura
      setModalStatus('', estado)
      try {
        await accion(sigueAbierto)
      } catch (err) {
        if (sigueAbierto()) setModalStatus('err', mensaje(err))
        else showBanner(mensaje(err))
      }
    })
}

export function useAccionModal() {
  const guardar = useGuardar()
  const { accion } = useMutations()
  return (llamar: Parameters<typeof accion>[0]) => guardar(() => accion(llamar))
}
