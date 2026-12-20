import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { estado } from '@/test/factories'
import { failure, mockFetch } from '@/test/mockFetch'
import { ESTADO_AUTENTICADO, renderWithProviders } from '@/test/render'
import { AuthProvider } from '@/shell/providers/AuthProvider'
import { DataProvider } from '@/shell/providers/DataProvider'
import { ModalProvider } from '@/shell/providers/ModalProvider'
import { Shell } from '@/shell/layout/Shell'

const rotas = vi.hoisted(() => ({ activas: false }))
const { romper } = vi.hoisted(() => ({
  romper: <P extends object>(real: (p: P) => unknown) => (p: P) => {
    if (rotas.activas) throw new Error('rota')
    return real(p)
  },
}))
vi.mock('@/features/pasivos', async (orig) => {
  const real = await orig<typeof import('@/features/pasivos')>()
  return { ...real, Pasivos: romper(real.Pasivos) }
})
vi.mock('@/features/activos', async (orig) => {
  const real = await orig<typeof import('@/features/activos')>()
  return { ...real, Activos: romper(real.Activos) }
})

beforeEach(() => vi.useFakeTimers({ toFake: ['Date'], now: new Date(2026, 5, 15, 10, 30) }))
afterEach(() => {
  vi.unstubAllGlobals()
  vi.useRealTimers()
  rotas.activas = false
})

const nav = () => document.getElementById('header-nav') as HTMLElement
const sheet = () => document.querySelector<HTMLElement>('[data-slot="sheet-content"]')

describe('Shell', () => {
  it('tiene un h1 para lectores de pantalla', () => {
    renderWithProviders(<Shell />)
    expect(screen.getByRole('heading', { level: 1, name: 'Moni, finanzas personales' })).toBeInTheDocument()
  })

  it('es el único h1 aunque todas las pestañas estén montadas', async () => {
    mockFetch()
    renderWithProviders(<Shell />)
    await screen.findByRole('heading', { level: 2, name: 'Patrimonio' })
    expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1)
  })

  it('nav de escritorio y drawer con sus etiquetas', () => {
    renderWithProviders(<Shell />)
    expect(within(nav()).getAllByRole('button').map((b) => b.textContent)).toEqual([
      'Dashboard', 'Transacciones', 'Pasivos', 'Activos', 'Recurrentes', 'Ajustes',
    ])
    expect(document.getElementById('nav-drawer')).toBeNull()
  })

  it('el drawer muestra las etiquetas cortas al abrirse', async () => {
    const user = userEvent.setup()
    renderWithProviders(<Shell />)
    await user.click(screen.getByLabelText('Menú'))
    expect(within(sheet() as HTMLElement).getByText('Transacciones')).toBeInTheDocument()
  })

  it('cambiar de tab mueve active en nav, drawer y contenido', async () => {
    const user = userEvent.setup()
    renderWithProviders(<Shell />)
    expect(document.getElementById('tab-dashboard')).toHaveClass('active')
    await user.click(within(nav()).getByText('Pasivos'))
    expect(document.getElementById('tab-pasivos')).toHaveClass('active')
    expect(document.getElementById('tab-dashboard')).not.toHaveClass('active')
    expect(within(nav()).getByText('Pasivos')).toHaveClass('active')
    expect(within(nav()).getByText('Pasivos')).toHaveAttribute('aria-current', 'page')
    await user.click(screen.getByLabelText('Menú'))
    expect(document.querySelector('.nav-drawer-item.active')).toHaveTextContent('Pasivos')
  })

  it('cambiar de tab mueve el foco al encabezado de la tab nueva', async () => {
    mockFetch()
    const user = userEvent.setup()
    renderWithProviders(<Shell />)
    await screen.findByRole('heading', { level: 2, name: 'Patrimonio' })
    expect(document.activeElement).toBe(document.body)
    await user.click(within(nav()).getByText('Pasivos'))
    const destino = document.activeElement as HTMLElement
    expect(document.getElementById('tab-pasivos')).toContainElement(destino)
    expect(destino.tagName).toBe('H2')
  })

  it('FAB visible solo en tabs con acción', async () => {
    const user = userEvent.setup()
    renderWithProviders(<Shell />)
    const fab = screen.getByLabelText('Agregar')
    expect(fab).toHaveAttribute('hidden')
    for (const t of ['Transacciones', 'Pasivos', 'Activos', 'Recurrentes']) {
      await user.click(within(nav()).getByText(t))
      expect(fab).not.toHaveAttribute('hidden')
    }
    await user.click(within(nav()).getByText('Ajustes'))
    expect(fab).toHaveAttribute('hidden')
    await user.click(within(nav()).getByText('Dashboard'))
    expect(fab).toHaveAttribute('hidden')
  })

  it('FAB abre el formulario de la tab activa', async () => {
    const user = userEvent.setup()
    renderWithProviders(<Shell />)
    await user.click(within(nav()).getByText('Activos'))
    await user.click(screen.getByLabelText('Agregar'))
    expect(screen.getByText('Nuevo', { selector: '#modal-title' })).toBeInTheDocument()
  })

  it('drawer: abre con la hamburguesa, cierra con tab, backdrop y Escape', async () => {
    const user = userEvent.setup()
    renderWithProviders(<Shell />)
    await user.click(screen.getByLabelText('Menú'))
    await user.click(within(sheet() as HTMLElement).getByText('Activos'))
    await waitFor(() => expect(sheet()).toBeNull())
    expect(document.getElementById('tab-activos')).toHaveClass('active')
    await user.click(screen.getByLabelText('Menú'))
    await user.click(document.querySelector('[data-slot="sheet-overlay"]') as HTMLElement)
    await waitFor(() => expect(sheet()).toBeNull())
    await user.click(screen.getByLabelText('Menú'))
    await user.keyboard('{Escape}')
    await waitFor(() => expect(sheet()).toBeNull())
  })

  it('has-warning y su texto sale de estado.alertas', () => {
    renderWithProviders(<Shell />, { estado: estado({ alertas: { activos: true, texto_activos: '(desactualizado)' } }) })
    expect(within(nav()).getByText('Activos')).toHaveClass('has-warning')
    expect(within(nav()).getByText('Activos')).toHaveTextContent('(desactualizado)')
    expect(within(nav()).getByText('Pasivos')).not.toHaveClass('has-warning')
  })

  it('carga inicial: banner con el error del backend', async () => {
    mockFetch({ 'GET /api/bootstrap': failure(500, 'caído') })
    render(
      <AuthProvider initialEstado={ESTADO_AUTENTICADO}>
        <DataProvider>
          <ModalProvider>
            <Shell />
          </ModalProvider>
        </DataProvider>
      </AuthProvider>,
    )
    await waitFor(() => expect(document.getElementById('err-banner')).toHaveTextContent('caído'))
    expect(document.getElementById('err-banner')).not.toHaveAttribute('hidden')
  })

  it('el banner de error se puede cerrar con el botón', async () => {
    mockFetch({ 'GET /api/bootstrap': failure(500, 'caído') })
    render(
      <AuthProvider initialEstado={ESTADO_AUTENTICADO}>
        <DataProvider>
          <ModalProvider>
            <Shell />
          </ModalProvider>
        </DataProvider>
      </AuthProvider>,
    )
    await waitFor(() => expect(document.getElementById('err-banner')).not.toHaveAttribute('hidden'))
    await userEvent.setup().click(screen.getByRole('button', { name: 'Cerrar aviso' }))
    expect(document.getElementById('err-banner')).toHaveAttribute('hidden')
  })
})

describe('TabBoundary', () => {
  it('una tab que falla muestra el banner y no tumba al resto', () => {
    rotas.activas = true
    const spy = vi.spyOn(console, 'error').mockImplementation(() => undefined)
    renderWithProviders(<Shell />)
    const banner = document.getElementById('err-banner') as HTMLElement
    expect(banner).toHaveTextContent('Algo falló al mostrar esta sección. Recarga la página.')
    expect(banner).not.toHaveAttribute('hidden')
    expect(document.getElementById('tab-pasivos')).toBeInTheDocument()
    expect(document.getElementById('tab-dashboard')).toHaveClass('active')
    expect(screen.getByText('Lo que viene')).toBeInTheDocument()
    expect(spy).toHaveBeenCalledWith('render pasivos falló:', expect.any(Error))
    spy.mockRestore()
  })
})
