<div align="center">

<img src="web/public/assets/icons/moni.png" width="72" alt="">

# Moni

**Personal finance tracker for one household, in Colombian pesos**

<img src="https://cdn.simpleicons.org/react" height="14" alt=""> React &nbsp;·&nbsp; <img src="https://cdn.simpleicons.org/typescript" height="14" alt=""> TypeScript &nbsp;·&nbsp; <img src="https://cdn.simpleicons.org/tailwindcss" height="14" alt=""> Tailwind CSS &nbsp;·&nbsp; <img src="https://cdn.simpleicons.org/fastapi" height="14" alt=""> FastAPI &nbsp;·&nbsp; <img src="https://cdn.simpleicons.org/sqlite" height="14" alt=""> SQLite &nbsp;·&nbsp; <img src="https://cdn.simpleicons.org/docker" height="14" alt=""> Docker

[Features](#features) · [How do I…](#how-do-i) · [Running](#running) · [Configuration](#configuration) · [Documentation](#documentation) · [Security](#security) · [License](LICENSE)

</div>

**The problem:** spending lives in one spreadsheet, the credit cards in another, the CDTs and the loan schedule in a third, and none of them agree on how much you are worth or how much cash is actually free this month.

**What Moni does:** keeps spending, cards, loans, investments, assets and recurring items in a single ledger, so net worth and available cash are computed from the same rows. A loan payment, an investment contribution or an asset sale can drop a linked entry into the ledger, and the dashboard projects the installments, yields and charges coming up. The interface is in Spanish.

![Dashboard](docs/img/dashboard.png)

<!-- demo-video:start -->
<!-- Pending: run /brag-slim, drag brag-output/brag.mp4 (<10 MB) into a GitHub issue comment,
     paste the user-attachments URL on its own line here, then remove this comment. -->
<!-- demo-video:end -->

> [!WARNING]
> Moni stores your whole financial life in one SQLite file and has a single owner login. Without `MONI_PASSWORD_HASH` nobody can sign in, and the port should not be exposed to the internet without HTTPS. Details in [Security](#security).

## Features

**Dashboard**

- Net worth with its composition (goods, investments, receivables, cash, debts) and how it moved over time
- Spending by category for a chosen period, and this month's cash as in minus out
- Upcoming debt installments, investment yields, collections and recurring charges to confirm or skip; overdue installments and collections stay until you register or skip them

<table><tr>
<td width="74%"><img src="docs/img/dashboard.png" alt="Dashboard, desktop"></td>
<td><img src="docs/img/dashboard-mobile.png" width="48%" alt="Dashboard, mobile"> <img src="docs/img/menu-mobile.png" width="48%" alt="Navigation drawer, mobile"></td>
</tr></table>

**Transacciones**

- Income, expenses and transfers filtered by month, type and category
- Grouped by date, with the payment method (cash or a specific card), 50 at a time with a "Ver más" button
- A card expense raises that card's balance automatically

<table><tr>
<td width="74%"><img src="docs/img/transacciones.png" alt="Transacciones, desktop"></td>
<td><img src="docs/img/transacciones-mobile.png" alt="Transacciones, mobile"></td>
</tr></table>

**Pasivos**

- Loans and credit cards side by side, with balance, installment and interest paid
- Pay a loan's monthly cuota (set by its payment day), make an extra abono, take a card advance or pay it off
- A card can hold a balance in your favor; deleting a debt hides it but keeps its transactions
- Settled debts move to a "terminados" section

<table><tr>
<td width="74%"><img src="docs/img/pasivos.png" alt="Pasivos, desktop"></td>
<td><img src="docs/img/pasivos-mobile.png" alt="Pasivos, mobile"></td>
</tr></table>

**Activos**

- One tab with four sections: cash (cartera: cash and savings as one balance you can set), investments, goods (bienes) and money owed to you
- Fixed-rate (CDT style, EA and MV conversion) and variable investments, with contributions, withdrawals and revaluations; a yield either capitalizes or is paid out, never both
- Real estate, vehicles and other goods with cost versus current value, value updates and sales
- Interest-free loans you gave: collections, lending more, and an optional collection date that shows up in upcoming operations

<table><tr>
<td width="74%"><img src="docs/img/activos.png" alt="Activos, desktop"></td>
<td><img src="docs/img/activos-mobile.png" alt="Activos, mobile"></td>
</tr></table>

**Recurrentes**

- Recurring income and fixed expenses with monthly totals
- Pause and resume without deleting

<table><tr>
<td width="74%"><img src="docs/img/recurrentes.png" alt="Recurrentes, desktop"></td>
<td><img src="docs/img/recurrentes-mobile.png" alt="Recurrentes, mobile"></td>
</tr></table>

**Inicio**

- On a new database, a step-by-step tab loads what you already have (cash balance, debts, investments, money owed to you, goods and recurring items) without creating transactions
- It stays until you finish or close it, and comes back after wiping the data

<table><tr>
<td width="74%"><img src="docs/img/inicio.png" alt="Inicio, desktop"></td>
<td><img src="docs/img/inicio-mobile.png" alt="Inicio, mobile"></td>
</tr></table>

**Ajustes**

- Manage your own categories and the upcoming operations you hid
- Turn on notifications and remove subscribed devices
- Passkeys, open sessions and "Borrar todos los datos"

<table><tr>
<td width="74%"><img src="docs/img/ajustes.png" alt="Ajustes, desktop"></td>
<td><img src="docs/img/ajustes-mobile.png" alt="Ajustes, mobile"></td>
</tr></table>

Screenshots use fictional data.

## How do I…

### Register the monthly payment of a loan
Pasivos, then "Pagar cuota" on the loan. The balance drops, interest paid accumulates and the due date moves forward one month. The form can also log the payment in the ledger. "Abonar" pays down the balance without moving the date; "Liquidar" pays it off.

### Confirm or skip an upcoming operation
On the dashboard, in "Lo que viene": the check opens the matching form already filled in and hides the operation once you save; the X hides it without registering anything. Hidden ones are listed in Ajustes.

### Record a yield on an investment
Activos, the yield action on an investment. Choose whether it capitalizes (raises the investment's value, no ledger entry) or is paid out (an `Intereses` income in the ledger).

### Lend money and collect it
Activos, "Nuevo", "Plata que me deben". "Registrar cobro" lowers what is owed and can log the income. Lending and collecting move cash without changing net worth; to forgive a loan, edit it and set what is owed to 0.

### Get notified before something is due
Ajustes, Notificaciones, activate. At 8:00 (Bogota) Moni sends what is due today and tomorrow. Needs HTTPS and, on iOS, the PWA installed to the home screen.

### Back up or move your data
All data lives in one Docker volume. Copy it to a tarball and restore it with the commands in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#backup-and-restore).

## Running

| I want to… | Run |
|---|---|
| Try it | `docker compose up --build`, then open `http://localhost:8080` (set the password hash first, see below) |
| Work on the backend | `uvicorn backend.main:app --reload --port 8080` (venv with `backend/requirements.txt`, Python version in `.python-version`) |
| Work on the frontend | `cd web && npm ci && npm run dev`, then open `http://localhost:5173` (backend on 8080, Node version in `web/.nvmrc`) |
| See it with fictional data | `python -m backend.scripts.seed_demo --db /tmp/moni_demo.db --password demo-password-123`, then open `http://localhost:8765` (venv with `backend/requirements.txt`, after `cd web && npm ci && npm run build`; the `--db` file must not exist) |
| Deploy | Image on GHCR plus a compose file, see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) |

To sign in you need `MONI_PASSWORD_HASH`, generated from a password of at least 12 characters (the demo takes its password from `--password`).

- With Docker: `cp .env.example .env`, then `docker compose build && docker compose run --rm moni-page python -m backend.seguridad hash`, and paste the printed line into `.env`, quotes included.
- With `uvicorn`: run `python -m backend.seguridad hash` and `export` the printed line in the shell that starts the backend.

## Configuration

Copy `.env.example` to `.env`. Only `MONI_PASSWORD_HASH` is required; the rest matter behind a reverse proxy or with passkeys and push. Every variable, its default and what it does is in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#configuration).

## Documentation

| Doc | Read it when |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | You want to know how it works and why it's built this way |
| [Deployment](docs/DEPLOYMENT.md) | You're running it on a server, upgrading or backing it up |
| [Security](SECURITY.md) | You found a vulnerability or want to know what is in scope |
| [Development](docs/DEVELOPMENT.md) | You're changing code: setup, tests, conventions |
| [Design context](docs/design/PRODUCT.md) | You're doing UI work: product context in `PRODUCT.md`, visual system in `DESIGN.md` (internal, for contributors) |

## Security

Built for one owner on a home server or a private domain, not for multiple users.

- **One password, no registration.** Without `MONI_PASSWORD_HASH` the API fails closed (401). Passkeys are an optional second way in, registered from Ajustes after signing in.
- **Sessions expire.** 30 days, or 7 days without use. Changing the password closes all of them.
- **Failed logins block the IP.** Three failures in an hour block it for `MONI_BLOCK_HOURS`. Manage with `python -m backend.seguridad blocked` and `unblock <ip>`.
- **Sensitive actions ask for the password again.** Wiping the data, revoking a session and registering or deleting a passkey require it.
- **Only `web/dist` is public.** Backend code, the SQLite file and the frontend sources are not reachable over HTTP.
- **Port 8080 listens on all interfaces by default, over plain HTTP.** If a reverse proxy on the same host is the only entry point, set `MONI_BIND=127.0.0.1` and set `MONI_TRUSTED_PROXIES` to its address; otherwise every client shares the proxy's IP and three failures block everyone.

---

AGPL-3.0 · [LICENSE](LICENSE)
