import { screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { recurrente, estado } from '@/test/factories'
import { mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import { Recurrentes } from '@/features/recurrentes'
import userEvent from '@testing-library/user-event'
import { expectLabels, modalBody } from '@/test/labels'

afterEach(() => vi.unstubAllGlobals())

describe('textos y tono del backend', () => {
  it('el color del mensual sale de mensual_tono y el boton usa los textos de la fila', async () => {
    const base = recurrente({ id: 2, nombre: 'Netflix', tipo: 'gasto', mensual: 30000 })
    const raro = { ...base, mensual_tono: 'cartera' as const, textos: { ...base.textos, aria_alternar: 'Frenar Netflix', accion_alternar: 'Frenar', detalle: 'Cada mes: texto del backend' } }
    mockFetch({
      'GET /api/rec/resumen': { neto_mensual: 0, neto_mensual_tono: 'neutro', neto_mensual_signo: '', dato: { partes: [] }, segmentos: [], ingresos: [], gastos: [raro], texto_vacio: null, texto_cero: null },
    })
    renderWithProviders(<Recurrentes active />)
    expect(await screen.findByRole('button', { name: 'Frenar Netflix' })).toHaveAttribute('title', 'Frenar')
    expect(screen.getByText('Cada mes: texto del backend')).toBeInTheDocument()
    expect(document.querySelector('[data-rec-amount]')).toHaveClass('text-inversiones-text')
  })
})

describe('labels', () => {
  it('el form de recurrente se encuentra por sus labels', async () => {
    mockFetch()
    renderWithProviders(<Recurrentes active />, { estado: estado() })
    await userEvent.click(screen.getByText('Nuevo'))
    expectLabels(modalBody(), {
      Nombre: 'm-nombre',
      'Monto (COP)': 'm-monto',
      Frecuencia: 'm-frecuencia',
      'Fecha inicio (opcional)': 'm-fecha',
      'Notas (opcional)': 'm-notas',
    })
    expect(within(modalBody()).getByRole('group', { name: 'Tipo' })).toBeInTheDocument()
  })
})
