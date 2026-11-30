import { RotateCcw } from 'lucide-react'
import { Cargando } from '@/components/Skeleton'
import { cargarOpsOcultas, restaurarOp } from '@/lib/api'
import { useData } from '@/shell/providers/DataProvider'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import { useSinRepetir } from '@/shell/hooks/acciones/useSinRepetir'
import { Fila, FilaAccion, Grupo } from './Filas'

export function OpsOcultas() {
  const { mutar, conBanner } = useData()
  const { data, error } = useVista('ops-ocultas', cargarOpsOcultas, DEPENDENCIAS_DE_VISTA.opsOcultas)

  const sinRepetir = useSinRepetir()

  const restaurar = (clave?: string) =>
    sinRepetir(() => conBanner(() => mutar((onAfectadas) => restaurarOp(clave, onAfectadas)), { recargar: true }), clave)

  if (error) {
    return (
      <p role="alert" className="mx-1 text-sm text-pasivos">
        {error}
      </p>
    )
  }

  return (
    <Grupo>
      {!data && <Cargando className="px-4 text-left" />}
      {data && !data.items.length && <p className="p-4 text-sm text-muted-foreground">{data.texto_vacio}</p>}
      {data?.items.map((op) => (
        <Fila key={op.clave} titulo={op.texto}>
          <button type="button" className="btn btn-dim btn-sm" onClick={() => void restaurar(op.clave)}>
            Restaurar
          </button>
        </Fila>
      ))}
      {data && data.items.length > 0 && (
        <FilaAccion icono={RotateCcw} onClick={() => void restaurar()}>
          Restaurar todas
        </FilaAccion>
      )}
    </Grupo>
  )
}
