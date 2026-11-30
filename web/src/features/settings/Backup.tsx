import type { ChangeEvent } from 'react'
import { Download, Upload } from 'lucide-react'
import { StatusMessage } from '@/controls/forms/FormStatus'
import { cargarBackup, importarBackup } from '@/lib/api'
import { cn } from '@/lib/utils'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useStatus } from '@/shell/hooks/formulario/useStatus'
import { useData } from '@/shell/providers/DataProvider'
import { useModal } from '@/shell/providers/ModalProvider'
import { ConfirmarClave } from './ConfirmarClave'
import { CLASE_ACCION, ContenidoAccion, FilaAccion, Grupo } from './Filas'

type Backup = Record<string, unknown>

function leerBackup(texto: string, mensajeInvalido: string): Backup {
  let payload: unknown
  try {
    payload = JSON.parse(texto)
  } catch {
    throw new Error(mensajeInvalido)
  }
  if (typeof payload !== 'object' || payload === null || Array.isArray(payload)) throw new Error(mensajeInvalido)
  return payload as Backup
}

export function BackupPanel() {
  const { estado, mutar } = useData()
  const { openModal } = useModal()
  const status = useStatus()
  const t = useMeta()?.textos.backup

  const exportar = async () => {
    try {
      const data = await cargarBackup()
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `moni-backup-${estado.hoy}.json`
      a.click()
      URL.revokeObjectURL(url)
    } catch (err) {
      status.err(err)
    }
  }

  const importar = async (e: ChangeEvent<HTMLInputElement>) => {
    const input = e.target
    const file = input.files?.[0]
    if (!file) return
    try {
      const payload = leerBackup(await file.text(), t?.archivo_invalido ?? '')
      status.limpiar()
      openModal(
        t?.titulo_modal ?? '',
        <ConfirmarClave
          etiqueta={t?.etiqueta_confirmar ?? ''}
          descripcion={t?.descripcion_confirmar}
          onConfirmar={async (clave) => {
            const result = await mutar((onAfectadas) => importarBackup(payload, clave, onAfectadas))
            status.ok(result.texto)
          }}
        />,
      )
    } catch (err) {
      status.err(err)
    } finally {
      input.value = ''
    }
  }

  return (
    <div>
      <Grupo id="settings-backup-card" titulo={t?.titulo} nota={t?.hint}>
        <FilaAccion icono={Download} onClick={() => void exportar()}>
          {t?.exportar}
        </FilaAccion>
        <label className={cn(CLASE_ACCION, 'm-0 has-focus-visible:outline-2 has-focus-visible:-outline-offset-2 has-focus-visible:outline-ring')}>
          <ContenidoAccion icono={Upload}>{t?.importar}</ContenidoAccion>
          <input type="file" accept="application/json" className="sr-only" onChange={(e) => void importar(e)} />
        </label>
      </Grupo>
      <StatusMessage cls={status.cls} msg={status.msg} id="settings-backup-status" className="mx-1 min-h-0 not-empty:mt-2" />
    </div>
  )
}
