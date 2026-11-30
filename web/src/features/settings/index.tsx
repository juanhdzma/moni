import { TabContent, type TabProps } from '@/shell/layout/TabContent'
import { BackupPanel } from './Backup'
import { Categorias } from './Categorias'
import { Indice } from './Indice'
import { Notificaciones } from './Notificaciones'
import { OpsOcultas } from './OpsOcultas'
import { Peligro } from './Peligro'
import { Seguridad } from './Seguridad'

function Datos() {
  return (
    <div className="space-y-5">
      <BackupPanel />
      <Peligro />
    </div>
  )
}

const SECCIONES = [
  { id: 'settings-categorias-card', titulo: 'Categorías', Contenido: Categorias },
  { id: 'settings-notificaciones-card', titulo: 'Notificaciones', Contenido: Notificaciones },
  { id: 'settings-skipped-card', titulo: 'Operaciones ocultas', Contenido: OpsOcultas },
  { id: 'settings-seguridad-card', titulo: 'Seguridad', Contenido: Seguridad },
  { id: 'settings-datos-card', titulo: 'Datos', Contenido: Datos },
]

export function Settings({ active }: TabProps) {
  return (
    <TabContent id="settings" active={active}>
      <div className="mx-auto max-w-2xl">
        <Indice secciones={SECCIONES} activa={active} />
        <div className="mt-2 space-y-8">
          {SECCIONES.map(({ id, titulo, Contenido }) => (
            <section key={id} id={id} aria-labelledby={`${id}-titulo`} className="scroll-mt-32">
              <h2 id={`${id}-titulo`} className="mb-3 text-lg font-semibold tracking-tight">
                {titulo}
              </h2>
              <Contenido />
            </section>
          ))}
        </div>
      </div>
    </TabContent>
  )
}
