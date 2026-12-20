import type { Tono } from '@/types'

interface ClaseTono {
  texto: string
  fondo: string
  chip: string
  variable: string
}

const positivo: ClaseTono = { texto: 'text-inversiones-text', fondo: 'bg-inversiones', chip: 'bg-inversiones/15 text-inversiones-text', variable: 'var(--inversiones)' }
const negativo: ClaseTono = { texto: 'text-pasivos', fondo: 'bg-pasivos', chip: 'bg-pasivos/15 text-pasivos', variable: 'var(--pasivos)' }
const neutro: ClaseTono = { texto: 'text-muted-foreground', fondo: 'bg-muted-foreground', chip: 'bg-muted text-muted-foreground', variable: 'var(--muted-foreground)' }

const TONO_A_CLASE = {
  positivo,
  ingreso: positivo,
  inversiones: positivo,
  negativo,
  pasivos: negativo,
  alerta: { texto: 'text-alerta-text', fondo: 'bg-alerta', chip: 'bg-alerta/15 text-alerta-text', variable: 'var(--alerta)' },
  neutro,
  transfer: neutro,
  gasto: negativo,
  cartera: { ...positivo, fondo: 'bg-cartera', variable: 'var(--cartera)' },
  activos: { ...positivo, fondo: 'bg-activos', variable: 'var(--activos)' },
} satisfies Record<Tono, ClaseTono>

export const claseDeTono = (tono: Tono): ClaseTono => TONO_A_CLASE[tono]
