import { TEXTOS } from '@/lib/textos'
import { useState } from 'react'
import { Area, AreaChart, CartesianGrid, XAxis, YAxis } from 'recharts'
import { ChartContainer, ChartTooltip, ChartTooltipContent, type ChartConfig } from '@/components/ui/chart'
import { claseDeTono } from '@/components/tono'
import { cargarEvolucion } from '@/lib/api'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import type { PeriodoEvolucion, SerieEvolucion } from '@/types'
import { Skeleton } from '@/components/Skeleton'
import { FraseTexto, Panel, Periodos } from '@/components/Panel'

const OPACIDAD_RELLENO = { arriba: 0.25, abajo: 0.02 }
const RADIO_PUNTO_ACTIVO = 4

export function Evolucion() {
  const { cop } = useMoneda()
  const meta = useMeta()
  const [serieElegida, setSerie] = useState<SerieEvolucion | null>(null)
  const [periodoElegido, setPeriod] = useState<PeriodoEvolucion | null>(null)
  const serie = serieElegida ?? meta.defaults.serie_evolucion
  const period = periodoElegido ?? meta.defaults.periodo_evolucion
  const { data: ev, error } = useVista(`${serie}:${period}`, () => cargarEvolucion(serie, period), DEPENDENCIAS_DE_VISTA.evolucion)
  const loading = ev === null
  const datos = ev?.puntos ?? []
  const color = ev ? claseDeTono(ev.tono).variable : 'transparent'
  const config = { valor: { label: ev?.nombre_serie ?? '', color } } satisfies ChartConfig
  return (
    <Panel
      id="dash-evolucion"
      error={error}
      titulo={TEXTOS.dashboard.como_vas}
      extra={
        <div className="flex flex-wrap gap-2">
          <Periodos id="evol-serie" label={TEXTOS.dashboard.serie} options={meta.series_evolucion} value={serie} onChange={setSerie} />
          <Periodos id="evol-period-pills" label={TEXTOS.dashboard.periodo} options={meta.periodos.evolucion} value={period} onChange={setPeriod} />
        </div>
      }
      frase={
        ev ? (
          <span id="evol-resumen">
            <FraseTexto frase={ev.frase} />
          </span>
        ) : (
          <Skeleton className="h-5 w-2/3" />
        )
      }
    >
      {loading ? (
        <Skeleton className="h-grafico rounded-lg" />
      ) : (
        <ChartContainer config={config} role="group" className="aspect-auto h-grafico w-full" aria-label={ev?.descripcion_grafico}>
          <AreaChart data={datos} margin={{ left: 4, right: 8, top: 8, bottom: 0 }}>
            <defs>
              <linearGradient id="evol-fill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="var(--color-valor)" stopOpacity={OPACIDAD_RELLENO.arriba} />
                <stop offset="100%" stopColor="var(--color-valor)" stopOpacity={OPACIDAD_RELLENO.abajo} />
              </linearGradient>
            </defs>
            <CartesianGrid vertical={false} />
            <XAxis dataKey="mes" tickLine={false} axisLine={false} tickMargin={8} minTickGap={16} />
            <YAxis hide domain={['auto', 'auto']} />
            <ChartTooltip cursor={false} content={<ChartTooltipContent hideIndicator formatter={(v) => <span className="font-semibold">{cop(Number(v))}</span>} />} />
            <Area dataKey="valor" type="monotone" stroke="var(--color-valor)" strokeWidth={2} fill="url(#evol-fill)" dot={false} activeDot={{ r: RADIO_PUNTO_ACTIVO }} animationDuration={500} />
          </AreaChart>
        </ChartContainer>
      )}
    </Panel>
  )
}
