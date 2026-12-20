import { TabContent, type TabProps } from '@/shell/layout/TabContent'
import { Categorias } from './Categorias'
import { Indice, MARGEN_SECCION } from './Indice'
import { Notificaciones } from './Notificaciones'
import { OpsOcultas } from './OpsOcultas'
import { Peligro } from './Peligro'
import { Seguridad } from './Seguridad'
import { TEXTOS } from '@/lib/textos'

const SECCIONES = [
  { id: 'settings-categorias-card', titulo: TEXTOS.settings.categorias, Contenido: Categorias },
  { id: 'settings-notificaciones-card', titulo: TEXTOS.notificaciones.titulo, Contenido: Notificaciones },
  { id: 'settings-skipped-card', titulo: TEXTOS.settings.operaciones_ocultas, Contenido: OpsOcultas },
  { id: 'settings-seguridad-card', titulo: TEXTOS.settings.seguridad, Contenido: Seguridad },
  { id: 'settings-datos-card', titulo: TEXTOS.settings.datos, Contenido: Peligro },
]

export function Settings({ active }: TabProps) {
  return (
    <TabContent id="settings" active={active}>
      <div className="mx-auto max-w-2xl">
        <Indice secciones={SECCIONES} activa={active} />
        <div className="mt-2 space-y-8">
          {SECCIONES.map(({ id, titulo, Contenido }) => (
            <section key={id} id={id} aria-labelledby={`${id}-titulo`} style={{ scrollMarginTop: MARGEN_SECCION }}>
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
