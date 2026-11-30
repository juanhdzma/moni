import { BotonNuevo } from '@/components/BotonNuevo'
import { Tendencia } from '@/components/Monto'
import { Resumen } from '@/components/Panel'
import { Cartera } from '@/features/cartera'
import { PorCobrar } from '@/features/cobrar'
import { Inversiones } from '@/features/inversiones'
import { cargarResumenMisActivos } from '@/lib/api'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useData } from '@/shell/providers/DataProvider'
import { useOpenerCtx } from '@/shell/hooks/acciones/openers'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import { TabContent, type TabProps } from '@/shell/layout/TabContent'
import { Bienes } from './Bienes'
import { openNuevo } from './forms/openers'

export function Activos({ active }: TabProps) {
  const { cop } = useMoneda()
  const ctx = useOpenerCtx()
  const { loaded } = useData()
  const { data, error } = useVista('mis-activos', cargarResumenMisActivos, DEPENDENCIAS_DE_VISTA.resumenMisActivos)

  return (
    <TabContent id="activos" active={active}>
      <div className="space-y-4">
        <Resumen
          id="activos-total"
          titulo="Tus activos"
          loaded={loaded && data !== null}
          error={error}
          valor={cop(data?.total ?? 0)}
          segmentos={data?.segmentos ?? []}
          vacio={data?.texto_vacio}
          textoCero={data?.texto_cero}
          dato={
            data && (
              <>
                {data.mostrar_ganancia && <Tendencia tono={data.ganancia_tono} signo={data.ganancia_signo}>{data.texto_ganancia}</Tendencia>}
                {data.texto_posiciones && (
                  <span className="text-muted-foreground">
                    {data.mostrar_ganancia && ' · '}
                    {data.texto_posiciones}
                  </span>
                )}
              </>
            )
          }
          extra={<BotonNuevo label="Nuevo" onClick={() => openNuevo(ctx)} />}
        />
        {!data?.texto_vacio && (
          <>
            <Cartera />
            <Inversiones />
            <Bienes />
            <PorCobrar />
          </>
        )}
      </div>
    </TabContent>
  )
}
