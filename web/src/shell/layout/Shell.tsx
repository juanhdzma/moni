import { useEffect, useRef, useState, type ComponentType } from "react";
import { Menu, Plus } from "lucide-react";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";
import { Dashboard } from "@/features/dashboard";
import { Intro } from "@/features/intro";
import { Transacciones, openTxForm } from "@/features/transacciones";
import { Pasivos, openPasivoForm } from "@/features/pasivos";
import { Activos, openNuevo } from "@/features/activos";
import { Recurrentes, openRecurrenteForm } from "@/features/recurrentes";
import { Settings } from "@/features/settings";
import { useData } from "@/shell/providers/DataProvider";
import { useOpenerCtx, type OpenerCtx } from "@/shell/hooks/acciones/openers";
import { Banner } from "./Banner";
import { NavButton } from "./NavButton";
import { TabBoundary } from "./TabBoundary";
import type { TabProps } from "@/shell/layout/TabContent";
import { TEXTOS } from "@/lib/textos";

function enfocarTab(id: TabId) {
  const panel = document.getElementById(`tab-${id}`);
  const destino = panel?.querySelector<HTMLElement>("h2") ?? panel;
  if (!destino) return;
  destino.tabIndex = -1;
  destino.focus({ preventScroll: true });
}

type TabId =
  | "inicio"
  | "dashboard"
  | "transacciones"
  | "pasivos"
  | "activos"
  | "recurrentes"
  | "settings";

const TABS: { id: TabId; nav: string; Tab: ComponentType<TabProps> }[] = [
  { id: "inicio", nav: TEXTOS.shell.nav.inicio, Tab: Intro },
  { id: "dashboard", nav: TEXTOS.shell.nav.dashboard, Tab: Dashboard },
  { id: "transacciones", nav: TEXTOS.shell.nav.transacciones, Tab: Transacciones },
  { id: "pasivos", nav: TEXTOS.shell.nav.pasivos, Tab: Pasivos },
  { id: "activos", nav: TEXTOS.shell.nav.activos, Tab: Activos },
  { id: "recurrentes", nav: TEXTOS.shell.nav.recurrentes, Tab: Recurrentes },
  { id: "settings", nav: TEXTOS.shell.nav.settings, Tab: Settings },
];

const FAB_ACTIONS: Partial<Record<TabId, (ctx: OpenerCtx) => void>> = {
  transacciones: (ctx) => openTxForm(ctx),
  pasivos: (ctx) => openPasivoForm(ctx),
  activos: (ctx) => openNuevo(ctx),
  recurrentes: (ctx) => openRecurrenteForm(ctx),
};

export function Shell() {
  const [elegido, setTab] = useState<TabId | null>(null);
  const [drawer, setDrawer] = useState(false);
  const navegoDesdeMenu = useRef(false);
  const { estado, reportRenderFailure } = useData();
  const openerCtx = useOpenerCtx();
  const [pedia, setPedia] = useState(estado.mostrar_intro);
  if (pedia !== estado.mostrar_intro) {
    setPedia(estado.mostrar_intro);
    if (estado.mostrar_intro) setTab(null);
  }
  const tabs = TABS.filter((t) => t.id !== "inicio" || estado.mostrar_intro);
  const tab =
    tabs.find((t) => t.id === elegido)?.id ?? tabs[0]?.id ?? "dashboard";

  const tabAnterior = useRef(tab);
  useEffect(() => {
    window.scrollTo(0, 0);
    if (tabAnterior.current !== tab) enfocarTab(tab);
    tabAnterior.current = tab;
  }, [tab]);

  const goTo = (id: TabId) => {
    navegoDesdeMenu.current = true;
    setTab(id);
    setDrawer(false);
  };

  const warn: Partial<Record<TabId, boolean>> = {
    activos: estado.alertas.activos,
  };
  const fab = FAB_ACTIONS[tab];

  return (
    <div className="min-h-dvh bg-background text-foreground">
      <header className="sticky top-0 z-40 border-b bg-background/90 pt-[env(safe-area-inset-top)] backdrop-blur-md">
        <div className="mx-auto flex h-(--header-h) max-w-pagina items-center gap-6 px-4 md:px-6">
          <h1 className="sr-only">{TEXTOS.shell.titulo_app}</h1>
          <Sheet open={drawer} onOpenChange={setDrawer}>
            <SheetTrigger asChild>
              <button
                type="button"
                aria-label={TEXTOS.shell.menu}
                className="-ml-2 grid size-11 cursor-pointer place-items-center rounded-md hover:bg-muted lg:hidden"
              >
                <Menu className="size-5" />
              </button>
            </SheetTrigger>
            <SheetContent
              side="left"
              className="w-[78%] max-w-72 gap-0 bg-background p-0"
              id="nav-drawer"
              onCloseAutoFocus={(e) => {
                if (navegoDesdeMenu.current) e.preventDefault();
                navegoDesdeMenu.current = false;
              }}
            >
              <div className="flex h-(--header-h) items-center border-b px-5 pt-[env(safe-area-inset-top)]">
                <SheetTitle className="text-lg font-semibold">{TEXTOS.shell.nombre}</SheetTitle>
                <SheetDescription className="sr-only">
                  {TEXTOS.shell.secciones_app}
                </SheetDescription>
              </div>
              <nav
                aria-label={TEXTOS.comun.secciones}
                className="flex flex-col py-2"
              >
                {tabs.map((t) => (
                  <NavButton
                    key={t.id}
                    id={t.id}
                    activo={tab === t.id}
                    aviso={warn[t.id] ?? false}
                    textoAviso={estado.alertas.texto_activos}
                    onClick={() => goTo(t.id)}
                    claseBase="nav-drawer-item mx-2 flex cursor-pointer items-center min-h-11 rounded-md px-3 py-2.5 text-left text-body transition-colors hover:bg-muted"
                    claseActivo="bg-muted font-semibold text-foreground"
                    claseInactivo="text-muted-foreground"
                  >
                    {t.nav}
                  </NavButton>
                ))}
              </nav>
            </SheetContent>
          </Sheet>

          <button
            type="button"
            onClick={() => goTo("dashboard")}
            className="flex cursor-pointer items-center gap-2 text-lg font-semibold tracking-tight"
          >
            <img src="/assets/icons/moni.svg" alt="" className="size-5" />
            {TEXTOS.shell.nombre}
          </button>

          <nav
            id="header-nav"
            aria-label={TEXTOS.comun.secciones}
            className="ml-auto hidden items-center gap-1 lg:flex"
          >
            {tabs.map((t) => (
              <NavButton
                key={t.id}
                id={t.id}
                activo={tab === t.id}
                aviso={warn[t.id] ?? false}
                textoAviso={estado.alertas.texto_activos}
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
        aria-label={TEXTOS.comun.agregar}
        hidden={!fab}
        className="fixed right-5 bottom-[calc(1.25rem+env(safe-area-inset-bottom))] z-30 grid size-14 cursor-pointer place-items-center rounded-full bg-primary text-primary-foreground shadow-lg transition-transform hover:scale-105 active:scale-95 md:hidden"
      >
        <Plus className="size-6" strokeWidth={2.25} />
      </button>

      <main className="mx-auto max-w-pagina px-3 pt-4 pb-[calc(6rem+env(safe-area-inset-bottom))] md:px-6 md:pt-6">
        <Banner />
        {tabs.map(({ id, Tab }) => (
          <TabBoundary
            key={id}
            name={id}
            active={tab === id}
            resetKeys={[estado]}
            onFail={reportRenderFailure}
          >
            <Tab active={tab === id} />
          </TabBoundary>
        ))}
      </main>
    </div>
  );
}
