import { Plus } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'

export function BotonNuevo({ label, onClick, enCelular = false }: { label?: string; onClick: () => void; enCelular?: boolean }) {
  return (
    <Button size="sm" className={cn('add-btn', enCelular ? 'max-sm:h-11' : 'hidden md:inline-flex')} onClick={onClick}>
      <Plus aria-hidden="true" />
      {label}
    </Button>
  )
}
