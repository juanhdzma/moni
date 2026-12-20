import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { estado } from '@/test/factories'
import { renderWithProviders } from '@/test/render'
import { Transacciones } from '..'
import { failure } from '@/test/mockFetch'
import { META } from '@/test/meta'
import { URL_BASE, listado, mercado, salario, mockFetch, ui } from './fixtures'

beforeEach(() => vi.useFakeTimers({ toFake: ['Date'], now: new Date(2026, 5, 15, 10, 30) }))
afterEach(() => {
  vi.unstubAllGlobals()
  vi.useRealTimers()
})

describe('Transacciones tab', () => {
  it('al filtrar conserva las filas y el filtro elegido mientras llega la respuesta', async () => {
    mockFetch()
    const user = userEvent.setup()
    ui()
    await screen.findByText('Abril - 2026')
    vi.stubGlobal('fetch', vi.fn(() => new Promise<Response>(() => undefined)))
    await user.click(document.getElementById('f-mes-filter') as HTMLElement)
    await user.click(screen.getByRole('option', { name: 'marzo de 2026' }))
    expect(screen.getByText('Abril - 2026')).toBeInTheDocument()
    expect(screen.queryByRole('status', { name: 'Cargando' })).toBeNull()
    expect(document.getElementById('f-mes-filter')).toHaveTextContent('marzo de 2026')
    expect(document.getElementById('f-mes-filter')).toHaveAccessibleDescription('marzo de 2026')
  })

  it('pide GET /api/tx con orden y filtros por defecto y pinta lo devuelto', async () => {
    const f = mockFetch()
    ui()
    expect(await screen.findByText('Abril - 2026')).toBeInTheDocument()
    expect(f.callsTo('GET', URL_BASE)).toHaveLength(1)
    expect(screen.getByText('+$900.000')).toBeInTheDocument()
    expect(screen.getByText('Marzo - 2026')).toBeInTheDocument()
    expect(screen.getAllByText('Visa Oro')).toHaveLength(1)
    expect(screen.getAllByText('Efectivo / Débito').length).toBeGreaterThan(0)
    expect(document.querySelector('img[src="/assets/franquicias/visa.svg"]')).toBeInTheDocument()
    expect(screen.getByText('Te quedó')).toBeInTheDocument()
  })

  it('shows the loading row until the first load finishes', () => {
    mockFetch()
    renderWithProviders(<Transacciones active />, { loaded: false })
    expect(screen.getByRole('status', { name: 'Cargando' })).toBeInTheDocument()
    expect(screen.queryByText('Sin movimientos')).toBeNull()
  })

  it('shows empty state', async () => {
    mockFetch({ 'GET /api/tx': listado({ items: [], hay_movimientos: false, opciones: { meses: [], categorias: [], tipos: [] } }) })
    ui(estado())
    expect(await screen.findByText('Sin movimientos')).toBeInTheDocument()
    expect(screen.queryByRole('table')).toBeNull()
    expect(document.getElementById('tx-movimientos')).toBeNull()
    expect(document.getElementById('tx-resumen')).not.toHaveTextContent('$')
    expect(document.getElementById('f-mes-filter')).toBeNull()
  })

  it('ordena por header con click y teclado pidiendo col y dir al backend', async () => {
    const f = mockFetch()
    const user = userEvent.setup()
    ui()
    await screen.findByText('Abril - 2026')
    const fecha = screen.getByRole('columnheader', { name: 'Fecha' })
    expect(fecha.getAttribute('aria-sort')).toBe('descending')
    const monto = screen.getByRole('columnheader', { name: 'Monto' })
    await user.click(monto)
    await waitFor(() => expect(f.callsTo('GET', '/api/tx?col=monto&dir=-1&tipo=&mes=&cat=')).toHaveLength(1))
    expect(monto.getAttribute('aria-sort')).toBe('descending')
    expect(monto.className).toContain('active desc')
    expect(fecha.getAttribute('aria-sort')).toBe('none')
    monto.focus()
    await user.keyboard('{Enter}')
    await waitFor(() => expect(f.callsTo('GET', '/api/tx?col=monto&dir=1&tipo=&mes=&cat=')).toHaveLength(1))
    expect(monto.getAttribute('aria-sort')).toBe('ascending')
    await user.keyboard(' ')
    expect(monto.getAttribute('aria-sort')).toBe('descending')
  })

  it('sin grupo (col distinta de fecha) no pinta filas de grupo', async () => {
    mockFetch({ 'GET /api/tx': (c: { url: string }) => (c.url.includes('col=monto') ? listado({ items: [{ ...salario, grupo: null }, { ...mercado, grupo: null }] }) : listado()) })
    const user = userEvent.setup()
    ui()
    await screen.findByText('Abril - 2026')
    await user.click(screen.getByRole('columnheader', { name: 'Monto' }))
    await waitFor(() => expect(document.querySelector('.tx-group-row')).toBeNull())
    const montos = [...document.querySelectorAll('td[data-label="Monto"]')].map((c) => c.textContent)
    expect(montos[0]).toContain('900.000')
  })

  it('filtra por tipo: manda tipo al backend y pinta pills y resumen devueltos', async () => {
    const f = mockFetch({
      'GET /api/tx': (c: { url: string }) =>
        c.url.includes('tipo=gasto')
          ? listado({
              items: [mercado],
              filtros: { mes: '', cat: '' },
              pills: [{ campo: 'tipo', label: 'Gastos' }],
              resumen: { titulo: 'Te quedó con estos filtros', neto: -5000, neto_tono: 'negativo', neto_signo: '−', texto_cero: null, dato: { partes: [] }, segmentos: [{ key: 'Comida', label: 'Comida', valor: 5000, opacidad: 1 }] },
            })
          : listado(),
    })
    const user = userEvent.setup()
    ui()
    await screen.findByText('Abril - 2026')
    await user.click(screen.getByRole('button', { name: 'Filtros' }))
    expect(screen.getByRole('button', { name: 'Filtros' }).getAttribute('aria-expanded')).toBe('true')
    await user.click(screen.getByRole('button', { name: 'Tipo' }))
    await user.click(screen.getByRole('option', { name: 'Gastos' }))
    await waitFor(() => expect(f.callsTo('GET', '/api/tx?col=fecha&dir=-1&tipo=gasto&mes=&cat=')).toHaveLength(1))
    await waitFor(() => expect(screen.queryByText('Salario', { selector: 'td' })).toBeNull())
    expect(screen.getByText('Comida', { selector: 'td' })).toBeInTheDocument()
    const pills = document.getElementById('tx-filter-pills') as HTMLElement
    expect(pills.textContent).toContain('Gastos')
    expect(document.getElementById('filter-toggle-btn')?.className).toContain('has-filters')
    expect(screen.getByText('Te quedó con estos filtros')).toBeInTheDocument()
    await user.click(within(pills).getByRole('button', { name: 'Quitar filtro' }))
    await waitFor(() => expect(f.callsTo('GET', URL_BASE).length).toBeGreaterThan(1))
    expect(await screen.findByText('Salario', { selector: 'td' })).toBeInTheDocument()
  })

  it('manda mes y cat elegidos a las opciones devueltas por el backend', async () => {
    const f = mockFetch({
      'GET /api/tx': (c: { url: string }) => {
        const m = /mes=([^&]*)&cat=(.*)$/.exec(c.url)
        return listado({ filtros: { mes: m?.[1] ?? '', cat: decodeURIComponent(m?.[2] ?? '') } })
      },
    })
    const user = userEvent.setup()
    ui()
    await screen.findByText('Abril - 2026')
    await user.click(document.getElementById('f-mes-filter') as HTMLElement)
    await user.click(screen.getByRole('option', { name: 'marzo de 2026' }))
    await waitFor(() => expect(f.callsTo('GET', '/api/tx?col=fecha&dir=-1&tipo=&mes=2026-03&cat=')).toHaveLength(1))
    await user.click(document.getElementById('f-cat-filter') as HTMLElement)
    await user.click(screen.getByRole('option', { name: 'Comida' }))
    await waitFor(() => expect(f.callsTo('GET', '/api/tx?col=fecha&dir=-1&tipo=&mes=2026-03&cat=Comida')).toHaveLength(1))
  })

  it('row keyboard opens the edit form', async () => {
    mockFetch()
    const user = userEvent.setup()
    ui()
    const row = await screen.findByRole('button', { name: 'Editar Mercado' })
    expect(row.getAttribute('tabindex')).toBe('0')
    row.focus()
    await user.keyboard('{Enter}')
    expect(await screen.findByText('Editar movimiento')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Eliminar' })).toBeInTheDocument()
  })
})

describe('quitar pills', () => {
  it.each([
    ['mes', 'f-mes-filter', 'marzo de 2026', 'mes=2026-03&cat='],
    ['cat', 'f-cat-filter', 'Comida', 'mes=&cat=Comida'],
  ] as const)('quitar la pill de %s vuelve a pedir sin ese filtro', async (campo, id, opcion, query) => {
    const f = mockFetch({
      'GET /api/tx': (c: { url: string }) => (c.url.includes(query) ? listado({ filtros: { mes: campo === 'mes' ? '2026-03' : '', cat: campo === 'cat' ? 'Comida' : '' }, pills: [{ campo, label: opcion }] }) : listado()),
    })
    const user = userEvent.setup()
    ui()
    await screen.findByText('Abril - 2026')
    await user.click(document.getElementById(id) as HTMLElement)
    await user.click(screen.getByRole('option', { name: opcion }))
    await user.click(await screen.findByRole('button', { name: 'Quitar filtro' }))
    await waitFor(() => expect(f.callsTo('GET', URL_BASE)).toHaveLength(2))
    await waitFor(() => expect(document.querySelector('.filter-pill')).toBeNull())
    expect(document.getElementById(id)).not.toHaveTextContent(opcion)
  })
})

describe('filtros obsoletos', () => {
  it('si el backend normaliza el filtro, la UI se resetea al valor devuelto', async () => {
    const f = mockFetch({
      'GET /api/tx': (c: { url: string }) => (c.url.includes('mes=2026-03') ? listado({ filtros: { mes: '', cat: '' } }) : listado()),
    })
    const user = userEvent.setup()
    ui()
    await screen.findByText('Abril - 2026')
    await user.click(document.getElementById('f-mes-filter') as HTMLElement)
    await user.click(screen.getByRole('option', { name: 'marzo de 2026' }))
    await waitFor(() => expect(f.callsTo('GET', '/api/tx?col=fecha&dir=-1&tipo=&mes=2026-03&cat=').length).toBeGreaterThan(0))
    await waitFor(() => expect(document.getElementById('f-mes-filter')).toHaveTextContent('Todos los meses'))
    expect(document.querySelector('.filter-pill')).toBeNull()
  })
})

describe('fila y columnas desde el backend', () => {
  const transfer = { ...mercado, id: 3, tipo: 'transfer' as const, categoria: 'Pago pasivo', descripcion: '', editable: false, tono: 'neutro' as const, icono_url: '/assets/icons/efectivo.svg', monto_signo: '−' as const, tarjeta_id: null, grupo: 'Marzo - 2026' }

  it('editable decide si la fila es un botón; tono pinta el monto; icono_url elige el asset', async () => {
    mockFetch({ 'GET /api/tx': listado({ items: [salario, mercado, transfer] }) })
    ui()
    await screen.findByText('Abril - 2026'.replace('Abril', 'Marzo'))
    expect(screen.getByRole('button', { name: 'Editar Mercado' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Editar Pago pasivo' })).toBeNull()
    const montos = [...document.querySelectorAll('td[data-label="Monto"] span')]
    expect(montos.map((m) => m.className)).toEqual(['text-inversiones-text', 'text-pasivos', 'text-muted-foreground'])
    const iconos = [...document.querySelectorAll('td[data-label="Método de pago"] img')].map((i) => i.getAttribute('src'))
    expect(iconos).toEqual(['/assets/icons/efectivo.svg', '/assets/franquicias/visa.svg', '/assets/icons/efectivo.svg'])
  })

  it('el icono sale tal cual de icono_url, sin tabla de franquicias en el front', async () => {
    mockFetch({ 'GET /api/tx': listado({ items: [{ ...mercado, icono_url: '/assets/franquicias/otra.svg' }] }) })
    ui()
    await screen.findByText('Mercado')
    expect(document.querySelector('td[data-label="Método de pago"] img')).toHaveAttribute('src', '/assets/franquicias/otra.svg')
  })

  it('los th salen de meta: scope col, ordenables con foco y aria-sort, el resto inertes', async () => {
    const f = mockFetch()
    const user = userEvent.setup()
    ui()
    await screen.findByText('Abril - 2026')
    const heads = [...document.querySelectorAll('thead th')]
    expect(heads.map((h) => h.getAttribute('data-col'))).toEqual(['fecha', 'tipo', 'categoria', 'descripcion', 'monto', 'metodo_pago'])
    heads.forEach((h) => expect(h).toHaveAttribute('scope', 'col'))
    heads.forEach((h) => expect(h.hasAttribute('role')).toBe(false))
    const metodo = screen.getByRole('columnheader', { name: 'Método de pago' })
    expect(metodo.hasAttribute('tabindex')).toBe(false)
    expect(metodo.hasAttribute('aria-sort')).toBe(false)
    await user.click(metodo)
    expect(f.callsTo('GET', '/api/tx?col=metodo_pago&dir=1&tipo=&mes=&cat=')).toHaveLength(0)
    expect(screen.getByRole('columnheader', { name: 'Tipo' })).toHaveClass('hidden', 'sm:table-cell')
    expect(metodo).not.toHaveClass('hidden')
    expect(document.querySelector('table caption')).toHaveTextContent('Movimientos')
  })
})

describe('filtro que falla', () => {
  it('muestra el filtro elegido y elegirlo otra vez reintenta', async () => {
    const f = mockFetch({ 'GET /api/tx': (c: { url: string }) => (c.url.includes('tipo=gasto') ? failure(500, 'boom') : listado()) })
    const user = userEvent.setup()
    ui()
    await screen.findByText('Salario', { selector: 'td' })
    const trigger = document.getElementById('f-tipo-filter') as HTMLElement
    const elegirGastos = async () => {
      await user.click(trigger)
      await user.click(within(trigger.parentElement as HTMLElement).getByRole('option', { name: 'Gastos' }))
    }
    const pedidos = () => f.callsTo('GET', '/api/tx?col=fecha&dir=-1&tipo=gasto&mes=&cat=')
    await elegirGastos()
    await waitFor(() => expect(pedidos()).toHaveLength(1))
    await waitFor(() => expect(trigger).toHaveTextContent('Gastos'))
    await elegirGastos()
    await waitFor(() => expect(pedidos()).toHaveLength(2))
  })
})

describe('ver más', () => {
  const paginado = (c: { url: string }) =>
    c.url.includes('limite=100') ? listado({ items: [salario, mercado] }) : listado({ items: [salario], siguiente_limite: 100, texto_ver_mas: 'Ver más' })

  it('pide el siguiente limite del backend y vuelve a 50 al cambiar el orden', async () => {
    const f = mockFetch({ 'GET /api/tx': paginado })
    const user = userEvent.setup()
    ui()
    await user.click(await screen.findByRole('button', { name: 'Ver más' }))
    expect(await screen.findByText('Comida', { selector: 'td' })).toBeInTheDocument()
    expect(f.callsTo('GET', `${URL_BASE}&limite=100`)).toHaveLength(1)
    expect(screen.queryByRole('button', { name: 'Ver más' })).toBeNull()
    await user.click(screen.getByRole('columnheader', { name: 'Monto' }))
    await waitFor(() => expect(f.callsTo('GET', '/api/tx?col=monto&dir=-1&tipo=&mes=&cat=')).toHaveLength(1))
  })

  it('si falla conserva lo que ya estaba y permite reintentar', async () => {
    const f = mockFetch({ 'GET /api/tx': (c: { url: string }) => (c.url.includes('limite') ? failure(500, 'boom') : paginado(c)) })
    const user = userEvent.setup()
    ui()
    await user.click(await screen.findByRole('button', { name: 'Ver más' }))
    await waitFor(() => expect(f.callsTo('GET', `${URL_BASE}&limite=100`)).toHaveLength(1))
    expect(screen.getByText('Salario', { selector: 'td' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Ver más' }))
    await waitFor(() => expect(f.callsTo('GET', `${URL_BASE}&limite=100`)).toHaveLength(2))
  })
})

describe('orden inicial del listado', () => {
  it('sale de meta.defaults.orden_tx y nunca de un literal del front', async () => {
    vi.resetModules() // la meta ya precargada es otra: hacen falta módulos frescos
    const fresco = await import('./fixtures')
    const f = fresco.mockFetch({ 'GET /api/meta': { ...META, defaults: { ...META.defaults, orden_tx: { col: 'monto', dir: 1 } } } })
    const { cargarMetaUnaVez } = await import('@/shell/hooks/datos/useMeta')
    await cargarMetaUnaVez()
    fresco.ui()
    await waitFor(() => expect(f.callsTo('GET', '/api/tx?col=monto&dir=1&tipo=&mes=&cat=')).toHaveLength(1))
    expect(f.calls.filter((c) => c.method === 'GET' && c.url.startsWith('/api/tx?'))).toHaveLength(1)
    expect(await screen.findByRole('columnheader', { name: /Monto/ })).toHaveAttribute('aria-sort', 'ascending')
  })
})
