import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { ApiError, cargarBootstrap } from '@/lib/api'
import { errMsg } from '@/lib/format'
import { TEXTOS } from '@/lib/textos'
import { cargarMetaUnaVez } from '@/shell/hooks/datos/useMeta'
import { afectaAlBootstrap, entidadesDeHeader, subirVersiones, VERSIONES_INICIALES, type Entidad, type Versiones } from '@/shell/invalidacion'
import type { Estado } from '@/types'

const ESTADO_VACIO: Estado = {
  hoy: '',
  categorias: { ingreso: [], gasto: [], transfer: [] },
  alertas: { activos: false, texto_activos: '' },
  mostrar_intro: false,
}

interface DataApi {
  estado: Estado
  loaded: boolean
  versiones: Versiones
  reload: (afectadas?: Entidad[]) => Promise<void>
  mutar: <T>(accion: (onAfectadas: (header: string | null) => void) => Promise<T>, alExito?: () => void) => Promise<T>
  conBanner: (accion: () => Promise<unknown>, opciones?: { recargar?: boolean }) => Promise<boolean>
  banner: string | null
  showBanner: (msg: string) => void
  cerrarBanner: () => void
  reintentar: (() => void) | null
  reportRenderFailure: (name: string) => void
}

const DataContext = createContext<DataApi | null>(null)

const REFRESCO_MIN_MS = 30_000

const debeRecargar = (err: unknown): boolean => !(err instanceof ApiError) || err.status < 400 || err.status >= 500

export function useData(): DataApi {
  const ctx = useContext(DataContext)
  if (!ctx) throw new Error('useData fuera de DataProvider')
  return ctx
}

interface Props {
  children: ReactNode
  initialEstado?: Estado
  initialLoaded?: boolean
}

export function DataProvider({ children, initialEstado, initialLoaded }: Props) {
  const [loaded, setLoaded] = useState(initialLoaded ?? initialEstado !== undefined)
  const [estado, setEstado] = useState<Estado>(initialEstado ?? ESTADO_VACIO)
  const [versiones, setVersiones] = useState<Versiones>(VERSIONES_INICIALES)
  const [banner, setBanner] = useState<string | null>(null)
  const [sinBootstrap, setSinBootstrap] = useState(false)
  const lastRequest = useRef(0)
  const ultimaCarga = useRef(0)

  const showBanner = useCallback((msg: string) => setBanner(msg), [])
  const cerrarBanner = useCallback(() => setBanner(null), [])

  const cargarEstado = useCallback(() => {
    const id = ++lastRequest.current
    return cargarBootstrap().then(
      (data) => {
        if (id !== lastRequest.current) return
        setEstado(data)
        setLoaded(true)
        setBanner(null)
        setSinBootstrap(false)
      },
      (err: unknown) => {
        if (id !== lastRequest.current) return
        setLoaded(true)
        setSinBootstrap(true)
        showBanner(errMsg(err))
      },
    )
  }, [showBanner])

  const reload = useCallback(
    async (afectadas?: Entidad[]) => {
      ultimaCarga.current = Date.now()
      const entidades = afectadas ?? (await cargarMetaUnaVez()).entidades
      setVersiones((v) => subirVersiones(v, entidades))
      if (await afectaAlBootstrap(entidades)) await cargarEstado()
    },
    [cargarEstado],
  )

  const mutar = useCallback(
    async <T,>(accion: (onAfectadas: (header: string | null) => void) => Promise<T>, alExito?: () => void) => {
      let header: string | null = null
      const resultado = await accion((h) => (header = h))
      alExito?.()
      await reload(await entidadesDeHeader(header))
      return resultado
    },
    [reload],
  )

  const conBanner = useCallback(
    async (accion: () => Promise<unknown>, { recargar = false } = {}) => {
      try {
        await accion()
        return true
      } catch (err) {
        if (recargar && debeRecargar(err)) await reload().catch(() => undefined)
        showBanner(errMsg(err))
        return false
      }
    },
    [reload, showBanner],
  )

  const reintentar = useMemo(
    () => (sinBootstrap ? () => void reload().catch((err: unknown) => showBanner(errMsg(err))) : null),
    [sinBootstrap, reload, showBanner],
  )

  const reportRenderFailure = useCallback(
    () => showBanner(TEXTOS.shell.error_seccion),
    [showBanner],
  )

  useEffect(() => {
    if (initialEstado) return
    void cargarEstado()
  }, [initialEstado, cargarEstado])

  useEffect(() => {
    const alVolver = () => {
      if (document.visibilityState === 'visible' && Date.now() - ultimaCarga.current > REFRESCO_MIN_MS) reload().catch((err: unknown) => showBanner(errMsg(err)))
    }
    document.addEventListener('visibilitychange', alVolver)
    return () => document.removeEventListener('visibilitychange', alVolver)
  }, [reload, showBanner])

  const value = useMemo(
    () => ({ estado, loaded, versiones, reload, mutar, conBanner, banner, showBanner, cerrarBanner, reintentar, reportRenderFailure }),
    [estado, loaded, versiones, reload, mutar, conBanner, banner, showBanner, cerrarBanner, reintentar, reportRenderFailure],
  )
  return <DataContext.Provider value={value}>{children}</DataContext.Provider>
}
