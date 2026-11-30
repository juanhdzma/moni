import { useState, type ComponentType } from 'react'
import { Menu, Plus, TriangleAlert, X } from 'lucide-react'
import { Sheet, SheetContent, SheetDescription, SheetTitle, SheetTrigger } from '@/components/ui/sheet'
import { Dashboard } from '@/features/dashboard'
import { Intro } from '@/features/intro'
import { Transacciones, openTxForm } from '@/features/transacciones'
import { Pasivos, openPasivoForm } from '@/features/pasivos'
import { Activos, openNuevo } from '@/features/activos'
import { Recurrentes, openRecurrenteForm } from '@/features/recurrentes'
import { Settings } from '@/features/settings'
import { useData } from '@/shell/providers/DataProvider'
import { useOpenerCtx, type OpenerCtx } from '@/shell/hooks/acciones/openers'
import { NavButton } from './NavButton'
import { TabBoundary } from './TabBoundary'
import type { TabProps } from '@/shell/layout/TabContent'

type TabId = 'inicio' | 'dashboard' | 'transacciones' | 'pasivos' | 'activos' | 'recurrentes' | 'settings'

const TABS: { id: TabId; nav: string; Tab: ComponentType<TabProps> }[] = [
  { id: 'inicio', nav: 'Inicio', Tab: Intro },
  { id: 'dashboard', nav: 'Dashboard', Tab: Dashboard },
  { id: 'transacciones', nav: 'Transacciones', Tab: Transacciones },
  { id: 'pasivos', nav: 'Pasivos', Tab: Pasivos },
  { id: 'activos', nav: 'Activos', Tab: Activos },
  { id: 'recurrentes', nav: 'Recurrentes', Tab: Recurrentes },
  { id: 'settings', nav: 'Ajustes', Tab: Settings },
]

const FAB_ACTIONS: Partial<Record<TabId, (ctx: OpenerCtx) => void>> = {
  transacciones: (ctx) => openTxForm(ctx),
  pasivos: (ctx) => openPasivoForm(ctx),
  activos: (ctx) => openNuevo(ctx),
  recurrentes: (ctx) => openRecurrenteForm(ctx),
}

export function Shell() {
  const [elegido, setTab] = useState<TabId | null>(null)
  const [drawer, setDrawer] = useState(false)
  const { estado, banner, cerrarBanner, reportRenderFailure } = useData()
  const openerCtx = useOpenerCtx()
  const [pedia, setPedia] = useState(estado.mostrar_intro)
  if (pedia !== estado.mostrar_intro) {
    setPedia(estado.mostrar_intro)
    if (estado.mostrar_intro) setTab(null)
  }
  const tabs = TABS.filter((t) => t.id !== 'inicio' || estado.mostrar_intro)
  const tab = tabs.find((t) => t.id === elegido)?.id ?? tabs[0]?.id ?? 'dashboard'

  const goTo = (id: TabId) => {
    setTab(id)
    setDrawer(false)
  }

  const warn: Partial<Record<TabId, boolean>> = {
    activos: estado.alertas.activos || estado.alertas.inversiones,
  }
  const fab = FAB_ACTIONS[tab]

  return (
    <div className="min-h-dvh bg-background text-foreground">
      <header className="sticky top-0 z-40 border-b bg-background/90 pt-[env(safe-area-inset-top)] backdrop-blur-md">
        <div className="mx-auto flex h-14 max-w-pagina items-center gap-6 px-4 md:px-6">
          <h1 className="sr-only">Moni, finanzas personales</h1>
          <Sheet open={drawer} onOpenChange={setDrawer}>
            <SheetTrigger asChild>
              <button type="button" aria-label="Menú" className="-ml-2 grid size-11 cursor-pointer place-items-center rounded-md hover:bg-muted lg:hidden">
                <Menu className="size-5" />
              </button>
            </SheetTrigger>
            <SheetContent side="left" className="w-[78%] max-w-72 gap-0 bg-background p-0" id="nav-drawer">
              <div className="flex h-14 items-center border-b px-5 pt-[env(safe-area-inset-top)]">
                <SheetTitle className="text-lg font-semibold">Moni</SheetTitle>
                <SheetDescription className="sr-only">Secciones de la app</SheetDescription>
              </div>
              <nav aria-label="Secciones" className="flex flex-col py-2">
                {tabs.map((t) => (
                  <NavButton
                    key={t.id}
                    id={t.id}
                    activo={tab === t.id}
                    aviso={warn[t.id] ?? false}
                    onClick={() => goTo(t.id)}
                    claseBase="nav-drawer-item mx-2 flex cursor-pointer items-center rounded-md px-3 py-2.5 text-left text-body transition-colors hover:bg-muted"
                    claseActivo="bg-muted font-semibold text-foreground"
                    claseInactivo="text-muted-foreground"
                  >
                    {t.nav}
                  </NavButton>
                ))}
              </nav>
            </SheetContent>
          </Sheet>

          <button type="button" onClick={() => goTo('dashboard')} className="flex cursor-pointer items-center gap-2 text-[17px] font-semibold tracking-tight">
            <img src="/assets/icons/moni.svg" alt="" className="size-5" />
            Moni
          </button>

          <nav id="header-nav" aria-label="Secciones" className="ml-auto hidden items-center gap-1 lg:flex">
            {tabs.map((t) => (
              <NavButton
                key={t.id}
                id={t.id}
                activo={tab === t.id}
                aviso={warn[t.id] ?? false}
                onClick={() => goTo(t.id)}
                claseBase="nav-btn relative flex cursor-pointer items-center rounded-full px-3 py-1.5 text-sm transition-colors"
                claseActivo="bg-primary font-medium text-primary-foreground"
                claseInactivo="text-muted-foreground hover:bg-muted hover:text-foreground"
              >
                {t.nav}
              </NavButton>
            ))}
          </nav>
        </div>
      </header>

      <button
        type="button"
        id="fab-btn"
        data-tab={tab}
        onClick={() => fab?.(openerCtx)}
        aria-label="Agregar"
        style={{ display: fab ? '' : 'none' }}
        className="fixed right-5 bottom-[calc(1.25rem+env(safe-area-inset-bottom))] z-30 grid size-14 cursor-pointer place-items-center rounded-full bg-primary text-primary-foreground shadow-lg transition-transform hover:scale-105 active:scale-95 md:hidden"
      >
        <Plus className="size-6" strokeWidth={2.25} />
      </button>

      <main className="mx-auto max-w-pagina px-3 pt-4 pb-[calc(6rem+env(safe-area-inset-bottom))] md:px-6 md:pt-6">
        <div
          id="err-banner"
          role="alert"
          style={{ display: banner ? 'flex' : 'none' }}
          className="mb-4 items-start gap-3 rounded-lg border border-pasivos/40 bg-pasivos/10 px-4 py-3 text-sm"
        >
          <TriangleAlert className="mt-0.5 size-4 shrink-0 text-pasivos" />
          <span className="flex-1">{banner}</span>
          <button type="button" onClick={cerrarBanner} aria-label="Cerrar aviso" className="grid size-11 shrink-0 cursor-pointer place-items-center rounded hover:bg-pasivos/10 sm:size-6">
            <X className="size-4" />
          </button>
        </div>
        {tabs.map(({ id, Tab }) => (
          <TabBoundary key={id} name={id} active={tab === id} resetKeys={[estado]} onFail={reportRenderFailure}>
            <Tab active={tab === id} />
          </TabBoundary>
        ))}
      </main>
    </div>
  )
}
