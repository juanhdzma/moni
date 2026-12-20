import { TEXTOS } from '@/lib/textos'
import { useState } from 'react'
import { ChevronDown } from 'lucide-react'
import { cargarGastos } from '@/lib/api'
import { fmtDateShort } from '@/lib/format'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { cn } from '@/lib/utils'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import type { PeriodoGastos } from '@/types'
import { Skeleton } from '@/components/Skeleton'
import { Barra, FraseTexto, Panel, Periodos, Total } from '@/components/Panel'

const ANCHOS_ESQUELETO = [80, 55, 35]

export function Gastos() {
  const { cop } = useMoneda()
  const meta = useMeta()
  const [periodoElegido, setPeriod] = useState<PeriodoGastos | null>(null)
  const period = periodoElegido ?? meta.defaults.periodo_gastos
  const [abierta, setAbierta] = useState<string | null>(null)
  const { data: g, error } = useVista(period, () => cargarGastos(period), DEPENDENCIAS_DE_VISTA.gastos)
  const entries = g?.categorias ?? []
  const sel = abierta && entries.some((c) => c.categoria === abierta) ? abierta : null

  return (
    <Panel
      id="dash-gastos"
      error={error}
      titulo={TEXTOS.dashboard.en_que_se_va}
      extra={
        <Periodos
          id="gastos-period-pills"
          label={TEXTOS.dashboard.periodo_gastos}
          options={meta.periodos.gastos}
          value={period}
          onChange={(p) => {
            setPeriod(p)
            setAbierta(null)
          }}
        />
      }
      frase={
        g?.frase ? (
          <span id="gastos-frase">
            <FraseTexto frase={g.frase} />
          </span>
        ) : undefined
      }
    >
      {g === null ? (
        <div className="space-y-3">
          {ANCHOS_ESQUELETO.map((w) => (
            <Skeleton key={w} className="h-4" style={{ width: `${w}%` }} />
          ))}
        </div>
      ) : !entries.length ? (
        <p className="py-4 text-sm text-muted-foreground">{g.texto_vacio}</p>
      ) : (
        <>
          <ul id="gastos-categorias" className="-mx-2">
            {entries.map((c, idx) => {
              const cat = c.categoria
              const open = sel === cat
              return (
                <li key={cat}>
                  <button
                    type="button"
                    aria-expanded={open}
                    aria-controls={open ? `gasto-detalle-${idx}` : undefined}
                    onClick={() => setAbierta(open ? null : cat)}
                    className={cn(
                      'grid w-full cursor-pointer grid-cols-[minmax(0,7.5rem)_1fr_auto_auto] items-center gap-3 rounded-md px-2 py-1.5 text-left text-sm max-sm:min-h-11 transition-colors hover:bg-muted',
                      open && 'bg-muted',
                    )}
                  >
                    <span className="truncate">{cat}</span>
                    <Barra pct={c.pct} className={cn('bg-foreground/75 transition-opacity', sel && !open && 'opacity-30')} />
                    <span className="min-w-24 whitespace-nowrap text-right font-semibold">{cop(c.valor)}</span>
                    <ChevronDown aria-hidden="true" className={cn('size-3.5 text-muted-foreground transition-transform', open && 'rotate-180')} />
                  </button>
                  {open && (
                    <ul id={`gasto-detalle-${idx}`} className="mx-2 mb-2 divide-y rounded-md border text-small">
                      {c.detalle.map((t) => (
                        <li key={t.id} className="flex items-baseline gap-3 px-3 py-1.5">
                          <span className="w-fecha shrink-0 whitespace-nowrap text-muted-foreground">{fmtDateShort(t.fecha)}</span>
                          <span className="min-w-0 flex-1 truncate">{t.descripcion || t.categoria}</span>
                          <span className="font-medium">{cop(t.monto)}</span>
                        </li>
                      ))}
                      {c.restantes_texto && <li className="px-3 py-1.5 text-muted-foreground">{c.restantes_texto}</li>}
                    </ul>
                  )}
                </li>
              )
            })}
          </ul>
          <Total label={g.texto_total} valor={cop(g.total)} />
        </>
      )}
    </Panel>
  )
}
