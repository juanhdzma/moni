import { describe, expect, it } from 'vitest'

const fuentes = import.meta.glob<string>(['/src/**/*.{ts,tsx}', '!/src/**/tests/**', '!/src/test/**', '!/src/components/ui/**', '!/src/lib/textos.ts', '!/src/lib/textosUi.ts', '!/src/types/api.gen.ts'], {
  query: '?raw',
  import: 'default',
  eager: true,
})

const ATRIBUTO_CON_LITERAL = /\b(?:[a-zA-Z]*[lL]abel|[a-zA-Z]*[pP]laceholder|titulo|title|alt)="[^"{}]*[A-Za-zÁ-ú][^"{}]*"/g
const PROPIEDAD_CON_LITERAL = /\b(?:label|titulo|placeholder)\s*:\s*'[^']*[A-Za-zÁ-ú][^']*'/g

describe('copy fijo de la UI', () => {
  it('los labels, títulos y placeholders no llevan literales fuera de lib/textos.ts', () => {
    const sueltos = Object.entries(fuentes).flatMap(([ruta, fuente]) =>
      [...fuente.matchAll(ATRIBUTO_CON_LITERAL), ...fuente.matchAll(PROPIEDAD_CON_LITERAL)].map((m) => `${ruta}: ${m[0]}`),
    )
    expect(sueltos).toEqual([])
  })
})
