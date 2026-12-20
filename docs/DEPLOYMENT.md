# Deployment

Moni runs as one container: FastAPI serves the API and the built frontend on port 80 inside the container. State lives in one named volume.

## Image and compose

`.github/workflows/build-push.yml` runs lint, typecheck, frontend tests and build, `npm audit` and `pip-audit`, checks that the generated frontend files are up to date, and runs pytest (installing with `backend/constraints.txt`, the same pins as the image). On pushes to `main` it then builds and pushes `ghcr.io/<owner>/moni` (tags `latest` and the commit SHA), and a `cleanup` job removes old images from GHCR, keeping `latest` and the 9 tagged images before it.

In production, use the repository's [`docker-compose.yml`](../docker-compose.yml) and change one line: replace `build: .` with `image: ghcr.io/juanhdzma/moni:latest`. Everything else stays the same.

`no-new-privileges` and `cap_drop: ALL` leave the process without extra privileges, the code inside the image is not writable by the app user, and container logs rotate at 10 MB with 3 files. The app writes one `key=value` line per log event to stderr.

The image runs as an unprivileged user (uid 1000) and has a healthcheck on `GET /api/auth/estado`. Inside the container it listens on port 80, which an unprivileged user without capabilities can only bind with `net.ipv4.ip_unprivileged_port_start=0`. The compose file sets that sysctl; keep it, or the server will not start on runtimes that do not default to it. Uvicorn runs with `--no-proxy-headers`: the client IP and scheme come only from `MONI_TRUSTED_PROXIES`. It also runs with `--no-server-header` (no version fingerprint) and `--timeout-keep-alive 30` (idle connections outlive a typical reverse-proxy keep-alive, so the proxy never reuses a socket uvicorn already closed); there is no `--limit-concurrency` on purpose, rate limiting belongs to the proxy. Run a single instance: the daily push job assumes one process and would send duplicates otherwise.

## Configuration

An empty or unset variable uses its default, defined in `backend/core/config.py` (`MONI_BIND` is read only by Compose). `moni.nufi.com.co` is the author's domain: set `MONI_RP_ID`, `MONI_ORIGIN` and `VAPID_SUBJECT` to your own.

| Variable | Default | Purpose |
|---|---|---|
| `MONI_BIND` | `0.0.0.0` | Host address where Compose publishes port 8080. The default serves plain HTTP to the LAN; use `127.0.0.1` behind a reverse proxy on the same host. |
| `MONI_PASSWORD_HASH` | empty | Owner password hash. Generate with `python -m backend.seguridad hash` and wrap it in single quotes (it contains `$`, which Compose would interpolate). Empty means every `/api/*` route answers 401. |
| `MONI_RP_ID` | `moni.nufi.com.co` | WebAuthn relying party id: the domain users see, without scheme or port. Use `localhost` locally. |
| `MONI_ORIGIN` | `https://moni.nufi.com.co` | WebAuthn origin. Must match the URL in the browser exactly. |
| `MONI_TRUSTED_PROXIES` | `127.0.0.0/8,::1/128` | CIDRs allowed to set `X-Forwarded-For` and `X-Forwarded-Proto`. Set the exact reverse proxy address (for example `172.18.0.5/32`), never a whole private range: any LAN host could then fake its IP and dodge the lockout. |
| `MONI_BLOCK_HOURS` | `24` | Hours an IP stays blocked after 3 failed attempts within an hour. Values that are not a number above 0 and up to 8760 fall back to 24. |
| `MONI_PUSH_TOKEN` | empty | Bearer token (32+ characters) for `POST /api/push/enviar` from scripts without a session. Generate with `python -c "import secrets; print(secrets.token_urlsafe(32))"`. |
| `VAPID_SUBJECT` | `https://moni.nufi.com.co` | Contact (`https:` or `mailto:`) sent to push services in the VAPID claim. |

If the reverse proxy is not listed in `MONI_TRUSTED_PROXIES`, every client shares the proxy's IP (three failures block everyone), the session cookie is not marked `Secure` and HSTS is not sent. If a proxy on the same host is the only entry point, set `MONI_BIND=127.0.0.1`.

Request bodies over 1 MB are rejected with 413.

Blocked IPs are managed from inside the container:

```bash
docker exec -it <container> python -m backend.seguridad blocked
docker exec -it <container> python -m backend.seguridad unblock <ip>
```

## HTTPS and push notifications

Service workers and the Notification API need a secure origin, so put an HTTPS reverse proxy in front for push (and for passkeys, which also need the origin to match `MONI_ORIGIN`). On iOS, push only works from the PWA added to the home screen, on iOS 16.4 or later.

Passkeys are discoverable credentials (`residentKey: required`) and the login options never list credential ids. A passkey registered by an older version without a resident key will not appear in the login picker: delete it in Ajustes, Seguridad and register it again on each device.

VAPID keys are generated on first start and saved as `vapid_private.pem` in the data volume. Keep the volume: if the key is lost, every device has to subscribe again. At most 20 devices can subscribe. Subscriptions are only accepted for the browsers' push services and are deleted when the service reports them expired. Ajustes, Notificaciones lists the subscribed devices and removes them.

Changing `MONI_PASSWORD_HASH` closes every session. Passkeys survive it; delete them separately in Ajustes, Seguridad.

## Backup and restore

All state is in the `moni-data` volume (mounted at `/app/backend/data`): `moni.db` with its `-wal` and `-shm` files, and `vapid_private.pem`. Compose may prefix the volume name with the project or stack name (check with `docker volume ls | grep moni-data`).

The tarball holds the whole financial database and the VAPID private key, so both commands run under `umask 077`: only your user can read the file. Keep it that way wherever you copy it.

Set the volume name once, then back up to a tarball in the current directory. Stop the container first so the SQLite file is not written during the copy (with Portainer, stop and start the stack from its UI):

```bash
VOLUME=moni-data   # the name shown by: docker volume ls | grep moni-data
FILE=moni-data-$(date +%F).tgz

docker compose stop moni-page
docker run --rm -v "$VOLUME":/data:ro -v "$PWD":/backup alpine:3.25.1 \
  sh -c "umask 077 && tar czf /backup/$FILE -C /data . && chown $(id -u):$(id -g) /backup/$FILE"
docker compose start moni-page
```

To copy the data without stopping the app, run the hot backup inside the container. It uses SQLite's online backup API (consistent even with the `-wal` file in use) and copies `vapid_private.pem` when it exists. It refuses to overwrite files already in the destination:

```bash
docker compose exec moni-page python -m backend.respaldo --out /app/backend/data/respaldo-$(date +%F)
docker compose cp moni-page:/app/backend/data/respaldo-$(date +%F) ./
```

The copy has mode 600. Delete the folder from the volume once you have moved it elsewhere. It is not a substitute for testing a restore with the tarball procedure below.

Restore replaces everything in the volume:

1. Pick the file and check that it opens and contains `moni.db`:

   ```bash
   VOLUME=moni-data
   FILE=moni-data-YYYY-MM-DD.tgz
   tar tzf "$FILE" | grep moni.db
   ```

2. Stop the app and save the current state under another name, in case you picked the wrong file:

   ```bash
   docker compose stop moni-page
   docker run --rm -v "$VOLUME":/data:ro -v "$PWD":/backup alpine:3.25.1 \
     sh -c "umask 077 && tar czf /backup/before-restore.tgz -C /data . && chown $(id -u):$(id -g) /backup/before-restore.tgz"
   ```

3. Empty the volume, extract the backup and give the files back to uid 1000, the user the app runs as:

   ```bash
   docker run --rm -v "$VOLUME":/data -v "$PWD":/backup:ro alpine:3.25.1 \
     sh -c "umask 077 && find /data -mindepth 1 -delete && tar xzf /backup/$FILE -C /data && chown -R 1000:1000 /data"
   ```

4. Start the app, sign in and check your balances:

   ```bash
   docker compose start moni-page
   docker compose ps moni-page   # should become healthy
   ```

## Known security decisions

- **Plain HTTP on the LAN by default.** The compose file publishes `0.0.0.0:8080` without TLS, so the password and the session cookie travel in clear text on your network. For anything beyond a trusted LAN, put an HTTPS reverse proxy in front, set `MONI_BIND=127.0.0.1` if it runs on the same host, and list the proxy's exact address in `MONI_TRUSTED_PROXIES`. Without it the cookie is not `Secure` and HSTS is not sent.
- **`GET /api/auth/estado` is public.** The login screen and the healthcheck need it before there is a session. It only says whether you are signed in and whether the server has a password configured.
- **CSP keeps `style-src 'unsafe-inline'`.** Recharts and Radix set inline `style` attributes at runtime, and scripts stay restricted to `'self'`. Dropping it would break charts and popups.
- **Images are pulled by tag, not by digest.** `ghcr.io/<owner>/moni:latest` moves with every push to `main`. If you need reproducible deploys, pin the digest in your compose file (`image: ghcr.io/<owner>/moni@sha256:...`) and bump it by hand.

To report a vulnerability, see [SECURITY.md](../SECURITY.md).

## Upgrades and migrations

Pull the new image and recreate the container (in Portainer, update the stack with "re-pull image"); there is no separate migration step. On startup the app creates missing tables and applies the statements in `MIGRATIONS` (`backend/core/db.py`) that the database has not seen yet. `PRAGMA user_version` stores how many have been applied, so each runs once; check it with:

```bash
docker exec <container> python -c "import sqlite3; print(sqlite3.connect('/app/backend/data/moni.db').execute('PRAGMA user_version').fetchone()[0])"
```

Upgrading from a release up to commit `efb1a3a` closes every open session once, because the stored session format changed: sign in again. The password, passkeys and push subscriptions stay.

Migrations only move forward. Take a volume backup before upgrading across a release that adds one, because an older image does not know the new columns.

## Upgrading a deployment from an earlier release

Applies once to a deployment whose compose file has no `MONI_BIND`. Do it in this order.

1. [Back up the volume](#backup-and-restore). The app no longer has its own JSON backup (the Ajustes buttons and their endpoints were removed, and old JSON files cannot be loaded), so the volume backup is the only one.

2. Run this read-only check against the running container. It lists values the new version cannot use:

   ```bash
   docker exec -i <container> python - <<'EOF'
   import sqlite3

   db = sqlite3.connect("file:/app/backend/data/moni.db?mode=ro", uri=True)
   tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
   dates = {
       "transacciones": ["fecha"],
       "pasivos": ["fecha_inicio", "proxima_cuota"],
       "inversiones": ["fecha_inicio", "valor_actualizado_en"],
       "activos": ["fecha_adquisicion", "valor_actualizado_en"],
       "recurrentes": ["fecha_inicio"],
       "por_cobrar": ["fecha", "fecha_cobro"],
   }
   iso = "[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]*"
   for table, columns in dates.items():
       existing = {r[1] for r in db.execute(f"PRAGMA table_info({table})")}
       for column in (c for c in columns if c in existing):
           query = f"SELECT id, {column} FROM {table} WHERE {column} <> '' AND {column} NOT GLOB ?"
           for row_id, value in db.execute(query, (iso,)):
               print(table, column, "id", row_id, repr(value))
   if "recurrentes" in tables:
       for (row_id,) in db.execute("SELECT id FROM recurrentes WHERE frecuencia = 'quincenal'"):
           print("recurrentes frecuencia id", row_id, "quincenal")
   if "deudas" in tables:
       print("table deudas still exists")
   EOF
   ```

   No output means there is nothing to fix. Otherwise, fix it before upgrading:

   - Dates in the old `d/m/yyyy` (or `d-m-yyyy`) form are no longer read: the row stays, but its date is ignored in monthly figures and upcoming operations. Rewrite them as `YYYY-MM-DD`.
   - The `quincenal` frequency no longer exists. Change those recurring items to another frequency.
   - A `deudas` table is no longer renamed to `pasivos`. The last commit that renames it is `07587ab`. GHCR keeps only the newest images, so build that one from the source on the Docker host and run its startup migration once against the volume (`VOLUME` as in [Backup and restore](#backup-and-restore)):

     ```bash
     git clone https://github.com/juanhdzma/moni.git moni-07587ab
     git -C moni-07587ab checkout 07587ab
     docker build -t moni:07587ab moni-07587ab
     docker stop <container>
     docker run --rm -v "$VOLUME":/app/backend/data moni:07587ab \
       python -c "from backend.core.db import init_db; init_db()"
     ```

     Run the check again with `docker run --rm -i -v "$VOLUME":/app/backend/data moni:07587ab` in place of `docker exec -i <container>` and fix anything it still lists. Leave the old container stopped and continue with the next step: a version that still uses `deudas` would create that table again, empty.

3. Replace the stack's compose file with the one in [Image and compose](#image-and-compose). What changes:

   - The port is published as `${MONI_BIND:-0.0.0.0}:8080:80`. The default behaves as before (plain HTTP on the LAN).
   - Hardening: `no-new-privileges`, `cap_drop: ALL` and the `ip_unprivileged_port_start` sysctl, which is required once capabilities are dropped.
   - Log rotation (10 MB, 3 files).
   - Environment variables are passed empty when unset and the defaults live in the app. Values you already set keep working.

4. Re-pull the image and recreate the container.

5. Sign in again: every existing session is closed once. The password, passkeys and push subscriptions stay.

The first start migrates the database on its own:

- Adds the columns for the cost of payments and advances, the payment day of loans, logical deletion of debts, and the device and date of push subscriptions.
- Takes each loan's payment day from its next due date.
- Moves the income rows the app created for investment withdrawals from `Dividendos` to `Retiro inversión`; other `Dividendos` rows stay.
- Creates default categories for income and expenses when you have none of your own of that type.
- Leaves `Inicio` closed because the database already has data.

To go back to the previous image, restore the backup from step 1.
