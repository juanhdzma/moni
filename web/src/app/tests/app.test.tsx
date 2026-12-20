import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test, vi } from 'vitest'
import { failure, mockFetch } from '@/test/mockFetch'
import { META } from '@/test/meta'
import { TEXTOS } from '@/lib/textos'

test('sin meta cargada la app muestra Reintentar y solo después pinta el Shell', async () => {
  vi.resetModules() // setup.ts precarga meta; aquí se necesita el módulo en frío
  const { default: App } = await import('../App')
  const api = mockFetch({ 'GET /api/meta': failure(500, 'Sin meta') })
  render(<App />)

  const reintentar = await screen.findByRole('button', { name: TEXTOS.comun.reintentar })
  expect(screen.getByRole('alert')).toHaveTextContent('Sin meta')
  expect(screen.queryByRole('navigation')).not.toBeInTheDocument()

  api.set('GET /api/meta', META)
  await userEvent.click(reintentar)
  expect((await screen.findAllByRole('navigation')).length).toBeGreaterThan(0)
})
