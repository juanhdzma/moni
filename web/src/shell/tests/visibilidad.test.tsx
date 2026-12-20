import { act, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { cargarCartera } from '@/lib/api'
import { useVista } from '@/shell/hooks/datos/useVista'
import { mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'

function Vista() {
  useVista('cartera', cargarCartera, ['cartera'])
  return null
}

const visibilidad = (estado: DocumentVisibilityState) => {
  vi.spyOn(document, 'visibilityState', 'get').mockReturnValue(estado)
  document.dispatchEvent(new Event('visibilitychange'))
}

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('volver a la app', () => {
  it('al quedar visible recarga bootstrap y vistas; al ocultarse no pide nada', async () => {
    const f = mockFetch()
    renderWithProviders(<Vista />)
    await waitFor(() => expect(f.callsTo('GET', '/api/cartera')).toHaveLength(1))
    visibilidad('hidden')
    await act(() => new Promise((r) => setTimeout(r, 20)))
    expect(f.callsTo('GET', '/api/cartera')).toHaveLength(1)
    expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(0)
    visibilidad('visible')
    await waitFor(() => expect(f.callsTo('GET', '/api/cartera')).toHaveLength(2))
    await waitFor(() => expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(1))
  })
})
