import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { failure, mockFetch } from '@/test/mockFetch'
import { META } from '@/test/meta'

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

  it('si meta falla muestra el error con Reintentar y al reintentar pinta el contenido', async () => {
    const f = mockFetch({ 'GET /api/meta': failure(500, 'caído') })
    const EsperaMeta = await cargarComponente()
    render(<EsperaMeta>contenido</EsperaMeta>)
    expect(await screen.findByRole('alert')).toHaveTextContent('caído')
    expect(screen.queryByText('contenido')).toBeNull()
    f.set('GET /api/meta', META)
    await userEvent.click(screen.getByRole('button', { name: 'Reintentar' }))
    expect(await screen.findByText('contenido')).toBeInTheDocument()
    expect(f.callsTo('GET', '/api/meta')).toHaveLength(2)
  })
})
