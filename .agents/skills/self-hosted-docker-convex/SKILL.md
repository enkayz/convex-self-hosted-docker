---
name: self-hosted-docker-convex
description: Use when deploying, connecting to, troubleshooting, or running a self-hosted Convex Docker Compose stack on a shared Linux host or VPS, including port conflicts on 3210/3211/6791, 403 admin errors behind a reverse proxy, CORS failures on localhost, or isolating multiple Convex deployments.
---

# Self-Hosted Docker Convex on Shared Hosts

## Overview

Self-hosted Convex is **single-tenant per backend**: each running backend owns one database, schema, and function namespace. On a shared Linux host or VPS, starting the stock `docker-compose.yml` directly risks port collisions (`3210`/`3211`/`6791`), container-name clashes, and exposing unauthenticated ports on `0.0.0.0` (Docker iptables rules bypass UFW by default).

**Core invariants:**
1. **Verify host listeners before choosing ports:** Never kill unknown listeners or deploy a new app onto an occupied Convex backend.
2. **Bind loopback only (`127.0.0.1`):** Never expose raw backend or dashboard ports on `0.0.0.0`; use SSH tunneling or an explicitly validated TLS reverse proxy.
3. **Keep admin auth off public routes & CLI argv:** Deploy and run admin calls over loopback/SSH tunnels using `chmod 600` env files, never public proxy allowlists or `--admin-key` flags.

For Convex schema, function, and testing guidance, use the `convex` skill. For Compose override templates, SSH tunnels, HTTP/Python API recipes, and backups, read [references/operations-and-api.md](./references/operations-and-api.md).

## Mandatory Preflight (Read-Only)

Check occupied ports, running containers, and local proxy/Convex services before starting or deploying:

```bash
ss -tlnp | grep -E ':(32[0-9]{2}|679[0-9])\b' || true
docker ps --format 'table {{.Names}}\t{{.Ports}}\t{{.Status}}'
```

## Core Workflows

### 1. Run an Isolated Docker Convex Stack on a Shared Host

The stock `docker-compose.yml` hardcodes `container_name` (`convex-backend`, `convex-dashboard`), binds `0.0.0.0`, and defaults to `3210`/`3211`/`6791`.

1. Pick verified free loopback ports from `ss -tlnp` (e.g., `3250` API, `3251` HTTP actions, `6792` dashboard).
2. Create an override file binding **`127.0.0.1` only** (`ports: !override`) with unique `container_name` values (see [references/operations-and-api.md](./references/operations-and-api.md)).
3. Launch with an isolated Compose project (`-p <app>-convex`) and explicit `--env-file .env.<app>` (required whenever a repo `.env` defines default `PORT=3210`/`6791` that would otherwise override `${VAR:-default}` fallbacks).
4. Generate a fresh admin key inside the new container (`./generate_key "$INSTANCE_NAME" "$INSTANCE_SECRET"`). **Never** reuse placeholder/demo keys from `.env` or another deployment's secret.
5. Set `CONVEX_CLOUD_ORIGIN`, `CONVEX_SITE_ORIGIN`, and `NEXT_PUBLIC_DEPLOYMENT_URL` to `http://127.0.0.1:<port>` (never `localhost`, which triggers CORS issues) unless fronted by a validated HTTPS origin.

### 2. Deploy Functions & Call Admin API Safely

1. Clear Convex Cloud selectors so the CLI cannot accidentally target Cloud or inherit another project's `.env*`:
   ```bash
   unset CONVEX_DEPLOYMENT CONVEX_DEPLOY_KEY
   ```
2. Load `CONVEX_SELF_HOSTED_URL` (`http://127.0.0.1:<port>`) and `CONVEX_SELF_HOSTED_ADMIN_KEY` from a `chmod 600` env file (`set -a && source ... && set +a`). **Never** pass `--admin-key` on the command line (leaks in `ps` and shell history).
3. If public ingress blocks admin headers (`Authorization: Convex ...`) or deploy endpoints with `403`, tunnel directly to the backend loopback port via `ssh -N -L` instead of bypassing reverse-proxy rules.
4. Verify target identity (`curl -fsS "${CONVEX_SELF_HOSTED_URL}/version"` and `/instance_name`), run `npx convex codegen && npx tsc --noEmit`, then `npx convex deploy --dry-run` before `npx convex deploy`.
5. For `curl` admin requests, pass the `Authorization` header via `curl --config -` (stdin), not `-H` in argv.

### 3. Reverse Proxy & Backup Safety

- **Prefer SSH port forwarding** (`ssh -L`) for admin CLI, dashboard (`6792`), and private dev access rather than exposing admin routes publicly.
- **Before modifying any shared reverse proxy (Caddy/Nginx/HAProxy):** Back up the live config, keep admin/export/metrics routes off public allowlists, validate syntax before applying, and confirm whether the host proxy supports hot reload or requires an authorized restart.
- **Backups:** Always run a consistent Convex export (including stored files) or stop the backend gracefully (`SIGINT`, never `kill -9`) before copying SQLite + WAL files. Never run `docker compose down -v` unless data destruction is explicitly intended.

## Common Mistakes & Rationalizations

| Temptation / Excuse | Why It Fails | Required Action |
|---|---|---|
| "Just use default `3210`/`3211`/`6791`" | Collides with existing Convex or dashboard listeners on shared hosts. | Run `ss -tlnp`, pick free loopback ports, and pass `--env-file`. |
| "Kill the conflicting process (`fuser -k`)" | Terminates another live service and risks SQLite/WAL corruption. | Never kill unknown listeners; use isolated ports and `-p <project>`. |
| "Deploy the new app to an existing backend" | Single-tenant backend: overwrites the existing app's schema and functions. | Provision a separate backend container/volume or verify empty target first. |
| "Deploy through a public reverse proxy that returns `403`" | Hardened public proxies intentionally block `Authorization: Convex ...` and deploy/export routes. | Tunnel over SSH (`ssh -L`) to the backend's loopback API port. |
| "Bind `${PORT}:3210` without `127.0.0.1`" | Docker binds `0.0.0.0` and bypasses host UFW rules via iptables. | Override ports with `127.0.0.1:<host_port>:<container_port>`. |
| "Use `http://localhost:<port>`" | Triggers CORS mismatches against self-hosted Convex origins. | Always use `http://127.0.0.1:<port>`. |

## Red Flags — STOP

- Running `docker compose up -d` on a public VPS without checking `ss -tlnp` and binding `127.0.0.1`.
- Running `docker compose down -v`, `fuser -k`, or editing a shared host reverse proxy without backup and validation.
- Passing `--admin-key` or `Authorization: Convex ...` as a literal CLI argument, or reusing committed demo keys from `.env`.
