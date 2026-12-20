# Security policy

## Reporting a vulnerability

Do not open a public issue for a vulnerability. Use GitHub's private vulnerability reporting: on the repository, go to Security, then "Report a vulnerability". If that option is not available, open an issue that only asks for a private contact channel, without technical details, and the owner will reply there.

Include the affected version or commit, the steps to reproduce and the impact you observed. Moni is maintained by one person, so expect a first answer within a few days, not hours.

## Scope

In scope:

- Authentication, sessions, passkeys, step-up and the IP lockout.
- Request forgery, SSRF through push subscriptions, injection and unauthorized access to data under `/api`.
- Files served from `web/dist` and the container image published on GHCR.

Out of scope:

- Plain HTTP on a LAN without a reverse proxy: it is the documented default, see [Known security decisions](docs/DEPLOYMENT.md#known-security-decisions).
- Attacks that need access to the server, the Docker volume or the owner's session.
- Denial of service by volume of requests: rate limiting belongs to the reverse proxy.
- Reports from automated scanners without a working proof of concept.
