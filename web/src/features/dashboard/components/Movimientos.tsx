import { TEXTOS } from '@/lib/textos'
import { cargarMovimientos } from '@/lib/api'
import { fmtDateShort } from '@/lib/format'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import { EmptyCard } from '@/components/EmptyCard'
import { Monto } from '@/components/Monto'
import { Panel } from '@/components/Panel'
import { Cargando } from '@/components/Skeleton'

export function Movimientos() {
  const { data, error } = useVista('movimientos', cargarMovimientos, DEPENDENCIAS_DE_VISTA.movimientos)
  const recent = data?.items ?? []
  return (
    <Panel id="dash-movimientos" error={error} titulo={TEXTOS.dashboard.ultimos_movimientos}>
      {data === null ? (
        !error && <Cargando />
      ) : recent.length ? (
        <ul id="recent-list" className="divide-y">
          {recent.map((t) => (
            <li key={t.id} className="recent-item flex items-baseline gap-3 py-2 text-sm">
              <span className="w-fecha shrink-0 whitespace-nowrap text-xs text-muted-foreground">{fmtDateShort(t.fecha)}</span>
              <span className="min-w-0 flex-1">
                <span className="block truncate">{t.descripcion || t.categoria}</span>
                <span className="block truncate text-xs text-muted-foreground">{t.categoria}</span>
              </span>
              <span className="recent-amount shrink-0 font-semibold">
                <Monto valor={t.monto_firmado} tono={t.tono} signo={t.monto_signo} />
              </span>
            </li>
          ))}
        </ul>
      ) : (
        <EmptyCard titulo={data.texto_vacio.titulo} texto={data.texto_vacio.texto} />
      )}
    </Panel>
  )
}
