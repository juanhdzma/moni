import { Campo } from '@/controls/inputs/Campo'

interface Props {
  id: string
  label?: string
  value: string
  onChange: (value: string) => void
  maxLength?: number
  autoFocus?: boolean
  className?: string
}

export function ClaveField({ id, label = 'Clave', value, onChange, maxLength, autoFocus, className }: Props) {
  return (
    <Campo id={id} label={label} className={className}>
      <input
        className="form-input"
        type="password"
        id={id}
        autoComplete="current-password"
        maxLength={maxLength}
        autoFocus={autoFocus}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
    </Campo>
  )
}
