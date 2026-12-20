import type { ReactNode } from 'react'
import { openConFila, useCerrarYAbrir, type OpenerCtx } from '@/shell/hooks/acciones/openers'
import { cargarInversion } from '@/lib/api'
import type { Inversion } from '@/types'
import { AporteForm } from './AporteForm'
import { InversionForm } from './InversionForm'
import { RendimientoForm } from './RendimientoForm'
import { RetiroForm } from './RetiroForm'
import { ValorForm } from './ValorForm'
import { TEXTOS } from '@/lib/textos'

export function openInvForm(ctx: OpenerCtx, inv: Inversion | null = null, yaExistia = false): void {
  ctx.openModal(inv ? TEXTOS.inversion.titulo_edicion : TEXTOS.inversion.titulo_nueva, <InversionForm inv={inv} yaExistia={yaExistia} />)
}

export function openInvFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarInversion(id), (inv) => openInvForm(ctx, inv))
}

export function useEditarInversion(inv: Inversion): () => void {
  return useCerrarYAbrir((ctx) => openInvFormById(ctx, inv.id))
}

function openWithInv(ctx: OpenerCtx, id: number, titulo: keyof Inversion['textos'] & `titulo_${string}`, render: (inv: Inversion) => ReactNode): void {
  openConFila(ctx, () => cargarInversion(id), (inv) => ctx.openModal(inv.textos[titulo], render(inv)))
}

export const openInvYieldFormById = (ctx: OpenerCtx, id: number) =>
  openWithInv(ctx, id, 'titulo_rendimiento', (inv) => <RendimientoForm inv={inv} />)

export const openInvUpdateValueFormById = (ctx: OpenerCtx, id: number) =>
  openWithInv(ctx, id, 'titulo_valor', (inv) => <ValorForm inv={inv} />)

export const openInvAddMoreFormById = (ctx: OpenerCtx, id: number) =>
  openWithInv(ctx, id, 'titulo_aporte', (inv) => <AporteForm inv={inv} />)

export const openInvRetirarFormById = (ctx: OpenerCtx, id: number) =>
  openWithInv(ctx, id, 'titulo_retiro', (inv) => <RetiroForm inv={inv} />)
