import { render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { failure, mockFetch } from '@/test/mockFetch'

async function cargarComponente() {
  vi.resetModules()
  return (await import('@/components/EsperaMeta')).EsperaMeta
}

beforeEach(() => vi.resetModules())
afterEach(() => vi.unstubAllGlobals())

describe('EsperaMeta', () => {
  it('muestra un skeleton hasta que llega meta y luego pinta el contenido', async () => {
    mockFetch()
    const EsperaMeta = await cargarComponente()
    render(<EsperaMeta>contenido</EsperaMeta>)
    expect(screen.getByRole('status', { name: 'Cargando' })).toBeInTheDocument()
    expect(screen.queryByText('contenido')).toBeNull()
    expect(await screen.findByText('contenido')).toBeInTheDocument()
  })

  it('si meta falla sigue en skeleton sin pintar el contenido', async () => {
    mockFetch({ 'GET /api/meta': failure(500, 'caído') })
    const EsperaMeta = await cargarComponente()
    render(<EsperaMeta>contenido</EsperaMeta>)
    await new Promise((r) => setTimeout(r, 20))
    expect(screen.queryByText('contenido')).toBeNull()
    expect(screen.getByRole('status', { name: 'Cargando' })).toBeInTheDocument()
  })
})
