import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { ESTADO_INICIAL, failure, mockFetch } from '@/test/mockFetch'
import { ESTADO_AUTENTICADO, renderWithProviders } from '@/test/render'
import { AuthProvider } from '@/shell/providers/AuthProvider'
import { DataProvider } from '@/shell/providers/DataProvider'
import { ModalProvider, useModal } from '@/shell/providers/ModalProvider'
import { Shell } from '@/shell/layout/Shell'

afterEach(() => {
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

describe('bootstrap fallido', () => {
  it('muestra el banner pegado arriba con Reintentar y al reintentar lo quita', async () => {
    const f = mockFetch({ 'GET /api/bootstrap': failure(500, 'sin datos') })
    render(
      <AuthProvider initialEstado={ESTADO_AUTENTICADO}>
        <DataProvider>
          <ModalProvider>
            <Shell />
          </ModalProvider>
        </DataProvider>
      </AuthProvider>,
    )
    const reintentar = await screen.findByRole('button', { name: 'Reintentar' })
    const banner = document.getElementById('err-banner') as HTMLElement
    expect(banner).toHaveTextContent('sin datos')
    expect(banner).toHaveClass('sticky')
    f.set('GET /api/bootstrap', ESTADO_INICIAL)
    await userEvent.click(reintentar)
    await waitFor(() => expect(banner).toHaveAttribute('hidden'))
    expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(2)
  })
})

describe('cambio de pestaña', () => {
  it('vuelve arriba', async () => {
    mockFetch()
    renderWithProviders(<Shell />)
    const scroll = vi.spyOn(window, 'scrollTo')
    await userEvent.click(within(document.getElementById('header-nav') as HTMLElement).getByText('Pasivos'))
    expect(scroll).toHaveBeenCalledWith(0, 0)
  })
})

function Abrir() {
  const { openModal } = useModal()
  return <button onClick={() => openModal('Prueba', <input aria-label="campo" />)}>abrir</button>
}

describe('modal', () => {
  const abrir = async () => {
    const user = userEvent.setup()
    renderWithProviders(<Abrir />)
    await user.click(screen.getByText('abrir'))
    return { user, fondo: document.getElementById('modal-overlay') as HTMLElement, campo: screen.getByLabelText('campo') }
  }

  it('bloquea el scroll del fondo mientras está abierto', async () => {
    const { user } = await abrir()
    expect(document.documentElement.style.overflow).toBe('hidden')
    await user.click(screen.getByRole('button', { name: 'Cerrar' }))
    expect(document.documentElement.style.overflow).toBe('')
  })

  it('un arrastre que empieza adentro y suelta en el fondo no cierra; un click en el fondo sí', async () => {
    const { user, fondo, campo } = await abrir()
    fireEvent.pointerDown(campo)
    fireEvent.click(fondo)
    expect(fondo).toHaveClass('open')
    await user.click(fondo)
    expect(fondo).not.toHaveClass('open')
  })
})
