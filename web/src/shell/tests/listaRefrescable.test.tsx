import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { estadoVacio } from '@/test/factories'
import { DataProvider } from '@/shell/providers/DataProvider'
import { useListaRefrescable } from '@/shell/hooks/datos/useListaRefrescable'

function Harness({ cargar, variante }: { cargar: () => Promise<number>; variante?: number }) {
  const { data, status, refrescar } = useListaRefrescable('prueba', cargar, variante)
  return (
    <>
      <output data-testid="data">{data ?? '-'}</output>
      <output data-testid="status">{status.cls}</output>
      <button onClick={refrescar}>refrescar</button>
      <button onClick={() => status.ok('listo')}>avisar</button>
    </>
  )
}

const montar = (cargar: () => Promise<number>, variante?: number) => (
  <DataProvider initialEstado={estadoVacio()}>
    <Harness cargar={cargar} variante={variante} />
  </DataProvider>
)

describe('useListaRefrescable', () => {
  it('refrescar y cambiar la variante vuelven a cargar; expone el status', async () => {
    const user = userEvent.setup()
    let llamadas = 0
    const cargar = () => Promise.resolve(++llamadas)
    const { rerender } = render(montar(cargar, 0))
    await waitFor(() => expect(screen.getByTestId('data')).toHaveTextContent('1'))
    await user.click(screen.getByText('refrescar'))
    await waitFor(() => expect(screen.getByTestId('data')).toHaveTextContent('2'))
    rerender(montar(cargar, 1))
    await waitFor(() => expect(screen.getByTestId('data')).toHaveTextContent('3'))
    await user.click(screen.getByText('avisar'))
    expect(screen.getByTestId('status')).toHaveTextContent('ok')
  })
})
