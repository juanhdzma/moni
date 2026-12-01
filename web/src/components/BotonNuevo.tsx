import { Plus } from 'lucide-react'
import { cn } from '@/lib/utils'

export function BotonNuevo({ label, onClick, enCelular = false }: { label?: string; onClick: () => void; enCelular?: boolean }) {
  return (
    <button type="button" className={cn('btn btn-accent btn-sm add-btn', !enCelular && 'hidden md:inline-flex')} onClick={onClick}>
      <Plus className="size-4" aria-hidden="true" />
      {label}
    </button>
  )
}
