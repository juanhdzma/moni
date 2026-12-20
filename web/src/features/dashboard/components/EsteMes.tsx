import { TEXTOS } from '@/lib/textos'
import { Bar, BarChart, CartesianGrid, XAxis } from 'recharts'
import { ChartContainer, ChartTooltip, ChartTooltipContent, type ChartConfig } from '@/components/ui/chart'
import { cargarEsteMes } from '@/lib/api'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import { Monto } from '@/components/Monto'
import { Skeleton } from '@/components/Skeleton'
import { FraseTexto, Panel, Total } from '@/components/Panel'

export function EsteMes() {
  const { cop } = useMoneda()
  const { data: r, error } = useVista('este-mes', cargarEsteMes, DEPENDENCIAS_DE_VISTA.esteMes)
  const config = {
    entro: { label: r?.etiqueta_ingresos ?? '', color: 'var(--cartera)' },
    salio: { label: r?.etiqueta_gastos ?? '', color: 'var(--pasivos)' },
  } satisfies ChartConfig
  return (
    <Panel id="dash-mes" error={error} titulo={r?.titulo ?? ''} frase={r ? <span id="stat-ahorro"><FraseTexto frase={r.frase} /></span> : <Skeleton className="h-5 w-2/3" />}>
      <dl className="space-y-1 text-body">
        <div className="flex items-baseline justify-between">
          <dt>{config.entro.label}</dt>
          <dd className="font-medium">{r ? <Monto valor={r.ingresos} tono={r.tono_ingresos} signo={r.signo_ingresos} /> : TEXTOS.sin_dato}</dd>
        </div>
        <div className="flex items-baseline justify-between">
          <dt>{config.salio.label}</dt>
          <dd className="font-medium">{r ? <Monto valor={r.gastos_firmado} tono={r.tono_gastos} signo={r.signo_gastos} /> : TEXTOS.sin_dato}</dd>
        </div>
      </dl>
      <Total label={r?.titulo_quedo ?? ''} valor={r ? <Monto valor={r.quedo} tono={r.tono_quedo} signo={r.signo_quedo} mostrarSigno="negativo" color="negativo" /> : TEXTOS.sin_dato} />
      <p className="mt-1 text-xs text-muted-foreground">{r?.texto_tarjeta}</p>
      {r && (
        <ChartContainer config={config} role="group" className="mt-4 aspect-auto h-grafico-mini w-full" aria-label={r.descripcion_grafico}>
          <BarChart data={r.meses} margin={{ left: 0, right: 0, top: 4, bottom: 0 }} barGap={2}>
            <CartesianGrid vertical={false} />
            <XAxis dataKey="mes" tickLine={false} axisLine={false} tickMargin={6} />
            <ChartTooltip cursor={false} content={<ChartTooltipContent formatter={(v, name) => <span className="flex w-full justify-between gap-3"><span className="text-muted-foreground">{name === 'entro' ? config.entro.label : config.salio.label}</span><span className="font-semibold">{cop(Number(v))}</span></span>} />} />
            <Bar dataKey="entro" fill="var(--color-entro)" radius={[3, 3, 0, 0]} animationDuration={500} />
            <Bar dataKey="salio" fill="var(--color-salio)" radius={[3, 3, 0, 0]} animationDuration={500} />
          </BarChart>
        </ChartContainer>
      )}
    </Panel>
  )
}
