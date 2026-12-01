import { useMeta } from '@/shell/hooks/datos/useMeta'
import { TextoField } from '@/controls/inputs/Campo'
import { TEXTOS } from '@/lib/textos'

interface Props {
  value: string
  onChange: (v: string) => void
  placeholder?: string
}

export function NombreField({ value, onChange, placeholder }: Props) {
  const meta = useMeta()
  const maxLength = meta?.limites.nombre
  return <TextoField id="m-nombre" label={TEXTOS.nombre} maxLength={maxLength} value={value} onChange={onChange} placeholder={placeholder} />
}
