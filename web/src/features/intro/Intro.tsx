import { useState } from 'react'
import { CLASE_TARJETA } from '@/components/Panel'
import { Skeleton } from '@/components/Skeleton'
import { openActivoForm } from '@/features/activos'
import { openCarteraForm } from '@/features/cartera'
import { openPorCobrarForm } from '@/features/cobrar'
import { openInvForm } from '@/features/inversiones'
import { openPasivoForm } from '@/features/pasivos'
import { openRecurrenteForm } from '@/features/recurrentes'
import { cargarIntro, guardarIntro } from '@/lib/api'
import { cn } from '@/lib/utils'
import { useMutations } from '@/shell/hooks/acciones/useMutations'
import { useOpenerCtx, type OpenerCtx } from '@/shell/hooks/acciones/openers'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import { TabContent, type TabProps } from '@/shell/layout/TabContent'
import { useData } from '@/shell/providers/DataProvider'
import type { PasoIntro } from '@/types'

const ABRIR: Record<PasoIntro['id'], (ctx: OpenerCtx) => void> = {
  cartera: openCarteraForm,
  pasivos: (ctx) => openPasivoForm(ctx, null, true),
  inversiones: (ctx) => openInvForm(ctx, null, true),
  por_cobrar: (ctx) => openPorCobrarForm(ctx, null, true),
  activos: (ctx) => openActivoForm(ctx, null, true),
  recurrentes: (ctx) => openRecurrenteForm(ctx),
}

export function Intro({ active }: TabProps) {
  const ctx = useOpenerCtx()
  const { loaded, conBanner } = useData()
  const { accion, accionOrBanner } = useMutations()
  const [indice, setIndice] = useState(0)
  const { data, error } = useVista(loaded ? 'intro' : null, cargarIntro, DEPENDENCIAS_DE_VISTA.intro)
  const paso = data?.pasos[indice]
  const ultimo = !!data && indice === data.pasos.length - 1

  const agregar = async (id: PasoIntro['id']) => {
    if (await conBanner(() => accion((o) => guardarIntro(true, o)), { recargar: true })) ABRIR[id](ctx)
  }
  const cerrar = () => void accionOrBanner((o) => guardarIntro(false, o))

  return (
    <TabContent id="inicio" active={active}>
      {error && (
        <p role="alert" className="text-sm text-pasivos">
          {error}
        </p>
      )}
      {!data || !paso ? (
        !error && <Skeleton className="h-64" />
      ) : (
        <div className="mx-auto max-w-3xl space-y-4">
          <div>
            <h2 className="text-xl font-semibold">{data.titulo}</h2>
            <p className="text-sm text-muted-foreground">{data.texto}</p>
          </div>
          <ol className="grid grid-cols-3 gap-1.5 sm:flex">
            {data.pasos.map((p, i) => (
              <li key={p.id} className="min-w-0 flex-1">
                <button
                  type="button"
                  aria-current={i === indice ? 'step' : undefined}
                  onClick={() => setIndice(i)}
                  className={cn(
                    'w-full cursor-pointer truncate border-t-[3px] pt-1.5 pb-2 text-left text-xs',
                    i === indice ? 'border-foreground text-foreground' : p.items.length ? 'border-inversiones text-muted-foreground' : 'text-muted-foreground',
                  )}
                >
                  {p.etiqueta}
                </button>
              </li>
            ))}
          </ol>
          <section aria-labelledby="intro-paso-titulo" className={CLASE_TARJETA}>
            <p className="text-xs text-muted-foreground">{paso.contador}</p>
            <h3 id="intro-paso-titulo" className="text-xl font-semibold">
              {paso.titulo}
            </h3>
            <p className="mb-4 text-sm text-muted-foreground">{paso.texto}</p>
            {paso.items.length > 0 && (
              <ul className="mb-4 divide-y border-y">
                {paso.items.map((item) => (
                  <li key={item.id} className="flex justify-between gap-3 py-3 text-sm">
                    <span className="min-w-0 truncate">{item.nombre}</span>
                    {item.valor && <strong className="font-semibold">{item.valor}</strong>}
                  </li>
                ))}
              </ul>
            )}
            <button type="button" className="btn btn-accent btn-sm" onClick={() => void agregar(paso.id)}>
              {paso.boton}
            </button>
          </section>
          <div className="flex items-center justify-between gap-2">
            {indice > 0 ? (
              <button type="button" className="btn btn-dim btn-sm" onClick={() => setIndice(indice - 1)}>
                {data.atras}
              </button>
            ) : (
              <span />
            )}
            <div className="flex gap-2">
              {!ultimo && (
                <button type="button" className="btn btn-dim btn-sm" onClick={cerrar}>
                  {data.cerrar}
                </button>
              )}
              <button type="button" className="btn btn-accent btn-sm" onClick={ultimo ? cerrar : () => setIndice(indice + 1)}>
                {ultimo ? data.terminar : paso.items.length ? data.siguiente : data.saltar}
              </button>
            </div>
          </div>
        </div>
      )}
    </TabContent>
  )
}
