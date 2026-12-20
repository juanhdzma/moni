import type { ReactNode } from 'react'
import { FechaNotas } from '@/controls/forms/FormFields'
import { TextoField } from '@/controls/inputs/Campo'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { Select } from '@/controls/inputs/Select'
import { cargarOpcionesTx } from '@/lib/api'
import { parseMoney } from '@/lib/format'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import type { TipoRec } from '@/types'
import { NuevaCategoria } from './NuevaCategoria'
import { TEXTOS } from '@/lib/textos'

export interface ValoresTx {
  categoria: string
  descripcion: string
  monto: string
  fecha: string
  notas: string
}

export const useOpcionesTx = (txId?: number) =>
  useVista(`tx-opciones:${txId ?? 'nuevo'}`, () => cargarOpcionesTx(txId), DEPENDENCIAS_DE_VISTA.opcionesTransaccion).data

export const cuerpoTx = (tipo: TipoRec, v: ValoresTx, tarjetaId: number | null) => ({
  fecha: v.fecha,
  tipo,
  categoria: v.categoria,
  descripcion: v.descripcion.trim(),
  monto: parseMoney(v.monto),
  notas: v.notas.trim(),
  tarjeta_id: tarjetaId,
})

interface Props {
  tipo: TipoRec
  categorias: string[]
  valores: ValoresTx
  onCambio: (parcial: Partial<ValoresTx>) => void
  ayudaMonto?: string
  children?: ReactNode
}

export function CamposTx({ tipo, categorias, valores, onCambio, ayudaMonto, children }: Props) {
  const meta = useMeta()
  const limites = meta.limites
  return (
    <>
      <div className="form-group">
        <label className="form-label" htmlFor="m-cat">{TEXTOS.comun.categoria}</label>
        <NuevaCategoria key={tipo} tipo={tipo} onCreada={(categoria) => onCambio({ categoria })}>
          <Select
            id="m-cat"
            style={{ flex: 1 }}
            value={valores.categoria}
            onChange={(categoria) => onCambio({ categoria })}
            ariaLabel={TEXTOS.comun.categoria}
            options={categorias.length ? categorias.map((c) => ({ value: c, label: c })) : [{ value: '', label: TEXTOS.transacciones.sin_categorias }]}
          />
        </NuevaCategoria>
      </div>
      <TextoField id="m-desc" label={TEXTOS.comun.descripcion} maxLength={limites.descripcion} placeholder={TEXTOS.transacciones.placeholder_descripcion} value={valores.descripcion} onChange={(descripcion) => onCambio({ descripcion })} />
      <MoneyField id="m-monto" label={TEXTOS.comun.monto} value={valores.monto} onChange={(monto) => onCambio({ monto })} hint={ayudaMonto} />
      {children}
      <FechaNotas
        fechaLabel={TEXTOS.comun.fecha}
        fecha={valores.fecha}
        onFecha={(fecha) => onCambio({ fecha })}
        notas={valores.notas}
        onNotas={(notas) => onCambio({ notas })}
        notasPlaceholder={TEXTOS.transacciones.placeholder_notas}
      />
    </>
  )
}
