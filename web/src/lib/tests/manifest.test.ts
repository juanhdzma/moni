import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

interface Icono {
  src: string
  sizes: string
  purpose?: string
}

const PUBLIC = resolve(__dirname, '../../../public')
const manifest = JSON.parse(readFileSync(resolve(PUBLIC, 'manifest.webmanifest'), 'utf8')) as { icons: Icono[] }

describe('manifest.webmanifest', () => {
  it('trae los PNG 192 y 512 y uno maskable para instalar como PWA', () => {
    const png = manifest.icons.filter((i) => i.src.endsWith('.png'))
    expect(png.map((i) => i.sizes)).toEqual(expect.arrayContaining(['192x192', '512x512']))
    expect(manifest.icons.some((i) => i.purpose?.split(' ').includes('maskable') && i.sizes === '512x512')).toBe(true)
  })

  it('el ícono maskable es un archivo aparte del de uso general', () => {
    const maskable = manifest.icons.filter((i) => i.purpose?.includes('maskable'))
    expect(maskable.map((i) => i.purpose)).toEqual(['maskable'])
    expect(manifest.icons.filter((i) => i.src === maskable[0]?.src)).toHaveLength(1)
  })

  it('index.html declara theme-color para claro y oscuro con el fondo de cada tema', () => {
    const html = readFileSync(resolve(PUBLIC, '../index.html'), 'utf8')
    const css = readFileSync(resolve(PUBLIC, '../src/styles/index.css'), 'utf8')
    const fondos = [...css.matchAll(/--background:\s*(#[0-9a-f]{6})/gi)].map((m) => m[1])
    const temas = [...html.matchAll(/name="theme-color" content="(#[0-9a-f]{6})" media="\(prefers-color-scheme: (light|dark)\)"/g)].map((m) => [m[2], m[1]])
    expect(temas).toEqual([['light', fondos[0]], ['dark', fondos[1]]])
  })

  it('todos los iconos existen en public', () => {
    for (const { src } of manifest.icons) expect(() => readFileSync(resolve(PUBLIC, src.slice(1)))).not.toThrow()
  })
})
