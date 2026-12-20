import { render, screen } from '@testing-library/react'
import { expect, it } from 'vitest'
import { Skeleton } from '@/components/Skeleton'

it('renderiza un nodo accesible y respeta atributos y clases recibidas', () => {
  render(<Skeleton className="h-4 w-8" aria-label="Cargando" />)
  const nodo = screen.getByLabelText('Cargando')
  expect(nodo).toBeInTheDocument()
  expect(nodo).toHaveClass('h-4', 'w-8')
})
