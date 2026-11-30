# Deployment

Moni runs as one container: FastAPI serves the API and the built frontend on port 80 inside the container. State lives in one named volume.

## Image and compose

`.github/workflows/build-push.yml` runs lint, typecheck, frontend tests and build, `npm audit` and `pip-audit`, checks that `web/src/types/api.gen.ts` is up to date, and runs pytest (installing with `backend/constraints.txt`, the same pins as the image), on every push and pull request. It then builds and pushes `ghcr.io/<owner>/moni` (tags `latest` and the commit SHA) only on pushes to `main`.

In production, point the compose file at that image instead of `build: .`:

```yaml
services:
  moni-page:
    image: ghcr.io/juanhdzma/moni:latest
    ports:
      - "${MONI_BIND:-0.0.0.0}:8080:80"
    restart: unless-stopped
    # add the environment, security_opt, cap_drop, sysctls and logging blocks from docker-compose.yml
    volumes:
      - moni-data:/app/backend/data

volumes:
  moni-data:
```

The image runs as an unprivileged user (uid 1000) and has a healthcheck on `GET /api/auth/estado`. Inside the container it listens on port 80, which an unprivileged user can only bind when the kernel has `net.ipv4.ip_unprivileged_port_start=0` (the default in Docker 20.10 and later). On runtimes that do not set it, such as rootless Podman, set that sysctl on the container (`sysctls: [net.ipv4.ip_unprivileged_port_start=0]`) or the server will not start. Uvicorn runs with `--no-proxy-headers`: the client IP and scheme come only from `MONI_TRUSTED_PROXIES`. Run a single instance: the daily push job assumes one process and would send duplicates otherwise.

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

If the reverse proxy is not listed in `MONI_TRUSTED_PROXIES`, every client shares the proxy's IP (three failures block everyone), the session cookie is not marked `Secure` and HSTS is not sent. If the proxy is the only entry point, set `MONI_BIND=127.0.0.1`.

Blocked IPs are managed from inside the container:

```bash
docker exec -it <container> python -m backend.seguridad blocked
docker exec -it <container> python -m backend.seguridad unblock <ip>
```

## HTTPS and push notifications

Service workers and the Notification API need a secure origin, so put an HTTPS reverse proxy in front for push (and for passkeys, which also need the origin to match `MONI_ORIGIN`). On iOS, push only works from the PWA added to the home screen, on iOS 16.4 or later.

Passkeys are discoverable credentials (`residentKey: required`) and the login options never list credential ids. A passkey registered by an older version without a resident key will not appear in the login picker: delete it in Ajustes, Seguridad and register it again on each device.

VAPID keys are generated on first start and saved as `vapid_private.pem` in the data volume. Keep the volume: if the key is lost, every device has to subscribe again. Subscriptions are only accepted for the browsers' push services and are deleted when the service reports them expired.

## Backup and restore

All state is in the `moni-data` volume (mounted at `/app/backend/data`): `moni.db` with its `-wal` and `-shm` files, and `vapid_private.pem`. Compose may prefix the volume name with the project or stack name (check with `docker volume ls | grep moni-data`).

The tarball holds the whole financial database and the VAPID private key, so both commands run under `umask 077`: only your user can read the file. Keep it that way wherever you copy it.

Set the volume name once, then back up to a tarball in the current directory. Stop the container first so the SQLite file is not written during the copy (with Portainer, stop and start the stack from its UI):

```bash
VOLUME=moni-data   # the name shown by: docker volume ls | grep moni-data
FILE=moni-data-$(date +%F).tgz

docker compose stop moni-page
docker run --rm -v "$VOLUME":/data:ro -v "$PWD":/backup alpine:3.24.4 \
  sh -c "umask 077 && tar czf /backup/$FILE -C /data . && chown $(id -u):$(id -g) /backup/$FILE"
docker compose start moni-page
```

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
   docker run --rm -v "$VOLUME":/data:ro -v "$PWD":/backup alpine:3.24.4 \
     sh -c "umask 077 && tar czf /backup/before-restore.tgz -C /data . && chown $(id -u):$(id -g) /backup/before-restore.tgz"
   ```

3. Empty the volume, extract the backup and give the files back to uid 1000, the user the app runs as:

   ```bash
   docker run --rm -v "$VOLUME":/data -v "$PWD":/backup:ro alpine:3.24.4 \
     sh -c "umask 077 && find /data -mindepth 1 -delete && tar xzf /backup/$FILE -C /data && chown -R 1000:1000 /data"
   ```

4. Start the app, sign in and check your balances:

   ```bash
   docker compose start moni-page
   docker compose ps moni-page   # should become healthy
   ```

## Upgrades and migrations

Pull the new image and recreate the container; there is no separate migration step. On startup the app creates missing tables and applies the `ALTER TABLE` statements in `MIGRATIONS` (`backend/core/db.py`) that the database has not seen yet. `PRAGMA user_version` stores how many have been applied, so each runs once; check it with:

```bash
docker exec <container> python -c "import sqlite3; print(sqlite3.connect('/app/backend/data/moni.db').execute('PRAGMA user_version').fetchone()[0])"
```

Migrations only move forward. Take a volume backup before upgrading across a release that adds one, because an older image does not know the new columns.
