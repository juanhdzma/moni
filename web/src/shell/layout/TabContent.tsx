import { createContext, useContext, type ReactNode } from 'react'
import { cn } from '@/lib/utils'

const TabActivaContext = createContext(true)

export const TabActivaProvider = TabActivaContext.Provider
export const useTabActiva = (): boolean => useContext(TabActivaContext)

export interface TabProps {
  active: boolean
}

export function TabContent({ id, active, children }: { id: string; active: boolean; children?: ReactNode }) {
  return (
    <div id={`tab-${id}`} className={cn('tab-content', active ? 'active block' : 'hidden')}>
      {children}
    </div>
  )
}
