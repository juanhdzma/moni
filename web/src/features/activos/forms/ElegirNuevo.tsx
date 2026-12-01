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
        <button type="button" className="btn btn-dim" onClick={cartera}>Saldo en cartera</button>
        <button type="button" className="btn btn-dim" onClick={inversion}>Inversión</button>
        <button type="button" className="btn btn-dim" onClick={bien}>Bien</button>
        <button type="button" className="btn btn-dim" onClick={prestamo}>Plata que me deben</button>
      </div>
    </FormModal>
  )
}
