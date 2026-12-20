import { render, screen, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { PorCobrar } from '@/features/activos/cobrar'
import { META } from '@/test/meta'
import { mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'

afterEach(() => vi.unstubAllGlobals())

describe('lo que depende del backend', () => {
  it('el símbolo de moneda sale de meta', async () => {
    mockFetch({ 'GET /api/meta': { ...META, moneda: { codigo: 'USD', simbolo: 'US$' } } })
    vi.resetModules()
    const { Monto } = await import('@/components/Monto')
    const { EsperaMeta } = await import('@/components/EsperaMeta')
    render(<EsperaMeta><Monto valor={1500} tono="neutro" signo="" /></EsperaMeta>)
    await waitFor(() => expect(screen.getByText('US$1.500')).toBeInTheDocument())
  })

  it('el título de los saldados llega armado', async () => {
    const saldado = { id: 1, nombre: 'Ana', saldo_actual: 0, textos: { detalle: 'Prestado $100' } }
    mockFetch({ 'GET /api/por-cobrar/resumen': { total_actual: 0, items: [], terminados: [saldado], titulo_terminados: 'Ya pagaron: 1' } })
    renderWithProviders(<PorCobrar />)
    expect(await screen.findByText('Ya pagaron: 1')).toBeInTheDocument()
  })
})
