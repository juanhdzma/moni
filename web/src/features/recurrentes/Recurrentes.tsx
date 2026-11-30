import { Pause, Play } from 'lucide-react'
import { useId } from 'react'
import { BotonNuevo } from '@/components/BotonNuevo'
import { Monto } from '@/components/Monto'
import { FraseTexto, Panel, Resumen } from '@/components/Panel'
import { Skeleton } from '@/components/Skeleton'
import { IconButton } from '@/controls/forms/IconButton'
import { claseDeTono } from '@/components/tono'
import { cn } from '@/lib/utils'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useData } from '@/shell/providers/DataProvider'
import { cargarResumenRecurrentes, pausarRecurrente } from '@/lib/api'
import { useOpenerCtx } from '@/shell/hooks/acciones/openers'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import { TabContent, type TabProps } from '@/shell/layout/TabContent'
import { useMutations } from '@/shell/hooks/acciones/useMutations'
import type { Recurrente } from '@/types'
import { openRecurrenteForm, openRecurrenteFormById } from './forms/openers'

function RecCard({ r }: { r: Recurrente }) {
  const { cop } = useMoneda()
  const ctx = useOpenerCtx()
  const { accionOrBanner } = useMutations()
  const nextStr = r.proximo_pago?.texto ?? null
  const nombreId = useId()
  const toggle = () => accionOrBanner((o) => pausarRecurrente(r.id, o))
  const Icono = r.activo ? Pause : Play
  return (
    <li data-rec={r.id} data-inactive={r.activo ? undefined : ''} className="flex flex-wrap items-center gap-x-3 gap-y-1 py-2.5">
      <div className="min-w-0 flex-1 basis-40">
        <div id={nombreId} data-rec-name className={cn('truncate text-sm font-medium', !r.activo && 'text-muted-foreground')}>
          {r.nombre}
        </div>
        <div className="text-xs text-muted-foreground">
          {r.textos.detalle}
          {nextStr && (
            <>
              {' · '}
              <span data-rec-next className={cn('font-medium', r.activo && 'text-foreground')}>
                {nextStr}
              </span>
            </>
          )}
        </div>
        {r.notas && <div className="truncate text-xs text-muted-foreground">{r.notas}</div>}
      </div>
      <div className="text-right leading-tight">
        <div data-rec-amount className={cn('text-sm font-semibold', r.activo ? claseDeTono(r.mensual_tono).texto : 'text-muted-foreground')}>
          {cop(r.mensual)}
        </div>
        <div className="text-label text-muted-foreground">por mes</div>
      </div>
      <div className="flex shrink-0 items-center gap-1">
        <IconButton label={r.textos.aria_alternar} title={r.textos.accion_alternar} onClick={() => void toggle()}>
          <Icono className="size-4" strokeWidth={2.25} />
        </IconButton>
        <button
          type="button"
          aria-describedby={nombreId}
          onClick={() => openRecurrenteFormById(ctx, r.id)}
          className="h-8 cursor-pointer rounded-md px-2.5 max-sm:h-11 max-sm:px-3 text-sm font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
        >
          Editar
        </button>
      </div>
    </li>
  )
}

interface ListaProps {
  id: string
  titulo: string
  items: Recurrente[]
  loaded: boolean
}

function Lista({ id, titulo, items, loaded }: ListaProps) {
  if (loaded && !items.length) return null
  return (
    <Panel id={id} titulo={titulo}>
      {!loaded ? (
        <Skeleton className="h-10" />
      ) : (
        <ul className="divide-y">
          {items.map((r) => (
            <RecCard key={r.id} r={r} />
          ))}
        </ul>
      )}
    </Panel>
  )
}

export function Recurrentes({ active }: TabProps) {
  const ctx = useOpenerCtx()
  const { loaded: cargado } = useData()
  const { data, error } = useVista('rec', cargarResumenRecurrentes, DEPENDENCIAS_DE_VISTA.resumenRecurrentes)
  const loaded = cargado && data !== null
  return (
    <TabContent id="recurrentes" active={active}>
      <div className="space-y-4">
        <Resumen
          id="rec-total"
          titulo="Neto mensual"
          loaded={loaded}
          error={error}
          valor={data && <Monto valor={data.neto_mensual} tono={data.neto_mensual_tono} signo={data.neto_mensual_signo} color="negativo" />}
          color="bg-muted-foreground"
          segmentos={data?.segmentos ?? []}
          vacio={data?.texto_vacio}
          textoCero={data?.texto_cero}
          dato={data?.dato && <span className="text-muted-foreground"><FraseTexto frase={data.dato} /></span>}
          extra={
            <BotonNuevo label="Nuevo" onClick={() => openRecurrenteForm(ctx)} />
          }
        />
        {!data?.texto_vacio && (
          <div className="grid items-start gap-4 lg:grid-cols-2 lg:*:only:col-span-2">
            <Lista id="rec-ingresos" titulo="Ingresos recurrentes" items={data?.ingresos ?? []} loaded={loaded} />
            <Lista id="rec-gastos" titulo="Gastos fijos" items={data?.gastos ?? []} loaded={loaded} />
          </div>
        )}
      </div>
    </TabContent>
  )
}
