import { TEXTOS } from '@/lib/textos'
import { cargarTasa } from '@/lib/api'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { usePreview } from '@/shell/hooks/datos/usePreview'
import { NumeroField } from '@/controls/inputs/Campo'
import { TipoToggle } from '@/controls/inputs/TipoToggle'
import type { TasaTipo } from '@/types'

interface Props {
  label: string
  value: string
  onChange: (value: string) => void
  tipo: TasaTipo
  onTipo: (tipo: TasaTipo) => void
  placeholder?: string
}

export function TasaField({ label, value, onChange, tipo, onTipo, placeholder }: Props) {
  const tipos = useMeta().tipos_tasa
  const tasa = parseFloat(value) || 0
  const equivalencia = usePreview(tasa > 0 ? `${tipo}:${tasa}` : null, () => cargarTasa(tasa, tipo))
  return (
    <NumeroField
      id="m-tasa"
      label={label}
      value={value}
      onChange={onChange}
      step="0.0001"
      placeholder={placeholder}
      hint={equivalencia?.texto}
      hintId="tasa-equiv"
      derecha={<TipoToggle inline label={TEXTOS.controles.tipo_tasa} value={tipo} opciones={tipos} onChange={onTipo} />}
    />
  )
}
