import type { ReactNode } from 'react'
import { useModal } from '@/shell/providers/ModalProvider'

export function Abridor({ contenido, pila }: { contenido: ReactNode; pila?: ReactNode }) {
  const { openModal, pushModal, closeModal } = useModal()
  return (
    <>
      <button onClick={() => openModal('Titulo', contenido)}>abrir</button>
      <button onClick={() => pushModal('Encima', pila)}>apilar</button>
      <button onClick={closeModal}>cerrar-api</button>
      <input aria-label="afuera" />
    </>
  )
}

export const abierto = () => document.getElementById('modal-overlay')?.classList.contains('open')
