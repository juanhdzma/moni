import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'
import { Activos } from '@/features/activos'
import { activo, estado } from '@/test/factories'
import { mockFetch, previewConMonto } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import { abrirAcciones } from '@/test/ui'

export const a1 = activo({ id: 4, nombre: 'Casa', valor_inicial: 100000, valor_actual: 150000, fecha_adquisicion: '2026-01-02', cambio: 50000, cambio_tono: 'positivo', cambio_signo: '+', cambio_pct: 50 })

export const resumenDe = (activos: typeof a1[]) => ({ total_actual: activos.reduce((s, a) => s + a.valor_actual, 0), items: activos })

export const heroDe = (total: number) => ({
  total, ganancia_tono: 'positivo', ganancia_signo: '+', mostrar_ganancia: true,
  texto_ganancia: '$50.000 (50,0%) ganado en inversiones y bienes', texto_posiciones: ' · 1 posición', texto_vacio: null, texto_cero: null,
  segmentos: [{ key: 'activos', label: 'Bienes', valor: total, opacidad: 1, tono: 'activos' }],
})

export async function nuevoBien(user: ReturnType<typeof userEvent.setup>) {
  await user.click(screen.getByRole('button', { name: 'Nuevo' }))
  await user.click(await screen.findByRole('button', { name: 'Bien' }))
}

export async function setup(activos = [a1]) {
  const f = mockFetch({
    'GET /api/mis-activos/resumen': activos.length ? heroDe(150000) : { ...heroDe(0), segmentos: [], mostrar_ganancia: false, texto_posiciones: null, texto_vacio: { titulo: 'Sin activos aún', texto: 'Registra un bien con el botón Nuevo.' } },
    'GET /api/activos/resumen': resumenDe(activos),
    'POST /api/activo/4/valor/preview': previewConMonto('nuevo_valor', { delta: 30000, delta_tono: 'positivo', delta_signo: '+', total: 80000, total_tono: 'positivo', total_signo: '+', total_pct: 80 }),
    'POST /api/activo/4/venta/preview': previewConMonto('precio', { vs_inicial: 50000, vs_inicial_tono: 'positivo', vs_inicial_signo: '+', vs_actual: 0, vs_actual_tono: 'neutro', vs_actual_signo: '' }),
  })
  renderWithProviders(<Activos active />, { estado: estado({ hoy: '2026-06-15', activos }) })
  if (activos.length) await waitFor(() => expect(document.querySelectorAll('#activos-grid > *')).not.toHaveLength(0))
  else await screen.findByText('Sin activos aún')
  abrirAcciones()
  const guardados = () => f.mutations().filter((c) => !c.url.endsWith('/preview'))
  return { f, guardados, user: userEvent.setup({ advanceTimers: vi.advanceTimersByTime }) }
}
