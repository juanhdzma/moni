import type { KeyboardEvent } from 'react'
import { describe, expect, it, vi } from 'vitest'
import { alActivar } from '@/features/transacciones/teclado'

function pulsar(key: string) {
  const accion = vi.fn()
  const preventDefault = vi.fn()
  alActivar(accion)({ key, preventDefault } as unknown as KeyboardEvent)
  return { accion, preventDefault }
}

describe('alActivar', () => {
  it.each(['Enter', ' '])('la tecla %j ejecuta la acción y evita el scroll o submit por defecto', (key) => {
    const { accion, preventDefault } = pulsar(key)
    expect(accion).toHaveBeenCalledTimes(1)
    expect(preventDefault).toHaveBeenCalledTimes(1)
  })

  it.each(['Tab', 'Escape', 'ArrowDown', 'a'])('la tecla %j no activa ni cancela el evento', (key) => {
    const { accion, preventDefault } = pulsar(key)
    expect(accion).not.toHaveBeenCalled()
    expect(preventDefault).not.toHaveBeenCalled()
  })
})
