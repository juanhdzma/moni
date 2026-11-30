import { CalendarDays, ChevronLeft, ChevronRight } from 'lucide-react'
import { useEffect, useId, useRef, useState, type CSSProperties, type KeyboardEvent } from 'react'
import { fmtDate } from '@/lib/format'
import { useData } from '@/shell/providers/DataProvider'
import { cn } from '@/lib/utils'
import {
  buildCells,
  etiquetaDia,
  formatValue,
  mismoDia,
  moverDia,
  parseDia,
  parseValue,
  sumarMeses,
  type Dia,
} from '@/controls/inputs/calendario'
import { IconButton } from '@/controls/forms/IconButton'
import { clearActivePopup, openPopup, repositionPopup } from '@/controls/inputs/popups'

const WEEKDAYS = ['L', 'M', 'M', 'J', 'V', 'S', 'D']

interface Props {
  value: string
  onChange: (value: string) => void
  id?: string
  style?: CSSProperties
  borrable?: boolean
}

export function DatePicker({ value, onChange, id, style, borrable = false }: Props) {
  const [open, setOpen] = useState(false)
  const { hoy } = useData().estado
  const [foco, setFoco] = useState<Dia>(() => parseDia(value || hoy))
  const [view, setView] = useState({ y: foco.y, m: foco.m })
  const panelId = useId()
  const wrapRef = useRef<HTMLDivElement>(null)
  const triggerRef = useRef<HTMLButtonElement>(null)
  const panelRef = useRef<HTMLDivElement>(null)
  const enfocar = useRef(false)

  const cerrar = () => {
    if (panelRef.current?.contains(document.activeElement)) triggerRef.current?.focus()
    setOpen(false)
  }

  const dismissRef = useRef<() => void>(() => undefined)
  useEffect(() => {
    dismissRef.current = cerrar
  })

  useEffect(() => {
    if (!open) return
    const dismiss = () => dismissRef.current()
    const reposition = () => {
      if (triggerRef.current && panelRef.current) repositionPopup(triggerRef.current, panelRef.current)
    }
    reposition()
    window.addEventListener('scroll', reposition, true)
    window.addEventListener('resize', reposition, true)
    openPopup(dismiss)
    return () => {
      window.removeEventListener('scroll', reposition, true)
      window.removeEventListener('resize', reposition, true)
      clearActivePopup(dismiss)
    }
  }, [open])

  useEffect(() => {
    if (!open) return
    if (triggerRef.current && panelRef.current) repositionPopup(triggerRef.current, panelRef.current)
    if (enfocar.current) {
      enfocar.current = false
      panelRef.current?.querySelector<HTMLElement>('[data-foco]')?.focus()
    }
  })

  const toggle = () => {
    if (open) {
      cerrar()
      return
    }
    const p = parseValue(value, hoy)
    if (!p) return
    setView({ y: p.y, m: p.m })
    setFoco(p)
    enfocar.current = true
    setOpen(true)
  }

  const finish = (valor: string) => {
    onChange(valor)
    cerrar()
  }

  const selectDay = (dia: Dia) => finish(formatValue(dia))

  const today = () => {
    if (hoy) selectDay(parseDia(hoy))
  }

  const nav = (delta: number) => {
    const nuevo = sumarMeses({ y: view.y, m: view.m, d: foco.d }, delta)
    setView({ y: nuevo.y, m: nuevo.m })
    setFoco(nuevo)
  }

  const enDias = (e: KeyboardEvent) => {
    const destino = moverDia(foco, e.key)
    if (!destino) return
    e.preventDefault()
    setFoco(destino)
    setView({ y: destino.y, m: destino.m })
    enfocar.current = true
  }

  const todayCell = hoy ? parseDia(hoy) : null
  const monthLabel = new Date(view.y, view.m, 1).toLocaleDateString('es-CO', { month: 'long', year: 'numeric' })
  const label = !value ? 'Seleccionar fecha' : fmtDate(value)

  return (
    <div
      ref={wrapRef}
      className="cdp"
      style={style}
      onBlur={(e) => {
        if (open && e.relatedTarget instanceof Node && !wrapRef.current?.contains(e.relatedTarget)) dismissRef.current()
      }}
    >
      <input
        className="cdp-enhanced cdp-native"
        type="date"
        value={value}
        tabIndex={-1}
        aria-hidden="true"
        onChange={(e) => onChange(e.target.value)}
      />
      <button
        type="button"
        ref={triggerRef}
        id={id}
        className={cn('cdp-trigger form-input', open && 'open')}
        aria-haspopup="dialog"
        aria-expanded={open}
        aria-controls={panelId}
        aria-describedby={`${panelId}-valor`}
        onClick={toggle}
      >
        <span id={`${panelId}-valor`} className="cdp-label">{label}</span>
        <CalendarDays aria-hidden="true" className="cdp-icon size-4" />
      </button>
      <div ref={panelRef} id={panelId} role="dialog" aria-label="Elegir fecha" className={cn('cdp-panel', open && 'open')}>
        {open && (
          <>
            <div className="cdp-nav">
              <IconButton label="Mes anterior" onClick={() => nav(-1)}>
                <ChevronLeft className="size-4" aria-hidden="true" />
              </IconButton>
              <div className="cdp-month" aria-live="polite">
                {monthLabel.charAt(0).toUpperCase() + monthLabel.slice(1)}
              </div>
              <IconButton label="Mes siguiente" onClick={() => nav(1)}>
                <ChevronRight className="size-4" aria-hidden="true" />
              </IconButton>
            </div>
            <div className="cdp-weekdays" aria-hidden="true">
              {WEEKDAYS.map((w, i) => (
                <span key={i}>{w}</span>
              ))}
            </div>
            <div className="cdp-days" onKeyDown={enDias}>
              {buildCells(view.y, view.m).map((c) => {
                const isToday = todayCell !== null && mismoDia(c, todayCell)
                const isSel = value !== '' && mismoDia(c, parseDia(value))
                const conFoco = mismoDia(c, foco)
                return (
                  <button
                    type="button"
                    key={`${c.y}-${c.m}-${c.d}`}
                    className={cn('cdp-day', c.dim && 'dim', isToday && 'today', isSel && 'sel')}
                    tabIndex={conFoco ? 0 : -1}
                    data-foco={conFoco ? '' : undefined}
                    aria-label={etiquetaDia(c)}
                    aria-pressed={isSel}
                    aria-current={isToday ? 'date' : undefined}
                    onClick={() => selectDay(c)}
                  >
                    {c.d}
                  </button>
                )
              })}
            </div>
            <div className="cdp-actions">
              <button type="button" className="cdp-today" onClick={today}>
                Hoy
              </button>
              {borrable && value !== '' && (
                <button type="button" className="cdp-today" onClick={() => finish('')}>
                  Borrar
                </button>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  )
}
