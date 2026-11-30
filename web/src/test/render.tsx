import { render, type RenderResult } from '@testing-library/react'
import type { ReactElement, ReactNode } from 'react'
import { vi } from 'vitest'
import { cargarMetaUnaVez } from '@/shell/hooks/datos/useMeta'
import { AuthProvider } from '@/shell/providers/AuthProvider'
import { DataProvider } from '@/shell/providers/DataProvider'
import { ModalProvider } from '@/shell/providers/ModalProvider'
import type { EstadoAuth } from '@/lib/seguridad/auth'
import type { Estado } from '@/types'
import { estado as estadoVacio } from './factories'
import { mockFetch } from './mockFetch'

export const ESTADO_AUTENTICADO: EstadoAuth = { configurado: true, autenticado: true, tiene_passkeys: false }

export function Providers({ children, estado, loaded }: { children: ReactNode; estado?: Estado; loaded?: boolean }) {
  return (
    <AuthProvider initialEstado={ESTADO_AUTENTICADO}>
      <DataProvider initialEstado={estado ?? estadoVacio()} initialLoaded={loaded ?? true}>
        <ModalProvider>{children}</ModalProvider>
      </DataProvider>
    </AuthProvider>
  )
}

// En la app el Shell no pinta sin meta; esto deja la cache igual para aserciones síncronas.
export async function precargarMeta(): Promise<void> {
  mockFetch()
  await cargarMetaUnaVez()
  vi.unstubAllGlobals()
}

export function renderWithProviders(ui: ReactElement, opts: { estado?: Estado; loaded?: boolean } = {}): RenderResult {
  return render(ui, { wrapper: ({ children }) => <Providers estado={opts.estado} loaded={opts.loaded}>{children}</Providers> })
}
