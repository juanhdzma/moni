import { PartyPopper, CreditCard } from 'lucide-react'
import { BotonNuevo } from '@/components/BotonNuevo'
import { EmptyCard } from '@/components/EmptyCard'
import { Panel, Resumen } from '@/components/Panel'
import { cargarResumenPasivos } from '@/lib/api'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useData } from '@/shell/providers/DataProvider'
import { useOpenerCtx } from '@/shell/hooks/acciones/openers'
import { TabContent, type TabProps } from '@/shell/layout/TabContent'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import { PrestamoCard, TarjetaCard, Terminada } from './PasivoCards'
import { openPasivoForm } from './forms/openers'

export function Pasivos({ active }: TabProps) {
  const { cop } = useMoneda()
  const ctx = useOpenerCtx()
  const { loaded: cargado } = useData()
  const { data, error } = useVista('pasivos', cargarResumenPasivos, DEPENDENCIAS_DE_VISTA.resumenPasivos)
  const loaded = cargado && data !== null
  const total = data?.total ?? 0
  const creditos = data?.creditos ?? []
  const tarjetas = data?.tarjetas ?? []
  const terminadas = data?.terminadas ?? []

  return (
    <TabContent id="pasivos" active={active}>
      <div className="space-y-4">
        <Resumen
          id="pasivos-total"
          titulo="Lo que debés"
          loaded={loaded}
          error={error}
          valor={cop(total)}
          valorClassName="text-pasivos"
          color="bg-pasivos"
          segmentos={data?.segmentos ?? []}
          dato={
            data && (
              <span className="text-muted-foreground">
                <strong className="font-semibold text-foreground">{data.dato.cuotas}</strong>
                {data.dato.cuotas_sufijo}
                {data.dato.intereses && (
                  <>
                    {' · '}
                    <strong className="font-semibold text-pasivos">{data.dato.intereses}</strong> {data.dato.intereses_sufijo}
                  </>
                )}
              </span>
            )
          }
          extra={
            <BotonNuevo label="Nuevo pasivo" onClick={() => openPasivoForm(ctx)} />
          }
        />
        <div className="grid gap-4 lg:grid-cols-2 lg:items-start">
          <Panel id="pasivos-creditos" titulo="Créditos">
            <div id="pasivos-grid-credito" className="space-y-3">
              {loaded &&
                (creditos.length ? (
                  creditos.map((d) => <PrestamoCard key={d.id} d={d} />)
                ) : data && (
                  <EmptyCard
                    icono={<PartyPopper aria-hidden="true" className="size-6" />}
                    titulo={data.texto_vacio_creditos.titulo}
                    texto={data.texto_vacio_creditos.texto}
                  />
                ))}
            </div>
          </Panel>
          <Panel id="pasivos-tarjetas" titulo="Tarjetas">
            <div id="pasivos-grid-tarjeta" className="space-y-3">
              {loaded &&
                (tarjetas.length ? (
                  tarjetas.map((d) => <TarjetaCard key={d.id} d={d} />)
                ) : data && (
                  <EmptyCard
                    icono={<CreditCard aria-hidden="true" className="size-6" />}
                    titulo={data.texto_vacio_tarjetas.titulo}
                    texto={data.texto_vacio_tarjetas.texto}
                  />
                ))}
            </div>
          </Panel>
        </div>
        <div id="pasivos-terminados">
          {loaded && terminadas.length > 0 && (
            <Panel id="pasivos-terminadas" titulo="Préstamos terminados">
              <div className="grid gap-3 md:grid-cols-2">
                {terminadas.map((d) => (
                  <Terminada key={d.id} d={d} />
                ))}
              </div>
            </Panel>
          )}
        </div>
      </div>
    </TabContent>
  )
}
