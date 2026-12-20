import { TriangleAlert, X } from 'lucide-react'
import { useData } from '@/shell/providers/DataProvider'
import { TEXTOS } from '@/lib/textos'

export function Banner() {
  const { banner, cerrarBanner, reintentar } = useData()
  return (
    <div
      id="err-banner"
      role="alert"
      style={{ display: banner ? 'flex' : 'none' }}
      className="sticky top-[calc(4rem+env(safe-area-inset-top))] z-30 mb-4 items-start gap-3 rounded-lg border border-pasivos bg-card px-4 py-3 text-sm shadow-lg"
    >
      <TriangleAlert className="mt-0.5 size-4 shrink-0 text-pasivos" aria-hidden="true" />
      <span className="flex-1">{banner}</span>
      {reintentar && (
        <button type="button" className="btn btn-dim btn-sm shrink-0" onClick={reintentar}>
          {TEXTOS.comun.reintentar}
        </button>
      )}
      <button type="button" onClick={cerrarBanner} aria-label="Cerrar aviso" className="grid size-11 shrink-0 cursor-pointer place-items-center rounded hover:bg-muted sm:size-6">
        <X className="size-4" />
      </button>
    </div>
  )
}
