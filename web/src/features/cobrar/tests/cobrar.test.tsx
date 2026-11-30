import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { PorCobrar, openPorCobrarForm } from '@/features/cobrar'
import { useOpenerCtx } from '@/shell/hooks/acciones/openers'
import { estado } from '@/test/factories'
import { mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import type { PorCobrar as Fila } from '@/types'

const H = { 'X-Moni-Request': '1' }
const FILA: Fila = {
  id: 3, nombre: 'Amigo', monto_prestado: 1000, saldo_actual: 600, fecha: '2026-06-01', fecha_cobro: '', notas: '', activa: true,
  textos: {
    detalle: 'Prestado $1.000', cobrado: 'Cobrado $400', progreso: '40,0% cobrado', fecha_cobro: null,
    titulo_cobro: 'Registrar cobro · Amigo', titulo_prestar: 'Prestar más · Amigo', confirmar_eliminar: '¿Eliminar "Amigo"?',
  },
}

function Seccion() {
  const ctx = useOpenerCtx()
  return (
    <>
      <button type="button" onClick={() => openPorCobrarForm(ctx)}>nuevo</button>
      <PorCobrar />
    </>
  )
}

async function setup() {
  const f = mockFetch({
    'GET /api/por-cobrar/resumen': { total_actual: 600, items: [FILA], terminados: [], texto_vacio: { titulo: 'Vacío', texto: '' } },
    'GET /api/cobrar/3': FILA,
    'POST /api/cobrar/3/cobro': FILA,
    'POST /api/cobrar/3/prestar': FILA,
    'POST /api/cobrar': FILA,
  })
  renderWithProviders(<Seccion />, { estado: estado({ hoy: '2026-06-15' }) })
  await screen.findByText('Amigo')
  return { f, user: userEvent.setup() }
}

const escribir = async (user: ReturnType<typeof userEvent.setup>, id: string, texto: string) => {
  await waitFor(() => expect(document.getElementById(id)).not.toBeNull())
  await user.type(document.getElementById(id) as HTMLInputElement, texto)
}

afterEach(() => vi.unstubAllGlobals())

describe('Me deben', () => {
  it('registra un cobro', async () => {
    const { f, user } = await setup()
    await user.click(screen.getByRole('button', { name: 'Registrar cobro' }))
    await escribir(user, 'm-monto', '200')
    await user.click(document.querySelector('#modal-overlay .btn-accent') as HTMLElement)
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ method: 'POST', url: '/api/cobrar/3/cobro', headers: H, body: { monto: 200, notas: '', registrar_tx: true } })
  })

  it('presta más desde las acciones secundarias', async () => {
    const { f, user } = await setup()
    await user.click(screen.getByRole('button', { name: 'Más acciones' }))
    await user.click(screen.getByRole('button', { name: '+ Prestar' }))
    await escribir(user, 'm-monto', '50')
    await user.click(screen.getByRole('button', { name: 'Prestar' }))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ url: '/api/cobrar/3/prestar', body: { monto: 50 } })
  })

  it('crea un préstamo con crear_tx', async () => {
    const { f, user } = await setup()
    await user.click(screen.getByRole('button', { name: 'nuevo' }))
    await escribir(user, 'm-nombre', 'Otro')
    await escribir(user, 'm-prestado', '900')
    await user.click(screen.getByRole('button', { name: 'Agregar préstamo' }))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({
      method: 'POST', url: '/api/cobrar',
      body: { nombre: 'Otro', monto_prestado: 900, fecha: '2026-06-15', fecha_cobro: '', notas: '', crear_tx: true },
    })
  })
})
