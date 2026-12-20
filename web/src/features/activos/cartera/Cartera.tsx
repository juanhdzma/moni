import { TEXTOS } from '@/lib/textos'
import { CLASE_MINI_TARJETA, Seccion } from '@/components/Seccion'
import { cargarCartera } from '@/lib/api'
import { useOpenerCtx } from '@/shell/hooks/acciones/openers'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import { openCarteraForm } from './forms/CarteraForm'

export function Cartera() {
  const ctx = useOpenerCtx()
  const { data, error } = useVista('cartera', cargarCartera, DEPENDENCIAS_DE_VISTA.cartera)
  if (data && !data.registrada) return null

  return (
    <Seccion id="seccion-cartera" titulo={data?.titulo ?? TEXTOS.activo.seccion_cartera} tono={data?.tono ?? 'cartera'} total={data?.saldo} error={error}>
      {data && (
        <div className={`${CLASE_MINI_TARJETA} flex-row flex-wrap items-center justify-between gap-3`}>
          <span className="text-sm text-muted-foreground">{data.detalle}</span>
          <button type="button" className="btn btn-accent btn-sm" onClick={() => openCarteraForm(ctx)}>
            {data.boton}
          </button>
        </div>
      )}
    </Seccion>
  )
}
