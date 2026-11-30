import { screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import { Activos } from '@/features/activos'
import { Pasivos } from '@/features/pasivos'
import { Recurrentes } from '@/features/recurrentes'

beforeEach(() => {
  mockFetch()
})

afterEach(() => {
  vi.unstubAllGlobals()
})

const casos = [
  ['pasivos-total', Pasivos],
  ['activos-total', Activos],
  ['rec-total', Recurrentes],
] as const

describe('placeholders antes de la primera carga', () => {
  it.each(casos)('%s muestra skeleton hasta que carga', async (id, Tab) => {
    const { unmount } = renderWithProviders(<Tab active />, { loaded: false })
    expect(document.getElementById(id)?.querySelector('.skeleton')).toBeInTheDocument()
    unmount()
    renderWithProviders(<Tab active />)
    await waitFor(() => expect(document.getElementById(id)?.querySelector('.skeleton')).toBeNull())
  })
})

const contenedores = [
  ['pasivos', Pasivos, ['pasivos-grid-credito', 'pasivos-grid-tarjeta', 'pasivos-terminados']],
] as const

describe('contenedores vacíos antes de la primera carga', () => {
  it.each(contenedores)('%s no muestra vacíos hasta que carga', async (_nombre, Tab, ids) => {
    const { unmount } = renderWithProviders(<Tab active />, { loaded: false })
    for (const id of ids) expect(document.getElementById(id)).toBeEmptyDOMElement()
    unmount()
    renderWithProviders(<Tab active />, { loaded: true })
    expect(await screen.findByText('No registraste pasivos')).toBeInTheDocument()
  })

  it('activos no muestra el vacío antes de que responda el resumen', async () => {
    renderWithProviders(<Activos active />, { loaded: true })
    expect(screen.queryByText('Todavía no registraste activos')).toBeNull()
    expect(await screen.findByText('Todavía no registraste activos')).toBeInTheDocument()
  })

  it('recurrentes conserva los títulos de sección y no muestra vacíos hasta que carga', async () => {
    const { unmount } = renderWithProviders(<Recurrentes active />, { loaded: false })
    expect(screen.getByText('Ingresos recurrentes')).toBeInTheDocument()
    expect(screen.getByText('Gastos fijos')).toBeInTheDocument()
    expect(screen.queryByText('No registraste recurrentes')).toBeNull()
    unmount()
    renderWithProviders(<Recurrentes active />, { loaded: true })
    expect(await screen.findByText('No registraste recurrentes')).toBeInTheDocument()
  })
})
