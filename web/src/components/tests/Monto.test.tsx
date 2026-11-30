import { screen } from '@testing-library/react'
import { precargarMeta, renderWithProviders } from '@/test/render'
import { beforeAll, describe, expect, it } from 'vitest'
import { pct } from '@/lib/format'
import { Monto, Tendencia, Variacion } from '@/components/Monto'
import { Breakdown, BreakdownRow } from '@/controls/desglose/Breakdown'

beforeAll(precargarMeta)

const POS = { tono: 'positivo', signo: '+' } as const
const NEG = { tono: 'negativo', signo: '−' } as const
const CERO = { tono: 'neutro', signo: '' } as const

describe('tono', () => {
  it('cero es neutro: sin signo, sin flecha y con el chip neutro', () => {
    const { container } = renderWithProviders(<Monto valor={0} {...CERO} chip flecha />)
    expect(screen.getByText('$0')).toHaveClass('bg-muted text-muted-foreground')
    expect(container.querySelector('span svg')).toBeNull()
  })

  it('el tono del backend manda sobre el signo', () => {
    renderWithProviders(<Monto valor={-5000} tono="gasto" signo="−" />)
    expect(screen.getByText('−$5.000')).toHaveClass('text-pasivos')
  })

  it.each([
    ['ingreso', 'text-inversiones-text'],
    ['neutro', 'text-muted-foreground'],
    ['pasivos', 'text-pasivos'],
    ['cartera', 'text-inversiones-text'],
    ['activos', 'text-inversiones-text'],
    ['positivo', 'text-inversiones-text'],
    ['inversiones', 'text-inversiones-text'],
    ['negativo', 'text-pasivos'],
    ['alerta', 'text-alerta-text'],
    ['transfer', 'text-muted-foreground'],
    ['gasto', 'text-pasivos'],
  ] as const)('tono %s pinta %s', (tono, clase) => {
    renderWithProviders(<Monto valor={10} tono={tono} signo="+" />)
    expect(screen.getByText('+$10')).toHaveClass(clase)
  })

  it('negativo usa el chip de pasivos', () => {
    renderWithProviders(<Monto valor={-1} {...NEG} chip />)
    expect(screen.getByText('−$1')).toHaveClass('bg-pasivos/15 text-pasivos')
  })
})

describe('Monto', () => {
  it('muestra el signo del backend, el valor absoluto y el color del tono', () => {
    renderWithProviders(<Monto valor={-1500} {...NEG} />)
    expect(screen.getByText('−$1.500')).toHaveClass('text-pasivos')
  })

  it('positivo con sufijo y formato propio', () => {
    renderWithProviders(<Monto valor={12.5} {...POS} formato={pct} sufijo="%" />)
    expect(screen.getByText('+12,5%')).toHaveClass('text-inversiones-text')
  })

  it('no deriva el signo del valor: lo pinta tal como llega', () => {
    renderWithProviders(<Monto valor={10} tono="neutro" signo="" />)
    expect(screen.getByText('$10')).toBeInTheDocument()
  })

  it('variante chip y flecha', () => {
    const { container } = renderWithProviders(<Monto valor={10} {...POS} chip flecha />)
    expect(container.querySelector('span')).toHaveClass('bg-inversiones/15')
    expect(container.querySelector('svg')).toBeInTheDocument()
  })

  it('sufijo y formato propio se aplican al valor absoluto', () => {
    renderWithProviders(<Monto valor={-3} {...NEG} formato={(n) => `<${n}>`} sufijo=" pts" />)
    expect(screen.getByText('−<3> pts')).toBeInTheDocument()
  })

  it('sin chip el color es solo texto, sin fondo; con chip lleva el fondo', () => {
    const { rerender } = renderWithProviders(<Monto valor={-10} {...NEG} />)
    expect(screen.getByText('−$10').className).toBe('text-pasivos')
    rerender(<Monto valor={-10} {...NEG} chip />)
    expect(screen.getByText('−$10').className).toBe('bg-pasivos/15 text-pasivos')
  })
})

describe('Monto: cada "cuando"', () => {
  it.each([
    [CERO, 'siempre', '$0'],
    [CERO, 'negativo', '$0'],
    [CERO, 'ninguno', '$0'],
    [POS, 'siempre', '+$10'],
    [POS, 'negativo', '$10'],
    [POS, 'ninguno', '$10'],
    [NEG, 'siempre', '−$10'],
    [NEG, 'negativo', '−$10'],
    [NEG, 'ninguno', '$10'],
  ] as const)('signo %j con mostrarSigno=%s se pinta %s', (backend, mostrarSigno, texto) => {
    renderWithProviders(<Monto valor={backend === CERO ? 0 : 10} {...backend} mostrarSigno={mostrarSigno} color="ninguno" />)
    expect(screen.getByText(texto)).toBeInTheDocument()
  })

  it.each([
    [CERO, 'siempre', 'text-muted-foreground'],
    [CERO, 'negativo', null],
    [CERO, 'ninguno', null],
    [POS, 'siempre', 'text-inversiones-text'],
    [POS, 'negativo', null],
    [POS, 'ninguno', null],
    [NEG, 'siempre', 'text-pasivos'],
    [NEG, 'negativo', 'text-pasivos'],
    [NEG, 'ninguno', null],
  ] as const)('color %j con color=%s aplica %s', (backend, color, clase) => {
    renderWithProviders(<Monto valor={backend === CERO ? 0 : 10} {...backend} mostrarSigno="ninguno" color={color} className="base" />)
    const el = screen.getByText(backend === CERO ? '$0' : '$10')
    if (clase === null) expect(el.className).toBe('base')
    else expect(el).toHaveClass('base', clase)
  })

  it('el tono negativo activa color=negativo aunque el valor sea positivo', () => {
    renderWithProviders(<Monto valor={10} {...NEG} color="negativo" mostrarSigno="negativo" />)
    expect(screen.getByText('−$10')).toHaveClass('text-pasivos')
  })

  it('un tono no negativo no activa color=negativo aunque el valor sea negativo', () => {
    renderWithProviders(<Monto valor={-10} tono="gasto" signo="+" color="negativo" mostrarSigno="negativo" />)
    expect(screen.getByText('$10').className).toBe('')
  })

  it('flecha: sube con +, baja con − y no hay sin signo', () => {
    const { container, rerender } = renderWithProviders(<Monto valor={10} {...POS} flecha />)
    expect(container.querySelector('span svg')).toHaveClass('lucide-arrow-up')
    rerender(<Monto valor={-10} {...NEG} flecha />)
    expect(container.querySelector('span svg')).toHaveClass('lucide-arrow-down')
    rerender(<Monto valor={0} {...CERO} flecha />)
    expect(container.querySelector('span svg')).toBeNull()
  })

  it('por defecto no dibuja flecha', () => {
    const { container } = renderWithProviders(<Monto valor={10} {...POS} />)
    expect(container.querySelector('span svg')).toBeNull()
  })
})

describe('Tendencia', () => {
  it('tiñe el texto del backend según el tono', () => {
    renderWithProviders(<Tendencia {...NEG}>$5k (1,0%) perdido</Tendencia>)
    expect(screen.getByText('$5k (1,0%) perdido')).toHaveClass('text-pasivos')
  })
})

describe('Variacion', () => {
  it('el porcentaje comparte tono y signo con el valor', () => {
    renderWithProviders(<Variacion valor={-200} porcentaje={5} {...NEG} />)
    expect(screen.getByText('−$200')).toHaveClass('text-pasivos')
    expect(screen.getByText('−5,0%')).toHaveClass('text-pasivos')
  })
})

describe('Variacion dentro de Breakdown', () => {
  it('visible depende de la prop y la variación lleva signo y porcentaje', () => {
    renderWithProviders(
      <Breakdown id="b" visible={false}>
        <BreakdownRow id="r" label="Cambio">
          <Variacion valor={-5000} tono="negativo" signo="−" porcentaje={-2} />
        </BreakdownRow>
      </Breakdown>,
    )
    expect(document.getElementById('b')).not.toHaveClass('visible')
    expect(document.getElementById('r')).toHaveTextContent('−$5.000 (−2,0%)')
  })
})
