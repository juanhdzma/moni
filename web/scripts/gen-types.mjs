import { execFileSync } from 'node:child_process'
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const web = new URL('..', import.meta.url).pathname
const root = new URL('../..', import.meta.url).pathname
const backend = (...args) => execFileSync(process.env.PYTHON ?? 'python3', ['-m', 'backend.scripts.openapi', ...args], { cwd: root, maxBuffer: 64 * 1024 * 1024 })

const dir = mkdtempSync(join(tmpdir(), 'moni-openapi-'))
const file = join(dir, 'openapi.json')
try {
  writeFileSync(file, backend())
  execFileSync('npx', ['openapi-typescript', file, '--default-non-nullable', 'false', '-o', 'src/types/api.gen.ts'], { cwd: web, stdio: 'inherit' })
} finally {
  rmSync(dir, { recursive: true, force: true })
}

writeFileSync(
  join(web, 'src/test/meta.ts'),
  `// Generado por \`npm run gen:types\` con la respuesta de GET /api/meta. No lo edites a mano.
import type { Meta } from '@/types'

export const META: Meta = ${backend('meta').toString().trim()}
`,
)
