import type { ChangeEvent } from 'react'
import { fmtMoneyInput } from '@/lib/format'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'

interface Props {
  value: string
  onChange: (value: string) => void
  id?: string
  placeholder?: string
  ariaLabel?: string
  describedBy?: string
  conSigno?: boolean
}

export function MoneyInput({ value, onChange, id, placeholder = '0', ariaLabel, describedBy, conSigno = false }: Props) {
  const { simbolo } = useMoneda()
  const handle = (e: ChangeEvent<HTMLInputElement>) => {
    fmtMoneyInput(e.currentTarget, conSigno)
    onChange(e.currentTarget.value)
  }
  return (
    <div className="money-wrap">
      <span className="money-pfx">{simbolo}</span>
      <input
        className="form-input"
        type="text"
        // el teclado numérico de iOS no tiene la tecla de menos
        inputMode={conSigno ? 'text' : 'numeric'}
        id={id}
        value={value}
        placeholder={placeholder}
        aria-label={ariaLabel}
        aria-describedby={describedBy}
        onChange={handle}
      />
    </div>
  )
}
