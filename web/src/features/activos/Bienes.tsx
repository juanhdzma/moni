import { EmptyCard } from '@/components/EmptyCard'
import { CLASE_GRILLA, Seccion } from '@/components/Seccion'
import { cargarResumenActivos } from '@/lib/api'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import { ActivoCard } from './ActivoCard'

export function Bienes() {
  const { data, error } = useVista('activos-resumen', cargarResumenActivos, DEPENDENCIAS_DE_VISTA.resumenActivos)

  return (
    <Seccion id="seccion-bienes" titulo="Bienes" tono="activos" total={data?.total_actual} error={error}>
      <div id="activos-grid" className={CLASE_GRILLA}>
        {data && !data.items.length && <EmptyCard className="col-span-full" titulo={data.texto_vacio.titulo} texto={data.texto_vacio.texto} />}
        {data?.items.map((a) => <ActivoCard key={a.id} activo={a} />)}
      </div>
    </Seccion>
  )
}
