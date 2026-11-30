import { afterEach, describe, expect, it, vi } from 'vitest'
import { escribirStorage, leerStorage } from '@/lib/storage'

afterEach(() => vi.unstubAllGlobals())

describe('storage', () => {
  it('guarda y lee de localStorage', () => {
    escribirStorage('moni_prueba', '1')
    expect(leerStorage('moni_prueba')).toBe('1')
    localStorage.clear()
  })

  it('con el storage bloqueado lee null y escribir no lanza', () => {
    const bloqueado = () => {
      throw new Error('SecurityError')
    }
    vi.stubGlobal('localStorage', { getItem: bloqueado, setItem: bloqueado })
    expect(leerStorage('moni_prueba')).toBeNull()
    expect(() => escribirStorage('moni_prueba', '1')).not.toThrow()
  })
})
