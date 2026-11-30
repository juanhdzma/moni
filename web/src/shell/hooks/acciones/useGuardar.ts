import { errMsg } from '@/lib/format'
import { useData } from '@/shell/providers/DataProvider'
import { useModal } from '@/shell/providers/ModalProvider'
import { useSinRepetir } from '@/shell/hooks/acciones/useSinRepetir'

export function useGuardar() {
  const { setModalStatus, aperturaActual } = useModal()
  const { showBanner } = useData()
  const sinRepetir = useSinRepetir()
  return (accion: (sigueAbierto: () => boolean) => Promise<unknown>, { estado = 'Guardando...', mensaje = errMsg } = {}) =>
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
