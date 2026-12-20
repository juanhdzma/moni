import { TEXTOS } from '@/lib/textos'
import { RotateCcw } from 'lucide-react'
import { Cargando } from '@/components/Skeleton'
import { ErrorTexto } from '@/controls/forms/FormStatus'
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
    return <ErrorTexto className="mx-1">{error}</ErrorTexto>
  }

  return (
    <Grupo>
      {!data && <div className="p-4"><Cargando /></div>}
      {data && !data.items.length && <p className="p-4 text-sm text-muted-foreground">{data.texto_vacio}</p>}
      {data?.items.map((op) => (
        <Fila key={op.clave} titulo={op.texto}>
          <button type="button" className="btn btn-dim btn-sm" onClick={() => void restaurar(op.clave)}>
            {TEXTOS.comun.restaurar}
          </button>
        </Fila>
      ))}
      {data && data.items.length > 0 && (
        <FilaAccion icono={RotateCcw} onClick={() => void restaurar()}>
          {TEXTOS.settings.restaurar_todas}
        </FilaAccion>
      )}
    </Grupo>
  )
}
