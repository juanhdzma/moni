import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { FormFooter } from '@/controls/forms/FormFooter'
import { FormModal } from '@/controls/forms/FormModal'
import { pausarRecurrente } from '@/lib/api'
import { useGuardar } from '@/shell/hooks/acciones/useGuardar'
import { useMutations } from '@/shell/hooks/acciones/useMutations'
import { useData } from '@/shell/providers/DataProvider'
import { useModal } from '@/shell/providers/ModalProvider'
import { invalido, json, mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'

function Form() {
  const guardar = useGuardar()
  const { accion } = useMutations()
  return (
    <FormModal>
      <input aria-label="campo" />
      <FormFooter saveLabel="Guardar" onSave={() => void guardar(() => accion((o) => pausarRecurrente(1, false, o)))} />
    </FormModal>
  )
}

function Harness() {
  const { openModal } = useModal()
  const { accionOrBanner } = useMutations()
  const { banner } = useData()
  return (
    <>
      <button onClick={() => openModal('Primero', <Form />)}>abrir</button>
      <button onClick={() => openModal('Segundo', <div />)}>otro</button>
      <button onClick={() => void accionOrBanner((o) => pausarRecurrente(2, false, o), 'dos')}>fuera</button>
      <output data-testid="banner">{banner}</output>
    </>
  )
}

const pendiente = () => {
  let resolver: (r: Response) => void = () => undefined
  const promesa = new Promise<Response>((r) => (resolver = r))
  return { handler: () => promesa, responder: (r: Response) => resolver(r) }
}

function conRespuestaPendiente(ruta: string) {
  const espera = pendiente()
  const f = mockFetch()
  const normal = f.fn.getMockImplementation()!
  f.fn.mockImplementation((input, init) => {
    const res = normal(input, init)
    return input === ruta ? espera.handler() : res
  })
  return { f, responder: espera.responder }
}

afterEach(() => vi.unstubAllGlobals())

describe('doble envío', () => {
  it('clic, clic y Enter con la petición en curso mandan una sola', async () => {
    const user = userEvent.setup()
    const { f, responder } = conRespuestaPendiente('/api/rec/1/pausar')
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('abrir'))
    await user.dblClick(screen.getByRole('button', { name: 'Guardar' }))
    await user.type(screen.getByLabelText('campo'), '{Enter}')
    expect(f.mutations()).toHaveLength(1)
    responder(invalido('mal'))
    await waitFor(() => expect(document.getElementById('m-status')).toHaveTextContent('mal'))
    await user.click(screen.getByRole('button', { name: 'Guardar' }))
    expect(f.mutations()).toHaveLength(2)
  })

  it('un botón fuera de modal no repite mientras sigue en curso', async () => {
    const user = userEvent.setup()
    const { f, responder } = conRespuestaPendiente('/api/rec/2/pausar')
    renderWithProviders(<Harness />)
    await user.dblClick(screen.getByText('fuera'))
    expect(f.mutations()).toHaveLength(1)
    responder(json(null, 204))
  })

  it('si el modal se cerró el error va al banner y un éxito tardío no cierra el modal nuevo', async () => {
    const user = userEvent.setup()
    const { responder } = conRespuestaPendiente('/api/rec/1/pausar')
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('abrir'))
    await user.click(screen.getByRole('button', { name: 'Guardar' }))
    await user.click(screen.getByLabelText('Cerrar'))
    responder(invalido('mal'))
    await waitFor(() => expect(screen.getByTestId('banner')).toHaveTextContent('mal'))
  })

  it('un éxito tardío no cierra el modal que se abrió después', async () => {
    const user = userEvent.setup()
    const { f, responder } = conRespuestaPendiente('/api/rec/1/pausar')
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('abrir'))
    await user.click(screen.getByRole('button', { name: 'Guardar' }))
    await user.click(screen.getByText('otro'))
    responder(json(null, 204))
    await waitFor(() => expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(1))
    expect(document.getElementById('modal-overlay')).toHaveClass('open')
  })
})
