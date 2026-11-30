import { Campo, idDeHint } from '@/controls/inputs/Campo'
import { MoneyInput } from '@/controls/inputs/MoneyInput'

interface Props {
  id: string
  label: string
  value: string
  onChange: (value: string) => void
  hint?: string
  hintId?: string
  placeholder?: string
  conSigno?: boolean
}

export function MoneyField({ id, label, value, onChange, hint, hintId, placeholder, conSigno }: Props) {
  return (
    <Campo id={id} label={label} hint={hint} hintId={hintId}>
      <MoneyInput id={id} value={value} onChange={onChange} placeholder={placeholder} conSigno={conSigno} describedBy={hint ? idDeHint(id, hintId) : undefined} />
    </Campo>
  )
}
