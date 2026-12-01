import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { EmptyCard } from '@/components/EmptyCard'

describe('EmptyCard', () => {
  it('muestra título y texto', () => {
    render(<EmptyCard titulo="Sin tarjetas" texto="Agrega una." />)
    expect(screen.getByText('Sin tarjetas')).toBeInTheDocument()
    expect(screen.getByText('Agrega una.')).toBeInTheDocument()
  })

  it('sin texto solo pinta el título y conserva la clase empty', () => {
    const { container } = render(<EmptyCard titulo="Sin inversiones" />)
    expect(container.firstChild).toHaveClass('empty')
    expect(container.firstChild).toHaveTextContent(/^Sin inversiones$/)
  })
})
