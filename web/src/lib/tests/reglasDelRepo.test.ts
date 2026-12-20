import { readdirSync, readFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

const SRC = resolve(__dirname, '../..')
const EXTENSIONES = /\.(tsx?|css|html)$/

function archivos(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const ruta = join(dir, e.name)
    if (e.isDirectory()) return ['ui', 'tests', 'test'].includes(e.name) ? [] : archivos(ruta)
    return EXTENSIONES.test(e.name) ? [ruta] : []
  })
}

const PROHIBIDO: Record<string, RegExp> = {
  'bloquear el zoom': /user-scalable|maximum-scale/,
  'HTML crudo': /innerHTML|dangerouslySetInnerHTML/,
  'recurso de CDN o dominio externo': /https?:\/\/(?!localhost|127\.0\.0\.1)[a-z0-9.-]+\.[a-z]{2,}/i,
  'select nativo': /<select[\s>]/,
}

describe('reglas del repo en web/src', () => {
  it.each(Object.entries(PROHIBIDO))('no aparece %s', (_nombre, patron) => {
    const infractores = [...archivos(SRC), resolve(SRC, '../index.html')].filter((f) => patron.test(readFileSync(f, 'utf8')))
    expect(infractores).toEqual([])
  })
})
