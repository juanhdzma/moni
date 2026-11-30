import { screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { renderWithProviders } from '@/test/render'
import { Shell } from '@/shell/layout/Shell'

vi.mock('@/features/pasivos', async (orig) => ({
  ...(await orig<typeof import('@/features/pasivos')>()),
  Pasivos: () => {
    throw new Error('rota')
  },
}))
vi.mock('@/features/activos', async (orig) => ({
  ...(await orig<typeof import('@/features/activos')>()),
  Activos: () => {
    throw new Error('rota')
  },
}))

describe('TabBoundary', () => {
  it('una tab que falla muestra el banner y no tumba al resto', () => {
    const spy = vi.spyOn(console, 'error').mockImplementation(() => undefined)
    renderWithProviders(<Shell />)
    const banner = document.getElementById('err-banner') as HTMLElement
    expect(banner).toHaveTextContent('No se pudo dibujar: pasivos, activos. Revisa la consola.')
    expect(banner).toHaveStyle({ display: 'flex' })
    expect(document.getElementById('tab-pasivos')).toBeInTheDocument()
    expect(document.getElementById('tab-dashboard')).toHaveClass('active')
    expect(screen.getByText('Lo que viene')).toBeInTheDocument()
    expect(spy).toHaveBeenCalledWith('render pasivos falló:', expect.any(Error))
    spy.mockRestore()
  })
})
