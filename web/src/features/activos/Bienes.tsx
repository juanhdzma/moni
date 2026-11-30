import { CLASE_GRILLA, Seccion } from '@/components/Seccion'
import { cargarResumenActivos } from '@/lib/api'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import { ActivoCard } from './ActivoCard'

export function Bienes() {
  const { data, error } = useVista('activos-resumen', cargarResumenActivos, DEPENDENCIAS_DE_VISTA.resumenActivos)

  if (data && !data.items.length) return null

  return (
    <Seccion id="seccion-bienes" titulo="Bienes" tono="activos" total={data?.total_actual} error={error}>
      <div id="activos-grid" className={CLASE_GRILLA}>
        {data?.items.map((a) => <ActivoCard key={a.id} activo={a} />)}
      </div>
    </Seccion>
  )
}
