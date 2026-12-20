import { fireEvent, screen, within } from '@testing-library/react'
import { etiquetaDia, parseDia } from '@/controls/inputs/calendario'

const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']

export const abrirAcciones = () => screen.queryAllByRole('button', { name: 'Más acciones' }).forEach((b) => fireEvent.click(b))

export function elegirFecha(iso: string, raiz: ParentNode = document): void {
  const trigger = raiz.querySelector<HTMLElement>('.cdp-trigger') as HTMLElement
  fireEvent.click(trigger)
  const panel = trigger.nextElementSibling as HTMLElement
  const dia = parseDia(iso)
  for (let i = 0; i < 60; i++) {
    const [mes = '', anio = ''] = (panel.querySelector('.cdp-month')?.textContent ?? '').toLowerCase().split(' de ')
    const faltan = (dia.y - Number(anio)) * 12 + dia.m - MESES.indexOf(mes)
    if (faltan === 0) break
    fireEvent.click(panel.querySelector(`[aria-label="Mes ${faltan > 0 ? 'siguiente' : 'anterior'}"]`) as HTMLElement)
  }
  fireEvent.click(panel.querySelector(`[aria-label="${etiquetaDia(dia)}"]`) as HTMLElement)
}

export const casillaRegistro = (): HTMLInputElement | null => document.querySelector<HTMLInputElement>('.advanced-toggle input[type="checkbox"]')

export const dialog = () => document.getElementById('modal-overlay') as HTMLElement
export const modal = () => within(dialog())
