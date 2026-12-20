# CLAUDE.md

Operational rules and traps for agents. Explanations live in the docs and are not repeated here: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (how it works and why), [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) (setup, tests, types, curl), [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) (image, env vars, backup and restore, upgrades). `README.md` is product-facing. Keep them in sync when env vars, commands or structure change.

## What this is

Moni: a personal finance tracker (Spanish UI, Colombian peso). FastAPI + SQLite (`backend/`) serving a React + TypeScript + Vite build (`web/`); one process, one port in production. UI copy and messages are Colombian Spanish with tuteo (tú, tienes, agrega), never voseo.

**All business logic (money, dates, derived fields, filters, sort, listings, upcoming operations, data-dependent phrases) lives in the backend; the frontend only fetches and paints.** Domain vocabulary is Spanish in both (`pasivo`=debt, `tarjeta`=card, `inversion`, `activo`=good, `por_cobrar`=receivable, `recurrente`, `monto`, `saldo`, `cuota`). Keep new identifiers consistent; this overrides the global "code in English" preference.

## Commands

Versions are pinned in `.python-version` and `web/.nvmrc`. The venv is not committed.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements-dev.txt
uvicorn backend.main:app --reload --port 8080
cd web && npm ci && npm run dev          # http://localhost:5173, proxies /api to 8080
docker compose up --build                # http://localhost:8080
python -m backend.seguridad hash         # also: blocked | unblock <ip>
python -m backend.scripts.seed_demo --db <new file> --password <pw>   # fictional data
python -m backend.respaldo --out <dir>   # hot backup: moni.db via sqlite3 backup + vapid_private.pem; never overwrites
```

Checks:

```bash
cd web && npm run lint && npm run typecheck && npm test && npm run build
cd .. && python -m pytest backend/tests -q      # after the web build: test_static.py fails without web/dist
cd web && PYTHON="$PWD/../.venv/bin/python" npm run gen:types
```

- **Add a test when you touch anything that moves money or the API contract.** jsdom has no layout: verify visual changes in the running app.
- `gen:types` writes `web/src/types/api.gen.ts` and `web/src/test/meta.ts` (the `/api/meta` response). Never edit either by hand; commit them after any schema or meta change (CI fails on a diff).
- When you bump `backend/requirements.txt`, regenerate `backend/constraints.txt` (exact transitives used by CI and the image).
- Don't regenerate `calculos/test_parity.py`'s `fixtures/parity.json` to make a failure go away. If an owner decision changes a pinned value on purpose, exclude only that key in the test and say why.
- Tests mirror the code (`backend/tests/{api,calculos,core,infra,push,scripts,seguridad}/`; frontend `tests/` folders next to the code, no loose `*.test.*`). Backend helpers go in `helpers_<scope>.py` (never a bare `helpers.py` or `builders.py`, packages would shadow each other). Fixtures `client` (logged in) and `anon_client` use a throwaway SQLite.
- Feature tests assert the exact request (method, URL, body, `X-Moni-Request`) against `web/src/test/mockFetch.ts`. Mocks don't reimplement `X-Moni-Afectadas`. Vitest shuffles test order and pins `TZ=America/Bogota`.
- CI (`.github/workflows/build-push.yml`) publishes `ghcr.io/<owner>/moni` from `main`; production `docker-compose.yml` on the home server points at that tag (local keeps `build: .`). Don't rename the image without updating both.
- Screenshots in `docs/img/` come from `seed_demo` data; never capture the live app. Before UI design work read `docs/design/` (`PRODUCT.md`, `DESIGN.md`, `.impeccable/`).

## Serving and security rules

- The docroot is `web/dist` only (`FRONTEND_DIR` in `main.py`): everything under it is downloadable. Don't point it elsewhere or put anything but the build output in it. Static assets go in `web/public/assets/`.
- Env defaults live only in `backend/core/config.py`; an empty variable means the default. `MONI_RP_ID`, `MONI_ORIGIN` and `VAPID_SUBJECT` default to the owner's domain.
- `POST`/`PUT`/`DELETE` under `/api` need the `X-Moni-Request` header (`core/csrf.py`; `apiFetch` adds it) and, except the login ones, a session. `POST /api/push/enviar` also accepts the `MONI_PUSH_TOKEN` bearer (32+ chars).
- No `MONI_PASSWORD_HASH` means every protected route answers 401. The session token hash includes it, so changing the password logs everyone out. Sessions: 30 days, 7 without use.
- Three failures from one IP within an hour block it. Password, passkey, push-token and step-up checks run under `bloqueo.lock_ip(ip)` and re-check the block inside, otherwise a concurrent burst slips through. A blocked IP with a valid session keeps working but is refused step-up.
- `X-Forwarded-For`/`-Proto` are trusted only from `MONI_TRUSTED_PROXIES` (default loopback; uvicorn runs with `--no-proxy-headers`, one trust list). Never default it to private ranges: any LAN host could rotate its IP. An unparseable XFF entry must not fall back to a client-written value.
- **Step-up** (`seguridad/step_up.py`, `clave` in the body): `POST /api/truncate`, passkey registration options, `DELETE /api/auth/passkeys/{id}` and `DELETE /api/auth/sesiones/{id}`. A missing `clave` is a 403 that doesn't count; a wrong one counts toward the block.
- Passkeys are discoverable credentials (`residentKey` and `userVerification` required); the unauthenticated login options never list credential ids.
- Push subscription endpoints must pass the browser-host allowlist (`endpoint_permitido`): the server POSTs to them, so anything looser is SSRF. Don't follow redirects and don't log endpoints (capability URLs). 404/410 deletes the subscription. At most 20 subscriptions (a new one past that is 409; re-subscribing a stored endpoint doesn't count) and keys must be base64url. The daily job (8:00 Bogota) assumes a single process. Losing `vapid_private.pem` (data volume) invalidates every subscription. `/api/push/test` and `/enviar` share a per-IP rate limit.
- Uvicorn runs with `--no-server-header --timeout-keep-alive 30` (Dockerfile) and no `--limit-concurrency`. Request bodies over 1 MB answer 413 (`limite_body.py`, also without `Content-Length`).
- Async routes keep SQLite and password hashing off the event loop (`run_in_threadpool`). Logs are one `key=value` line to stderr.

## Backend rules

### Database

- Raw SQL, no ORM, no migration framework. To change a table, add the column to `SCHEMA` **and** append the `ALTER TABLE` to `MIGRATIONS` in `core/db.py`. Append only, never reorder or edit an applied entry: `PRAGMA user_version` is the count. New databases run them too ("duplicate column" is ignored), so every entry, data migrations and category seeding included, must be safe on a fresh schema. Indexes on migrated columns go in `INDICES`.
- Routes use `with conexion() as conn:` (rolls back on exception, closes).
- **Write lock:** read-modify-write routes call `iniciar_escritura(conn)` (`BEGIN IMMEDIATE`) before reading, so concurrent requests serialize. Multi-table reads call `iniciar_lectura(conn)` (one WAL snapshot).

### API contract

- Every `/api` route declares a `response_model`; bodies inherit `Entrada` (extra fields forbidden).
- Domain validation lives in Pydantic and `calculos/`: path and linked ids use `Id`; money uses `MontoPesos` (>0), `MontoCero` or `Saldo` (signed), which round half-up to whole pesos; rates use `Tasa` (not rounded there); names use `Nombre`; dates `FechaOpcional` (impossible dates are 422, not 500).
- A `PUT` field the client omits keeps the stored value (`conservar_omitidos`). Neither side may turn "empty" into a value that erases data.
- Status criterion: 400 a domain rule rejects the request (`ErrorDeDominio` default), 404 the resource does not exist, 409 the request is well formed but conflicts with the current state (type change with linked movements, adding an advance to a loan, a duplicate), 422 the input itself is invalid (shape, range, format, or a rule the body alone breaks). New code follows it; a few older rules still answer 400 where 409/422 would fit (the front never branches on 400 vs 409). Domain errors are `ErrorDeDominio` (400 by default); don't rethrow as `HTTPException`. Every 422, domain ones included, is `{"detail": [{loc, msg, type}]}`; other statuses are `{"detail": str}`, except the blocked-IP 403, which adds `reintentar_en_s` and `texto`. Messages are Spanish from the backend (`core/mensajes.py`, `api/errores.py`), without internal names; the frontend shows them as is.
- `POST`/`PUT /api/tx` take only what the form offers (`operaciones.validar_tx_manual`): `ingreso`/`gasto`, and categories that exist for that type and aren't internal; editing keeps the row's current type and category. Internal routes (`crear_tx`) skip this check. Future dates stay allowed.
- Every `DELETE` answers 204 with no body.
- Mutations declare what they really touched with `afectar(response, ...)` (`core/afectadas.py` lists the entities; undeclared means all; `/api/auth`, `/api/push` and `*/preview` get none). The frontend must not re-derive it.
- `op_clave` is accepted only where consumed (`POST /api/tx`, `/api/pasivo/{id}/pago`, `/api/inv/{id}/rendimiento`, `/api/cobrar/{id}/cobro`); elsewhere it is a 422.
- Derived fields are read-only. Signed figures ship with `*_tono` and `*_signo`; phrases with names, amounts, dates or state come on the row. Static option lists, their form rules, defaults and limits go in `GET /api/meta`, not as React constants. `/api/bootstrap` carries only session context (`hoy`, `categorias`, `alertas`, `mostrar_intro`); each tab reads its own calculated view.
- URL convention: singular for one resource (`/api/tx`, `/api/pasivo/{id}`, `/api/inv/{id}`, `/api/rec/{id}`), plural for listings and summaries. Don't rename existing routes to "fix" it.
- `GET /api/tx` is paginated (50, `limite`/`siguiente_limite`); the summary covers everything filtered. `mes` (`YYYY-MM`) and `cat` are validated (422); the response says whether it is `agrupado` by date. Rows carry `fecha_formulario` (day-only date, already defaulted to today where the form needs it); `inv/resumen` returns `secciones` with their subtitles and `proximas-operaciones` returns `todas`.
- `POST /api/rec/{id}/pausar` takes `{activo}` and is idempotent. `rendimiento` with `capitaliza` rejects an explicit `registrar_tx: true`. `tasa_tipo` is always sent by both rate forms (`normalizar_tasa` documents the rule).
- `pasivos.total_intereses` is the running sum of the `costo` of payment movements; those movements carry `transacciones.pasivo_id` so editing or deleting one adjusts it (`core/pasivos.ajustar_intereses_de_pago`).

### Money invariants

- Money is COP without cents in `REAL` columns: every computed balance goes through `pesos()` before writing (half-up `floor(x + 0.5)` like JS, not Python's `round`). "Is anything left" is `tiene_saldo()` (`>= 1`), never `> 0`: old rows carry float residue.
- **Two money definitions, don't merge them.** `flujo_cartera` (`base/cartera.py`) moves available cash: a card `gasto` doesn't, a `transfer` does. `flujo_patrimonio` (`dinero/flujos.py`) moves net worth: a card `gasto` does, `CATEGORIAS_INTERNAS` don't, and `transacciones.costo` is subtracted. "Te quedó" is `balance_cartera` everywhere (filtered transfers count even though the list hides them).
- `net_worth()` is the endpoint the evolution chart walks back from with the **patrimonio** flow. Revaluations leave no transaction, so only the final point sees them. The projection averages complete months only.
- Month-scoped figures stay month-scoped (mixing all-time with current month gave three-digit percentages).
- `costo` is the net-worth effect of interest, forgiveness or advance fees on that row: never counted twice, never affects cash; editing the tx adjusts it (`costo_tras_editar`).
- Cash: `cartera` holds one `base` offset set by `PUT /api/cartera {saldo}` (may be negative); balance = ledger cash flow + base. It is never income.
- A card `gasto` (`tarjeta_id`) adjusts the card's `saldo_actual`: every tx create/update/delete undoes the old effect before applying the new one (`core/tarjetas.py`). Cards may have a negative balance (in favor); loans may not.
- **Deleting a pasivo is logical** (`eliminado=1`): excluded from listings, totals, net worth, upcoming operations, options and intro (`filas()` filters it, `get_row` 404s). Its transactions keep `tarjeta_id` and remain editable and deletable; no new tx can link to it. There is no FK, and `ajustar_saldo_tarjeta` no-ops on a missing card; raising there makes orphaned txs impossible to edit or delete.
- A pasivo with linked transactions can't flip between loan and card.
- Categories: app-generated ones (`CATEGORIAS_INTERNAS`: all system ones except `Intereses` and `Dividendos`) are neutral for net worth and left out of the manual form (editing a tx that has one keeps it). Withdrawals use `Retiro inversión`. A system name can't be reused as custom in any type. Defaults (`CATEGORIAS_INICIALES`) are seeded once per type and again after truncate.
- **A new money-moving action is a composite POST** that updates both tables in one transaction under `iniciar_escritura`, optionally writing the ledger row (`registrar_tx`/`crear_tx`); don't compose it in the frontend.
- One body flag means one thing: `registrar_tx` is bookkeeping ("already logged elsewhere"), `capitaliza` and `modo` are economics. Never overload `registrar_tx` to decide where money went.
- **A yield counts on one side only:** `capitaliza` raises `valor_actual` with no tx; otherwise it is an `Intereses` income and the value is untouched. Same for any payout-shaped action.
- Payments take `modo`: `cuota` (loans only, the only one that advances `proxima_cuota`), `abono`, `liquidar`. `nuevo_saldo` is required; interest is derived. Paying less than the amortized capital is allowed (forgiveness, pinned by a test), but only `liquidar` may pay less than the balance and leave it at 0. A card advance raises the debt by at least the amount received.
- Loans take `dia_cuota` (1-31); the backend derives `proxima_cuota`, keeps it if the day is unchanged and advances anchored on that day; it empties at zero balance.
- Partial withdrawal: `saldo_queda >= 1`, `monto + saldo_queda <= valor_actual`, `monto_invertido` never below 1.
- Fixed investments require a rate, and `dia_pago` if monthly. `normalizar_tasa` is the only EA/MV conversion on write: store EA with 2 decimals (422 above `TASA_MAX`), derive MV on the fly.
- Receivables: balance never exceeds the amount lent, a collection never exceeds the balance; forgiving is editing it to 0.
- `POST /api/truncate` empties data, cash, categories and hidden ops, reseeds categories and reopens `Inicio`; it keeps push subscriptions.
- `Inicio` shows while `intro.abierta`: only the user closes it, truncate reopens it, and it never opens by itself on a database with data.

### Dates and upcoming operations

- `calculos/` is pure and takes `hoy` as a parameter; only routers and the push job read the clock. "Today" is `America/Bogota` from the server (`hoy_bogota()`), never `date.today()`, the process zone or the browser.
- All forms and new dates are day-only `YYYY-MM-DD`; old rows may carry `HH:MM`. Parse with `parse_fecha`/`parse_fecha_hora` (return `None` if invalid; listings tolerate bad legacy values). Order within a day is by id.
- Never add months on a day that may not exist: use `fechas.sumar_meses` / `sumar_un_mes`, anchoring the day and clamping to the month length.
- Overdue cuotas and collections with balance stay in upcoming operations; hidden keys (`tipo:fuente_id:fecha` in `ops_ocultas`) are filtered for dashboard and push alike. Prune them only at startup, never inside a GET.

## Frontend rules

- Strict TS, no `any`, `@/` instead of `../`. One folder per tab in `features/`; `inversiones`, `cobrar` and `cartera` live inside `features/activos/`.
- Import another feature only through its `index.tsx`, which re-exports the tab component and openers (`{ active }` props, `TabContent`); the body is a sibling component. All tabs stay mounted; each sits in its own `TabBoundary`.
- UI state only (tab, filters, input text, popups, pending op key). Don't compute numbers, signs, colors, plurals or dynamic phrases: add a backend field. Any exception needs the owner's OK. Fixed copy lives in `lib/textos.ts` and `lib/textosUi.ts` (not duplicated in meta); the currency symbol comes only from the backend; amounts are never abbreviated and charts hide the value axis.
- Endpoint URLs live only in `lib/api/` and, for auth, passkeys and push, `lib/seguridad/`. Views load with `useVista`, listing dependencies in `DEPENDENCIAS_DE_VISTA` (`shell/invalidacion.ts`). No optimistic updates or patching `estado`: mutate, then `reload(afectadas)` refetches.
- Mutations: in modals use `useGuardar`/`useGuardarEntidad`/`useAccionModal` (errors show inline, or in the banner if the modal changed); outside modals `crudOpOrBanner`/`accionOrBanner` (reload first, banner after, or the reload hides the error; both block double submit). A bare `crudOp` outside a modal leaves an unhandled rejection. Success order: read `opClave`, request, close modal, reload.
- Upcoming operations: the check only passes the key as `openModal`'s third argument; `useMutations` sends it as `op_clave` and the backend hides it with the write. Never hide on click (cancelling would drop the operation); closing or opening another modal clears it.
- Escape closes an open Select/DatePicker popup first (`controls/inputs/popups.ts`), then the modal.
- Use the custom controls in `controls/` (no native `<select>`/date inputs), shared components (`Panel`/`Resumen`, `Monto`/`Tendencia`/`Variacion`, `EmptyCard`, `Tarjeta`, `Ayuda`/`Desactualizado`, `IconButton`) and the `.btn`/`form-*`/`modal-*` classes from `styles/ui.css`. `add-btn`, `recent-item`, `tab-content` and similar class names are test hooks: don't style them.
- Dashboard cards are a `Panel` opening with one plain sentence; other tabs open with a `Resumen`. Colors are CSS variables (light/dark by `prefers-color-scheme`, slate neutrals): greens for what you have, red for pasivos, amber for warnings; sums are shown as sums (`Total`). Charts use shadcn `ChartContainer` + Recharts.
- `components/ui/` is shadcn CLI output (relaxed lint). The CLI tends to add a bogus `cn` npm package: remove it and import from `@/lib/utils`.
- **No CDN, ever** (LAN without internet): fonts and libraries are bundled.
- **Never `new Date('YYYY-MM-DD')`** (UTC midnight is the previous day in Bogota): build from components as `mediodia` in `lib/format/fechas.ts` does; no `toISOString()` (ESLint bans both). "Today" comes from the backend (`hoy`).
- localStorage is only for per-viewer conveniences, through `lib/storage` (try/catch), never domain data.
- Never use `dangerouslySetInnerHTML` or `innerHTML` in app code.
- **Don't block pinch-zoom** (re-broken twice): no `user-scalable=no`/`maximum-scale`, no `preventDefault` on gestures, no `touch-action` without `pinch-zoom`.
- **Anything clickable must be keyboard reachable:** `<button>`/`<a>`; a clickable `<tr>`/`<th>` needs `tabIndex={0}`, a role and Enter/Space (see transaction rows and sortable headers).
