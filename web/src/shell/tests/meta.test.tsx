import { render, renderHook, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { failure, mockFetch } from '@/test/mockFetch'
import { META } from '@/test/meta'

type ModuloMeta = typeof import('@/shell/hooks/datos/useMeta')

async function modulo(): Promise<ModuloMeta> {
  vi.resetModules()
  return import('@/shell/hooks/datos/useMeta')
}

beforeEach(() => vi.resetModules())
afterEach(() => vi.unstubAllGlobals())

describe('cargarMetaUnaVez', () => {
  it('varias llamadas simultáneas comparten un solo fetch y devuelven la misma meta', async () => {
    const f = mockFetch()
    const { cargarMetaUnaVez } = await modulo()
    const [a, b] = await Promise.all([cargarMetaUnaVez(), cargarMetaUnaVez()])
    expect(a).toEqual(META)
    expect(b).toBe(a)
    expect(f.callsTo('GET', '/api/meta')).toHaveLength(1)
  })

  it('una vez resuelta no vuelve a pedir', async () => {
    const f = mockFetch()
    const { cargarMetaUnaVez } = await modulo()
    await cargarMetaUnaVez()
    await cargarMetaUnaVez()
    expect(f.callsTo('GET', '/api/meta')).toHaveLength(1)
  })

  it('si falla, el error se propaga y la siguiente llamada reintenta', async () => {
    const f = mockFetch({ 'GET /api/meta': failure(500, 'caído') })
    const { cargarMetaUnaVez } = await modulo()
    await expect(cargarMetaUnaVez()).rejects.toThrow('caído')
    f.set('GET /api/meta', META)
    expect(await cargarMetaUnaVez()).toEqual(META)
    expect(f.callsTo('GET', '/api/meta')).toHaveLength(2)
  })
})

describe('useCargaMeta y useMeta', () => {
  function Mostrar({ useCargaMeta }: { useCargaMeta: ModuloMeta['useCargaMeta'] }) {
    return <output data-testid="m">{useCargaMeta().meta?.entidades.length ?? '-'}</output>
  }

  it('useCargaMeta empieza en null y entrega la meta cuando llega', async () => {
    mockFetch()
    const { useCargaMeta } = await modulo()
    const { result } = renderHook(() => useCargaMeta())
    expect(result.current.meta).toBeNull()
    await waitFor(() => expect(result.current.meta).toEqual(META))
  })

  it('dos componentes comparten un solo fetch', async () => {
    const f = mockFetch()
    const { useCargaMeta } = await modulo()
    render(
      <>
        <Mostrar useCargaMeta={useCargaMeta} />
        <Mostrar useCargaMeta={useCargaMeta} />
      </>,
    )
    await waitFor(() => expect(screen.getAllByTestId('m').every((n) => n.textContent === String(META.entidades.length))).toBe(true))
    expect(f.callsTo('GET', '/api/meta')).toHaveLength(1)
  })

  it('con la meta ya resuelta useMeta la entrega en el primer render sin volver a pedirla', async () => {
    const f = mockFetch()
    const { cargarMetaUnaVez, useMeta } = await modulo()
    await cargarMetaUnaVez()
    const { result } = renderHook(() => useMeta())
    expect(result.current).toEqual(META)
    expect(f.callsTo('GET', '/api/meta')).toHaveLength(1)
  })

  it('useMeta antes de cargar la meta falla en vez de pintar sin ella', async () => {
    mockFetch()
    const { useMeta } = await modulo()
    vi.spyOn(console, 'error').mockImplementation(() => undefined)
    expect(() => renderHook(() => useMeta())).toThrow('fuera de EsperaMeta')
    vi.restoreAllMocks()
  })

  it('si el fetch falla useCargaMeta deja la meta en null y expone el error', async () => {
    mockFetch({ 'GET /api/meta': failure(500, 'caído') })
    const { useCargaMeta } = await modulo()
    const { result } = renderHook(() => useCargaMeta())
    await waitFor(() => expect(result.current.error).toBe('caído'))
    expect(result.current.meta).toBeNull()
  })
})
