import { renderHook, screen, waitFor } from '@testing-library/react'
import { renderWithProviders } from '@/test/render'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { META } from '@/test/meta'
import { usePreview } from '@/shell/hooks/datos/usePreview'
import { TipoToggle } from '@/controls/inputs/TipoToggle'


afterEach(() => vi.unstubAllGlobals())

describe('TipoToggle', () => {
  it('marca la opción elegida, usa el tono por valor y notifica el cambio', async () => {
    const onChange = vi.fn()
    renderWithProviders(<TipoToggle value="ingreso" opciones={META.tipos_manuales} idPrefix="t" onChange={onChange} />)
    expect(screen.getByRole('group', { name: 'Tipo' })).toBeInTheDocument()
    expect(document.getElementById('t-ingreso')).toHaveClass('tipo-btn', 'ingreso', 'sel')
    await userEvent.click(screen.getByRole('button', { name: 'Gasto' }))
    expect(onChange).toHaveBeenCalledWith('gasto')
  })
})

describe('usePreview', () => {
  it('sin clave no pide; con clave pide una vez tras el debounce', async () => {
    const cargar = vi.fn(() => Promise.resolve({ n: 1 }))
    const { result, rerender } = renderHook(({ clave }) => usePreview(clave, cargar), { initialProps: { clave: null as string | null } })
    expect(cargar).not.toHaveBeenCalled()
    rerender({ clave: 'a' })
    await waitFor(() => expect(result.current).toEqual({ n: 1 }))
    expect(cargar).toHaveBeenCalledTimes(1)
    rerender({ clave: null })
    expect(result.current).toBeNull()
  })
})
