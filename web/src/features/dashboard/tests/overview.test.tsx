import { fireEvent, render, screen, waitFor , within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { renderWithProviders } from '@/test/render'
import { mockFetch } from '@/test/mockFetch'
import { Dashboard } from '@/features/dashboard/index'
import { DataProvider } from '@/shell/providers/DataProvider'
import { ModalProvider } from '@/shell/providers/ModalProvider'
import { ESTE_MES, EVOLUCION, RESUMEN, frase, rutas, pill, stat } from './fixtures'

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('requests', () => {
  it('pide cada vista a su endpoint con los parámetros por defecto', async () => {
    const m = mockFetch(rutas())
    renderWithProviders(<Dashboard active />)
    await screen.findByText('Gym')
    const gets = m.calls.filter((c) => c.method === 'GET').map((c) => c.url)
    expect(gets).toEqual(
      expect.arrayContaining([
        '/api/dashboard/resumen',
        '/api/dashboard/evolucion?serie=patrimonio&periodo=6M',
        '/api/dashboard/este-mes',
        '/api/dashboard/gastos?periodo=1M',
        '/api/dashboard/movimientos',
        '/api/proximas-operaciones',
      ]),
    )
    expect(m.mutations()).toEqual([])
  })
})

describe('Patrimonio', () => {
  it('muestra la cifra y las partes tal como llegan del backend', async () => {
    mockFetch(rutas())
    renderWithProviders(<Dashboard active />)
    await waitFor(() => expect(stat('stat-networth')).toHaveTextContent('$1.320.000'))
    expect(stat('dash-patrimonio')).toHaveTextContent('+$720.000 proyectados en 12 meses')
    expect(stat('stat-cartera')).toHaveTextContent('$670.000')
    expect(stat('stat-inversiones')).toHaveTextContent('+$100k (+25,0%)')
    expect(stat('stat-activos')).toHaveTextContent('1 activo')
    expect(stat('stat-pasivos')).toHaveTextContent('−$150.000')
    expect(stat('stat-pasivos')).toHaveTextContent('$20.000/mes · 1 pasivo')
    expect(stat('stat-pasivos').querySelector('.text-pasivos')).toBeInTheDocument()
    expect(stat('stat-cartera').querySelector('.text-inversiones-text')).toBeInTheDocument()
    expect(stat('stat-activos').querySelector('.text-inversiones-text')).toBeInTheDocument()
  })

  it('muestra placeholder antes de la primera carga', () => {
    mockFetch(rutas())
    renderWithProviders(<Dashboard active />, { loaded: false })
    expect(document.getElementById('stat-networth')).toBeNull()
    expect(within(document.getElementById('dash-patrimonio') as HTMLElement).getByLabelText('Cargando')).toBeInTheDocument()
    expect(document.getElementById('stat-activos')).toBeNull()
  })
})

describe('Este mes en tu cartera', () => {
  it('muestra lo que entró, salió y quedó', async () => {
    mockFetch(rutas())
    renderWithProviders(<Dashboard active />)
    await waitFor(() => expect(stat('dash-mes')).toHaveTextContent('Entró+$1.000.000'))
    expect(stat('dash-mes')).toHaveTextContent('Salió−$200.000')
    expect(screen.getByText('−$200.000')).toHaveClass('text-pasivos')
    expect(stat('dash-mes')).toHaveTextContent('Te quedó$800.000')
    expect(stat('stat-ahorro')).toHaveTextContent('Te quedó el 80,0% de lo que entró.')
    expect(stat('stat-ahorro').querySelector('.text-inversiones-text')).toHaveTextContent('80,0%')
    expect(screen.getByLabelText('Entró y salió por mes, últimos 6 meses')).toBeInTheDocument()
  })

  it('avisa cuando salió más de lo que entró', async () => {
    mockFetch(rutas({ 'GET /api/dashboard/este-mes': { ...ESTE_MES, ingresos: 100000, gastos: 150000, gastos_firmado: -150000, quedo: -50000, tono_quedo: 'negativo', signo_quedo: '−', frase: { tipo: 'excedio', pct: 50, ...frase('Salió ', ['50,0%', 'negativo'], ' más de lo que entró.') } } }))
    renderWithProviders(<Dashboard active />)
    await waitFor(() => expect(stat('stat-ahorro')).toHaveTextContent('Salió 50,0% más de lo que entró.'))
    expect(stat('stat-ahorro').querySelector('.text-pasivos')).toHaveTextContent('50,0%')
    expect(stat('dash-mes')).toHaveTextContent('Te quedó−$50.000')
  })

  it('sin ingresos lo dice', async () => {
    mockFetch(rutas({ 'GET /api/dashboard/este-mes': { ...ESTE_MES, ingresos: 0, gastos: 0, gastos_firmado: 0, quedo: 0, tono_ingresos: 'neutro', tono_quedo: 'neutro', signo_ingresos: '', signo_gastos: '', signo_quedo: '', frase: { tipo: 'sin_ingresos', ...frase('Todavía no entró plata este mes.') } } }))
    renderWithProviders(<Dashboard active />)
    await waitFor(() => expect(stat('stat-ahorro')).toHaveTextContent('Todavía no entró plata este mes.'))
    expect(stat('dash-mes')).toHaveTextContent('Entró$0')
    expect(screen.getAllByText('$0', { selector: '#dash-mes dd span' })[0]).toHaveClass('text-muted-foreground')
  })
})

describe('Cómo vas', () => {
  it('muestra la frase del backend', async () => {
    mockFetch(rutas())
    renderWithProviders(<Dashboard active />)
    await waitFor(() => expect(stat('evol-resumen')).toHaveTextContent('Subiste +$720k desde fin de mar: de $600k a $1,3M.'))
    expect(pill('evol-period-pills', '6M')).toHaveAttribute('data-state', 'on')
  })

  it('cambiar período y serie pide el endpoint con serie y periodo', async () => {
    const m = mockFetch(rutas())
    renderWithProviders(<Dashboard active />)
    await waitFor(() => expect(stat('evol-resumen')).toHaveTextContent('Subiste'))
    fireEvent.click(pill('evol-period-pills', '3M'))
    await waitFor(() => expect(m.callsTo('GET', '/api/dashboard/evolucion?serie=patrimonio&periodo=3M')).toHaveLength(1))
    m.set('GET /api/dashboard/evolucion', { ...EVOLUCION, serie: 'inversiones', periodo: '3M', cambio: 0, desde: 500000, nombre_serie: 'Inversiones', descripcion_grafico: 'Evolución mensual de inversiones', frase: frase('Te mantuviste en inversiones desde fin de jun: de $500k a ', ['$500k', 'fuerte'], '.') })
    fireEvent.click(pill('evol-serie', 'Inversiones'))
    await waitFor(() => expect(m.callsTo('GET', '/api/dashboard/evolucion?serie=inversiones&periodo=3M')).toHaveLength(1))
    await waitFor(() => expect(stat('evol-resumen')).toHaveTextContent('Te mantuviste en inversiones desde fin de jun: de $500k a $500k.'))
  })

  it('el color del gráfico sale del tono de la serie', async () => {
    mockFetch(rutas({ 'GET /api/dashboard/evolucion': { ...EVOLUCION, tono: 'neutro' } }))
    renderWithProviders(<Dashboard active />)
    await waitFor(() => expect(stat('evol-resumen')).toHaveTextContent('Subiste'))
    expect(document.querySelector('style')?.textContent).toContain('--color-valor: var(--muted-foreground)')
  })
})

describe('Últimos movimientos', () => {
  it('lista los movimientos con signo y tinta por tipo', async () => {
    mockFetch(rutas())
    renderWithProviders(<Dashboard active />)
    await waitFor(() => expect(document.querySelectorAll('#recent-list .recent-item')).toHaveLength(3))
    const items = document.querySelectorAll('#recent-list .recent-item')
    expect(items[0]).toHaveTextContent('Pago pasivo')
    expect(items[0]?.querySelector('.recent-amount')).toHaveTextContent('−$100.000')
    expect(items[0]?.querySelector('.recent-amount > span')).toHaveClass('text-muted-foreground')
    expect(items[1]?.querySelector('.recent-amount > span')).toHaveClass('text-pasivos')
    expect(items[2]?.querySelector('.recent-amount > span')).toHaveClass('text-inversiones-text')
    expect(items[2]?.querySelector('.recent-amount')).toHaveTextContent('+$1.000.000')
  })

  it('muestra el estado vacío', async () => {
    mockFetch(rutas({ 'GET /api/dashboard/movimientos': { items: [], texto_vacio: { titulo: 'Nada por aquí', texto: 'Texto del backend' } } }))
    renderWithProviders(<Dashboard active />)
    expect(await screen.findByText('Nada por aquí')).toBeInTheDocument()
    expect(screen.getByText('Texto del backend')).toBeInTheDocument()
  })
})

describe('estado vacío en celular', () => {
  it('trae un botón de agregar que no se oculta en pantallas chicas', async () => {
    mockFetch(rutas({ 'GET /api/dashboard/resumen': { ...RESUMEN, texto_vacio: { titulo: 'Empieza aquí', texto: 'Registra algo' } } }))
    renderWithProviders(<Dashboard active />)
    await screen.findByText('Empieza aquí')
    const boton = await screen.findByRole('button', { name: 'Nuevo movimiento' })
    expect(boton).not.toHaveClass('hidden')
  })
})

describe('antes de la primera carga y errores', () => {
  const live = () =>
    render(
      <DataProvider>
        <ModalProvider>
          <Dashboard active />
        </ModalProvider>
      </DataProvider>,
    )

  it('no dibuja listas ni mensajes vacíos mientras llegan las vistas', () => {
    mockFetch(rutas())
    renderWithProviders(<Dashboard active />, { loaded: false })
    expect(document.getElementById('dash-upcoming')).toBeNull()
    expect(document.getElementById('recent-list')).toBeNull()
    expect(screen.queryByText('Sin gastos para este período')).toBeNull()
    expect(screen.queryByText('Sin transacciones')).toBeNull()
    expect(screen.queryByText('Sin operaciones en los próximos 45 días.')).toBeNull()
  })

  it('con el DataProvider real carga todo y dibuja', async () => {
    mockFetch(rutas())
    live()
    expect(await screen.findByText('Banco')).toBeInTheDocument()
    await waitFor(() => expect(stat('stat-networth')).toHaveTextContent('$1.320.000'))
  })
})
