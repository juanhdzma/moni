import { TEXTOS } from '@/lib/textos'
import { openCarteraForm } from '@/features/activos/cartera'
import { openPorCobrarForm } from '@/features/activos/cobrar'
import { openInvForm } from '@/features/activos/inversiones'
import { useCerrarYAbrir } from '@/shell/hooks/acciones/openers'
import { FormModal } from '@/controls/forms/FormModal'
import { openActivoForm } from './openers'

export function ElegirNuevo() {
  const cartera = useCerrarYAbrir((ctx) => openCarteraForm(ctx))
  const inversion = useCerrarYAbrir((ctx) => openInvForm(ctx))
  const bien = useCerrarYAbrir((ctx) => openActivoForm(ctx))
  const prestamo = useCerrarYAbrir((ctx) => openPorCobrarForm(ctx))
  return (
    <FormModal>
      <div className="flex flex-col gap-2">
        <button type="button" className="btn btn-dim" onClick={cartera}>{TEXTOS.activo.elegir_cartera}</button>
        <button type="button" className="btn btn-dim" onClick={inversion}>{TEXTOS.activo.elegir_inversion}</button>
        <button type="button" className="btn btn-dim" onClick={bien}>{TEXTOS.activo.elegir_bien}</button>
        <button type="button" className="btn btn-dim" onClick={prestamo}>{TEXTOS.activo.elegir_prestamo}</button>
      </div>
    </FormModal>
  )
}
