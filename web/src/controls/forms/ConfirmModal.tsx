import { TEXTOS } from '@/lib/textos'

interface Props {
  mensaje: string
  onConfirmar: () => void
  onCancelar: () => void
}

export function ConfirmModal({ mensaje, onConfirmar, onCancelar }: Props) {
  return (
    <>
      <p className="mb-4 text-sm">{mensaje}</p>
      <div className="modal-footer">
        <button type="button" className="btn btn-dim" onClick={onCancelar}>
          {TEXTOS.comun.cancelar}
        </button>
        <button type="button" className="btn btn-danger" onClick={onConfirmar}>
          {TEXTOS.comun.eliminar}
        </button>
      </div>
    </>
  )
}
