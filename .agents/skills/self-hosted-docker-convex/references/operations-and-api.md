# Self-Hosted Docker Convex — Operations & API Reference

Detailed templates and commands supporting the `self-hosted-docker-convex` skill.

## 1. Loopback-Safe Docker Compose Override

The stock `docker-compose.yml` hardcodes `container_name` and binds `0.0.0.0`. On any shared host or public VPS, pair it with an override file that:
1. Binds **`127.0.0.1` only** (prevents Docker iptables rules from bypassing host firewalls like UFW).
2. Uses verified free host ports (for example, `3250` API, `3251` HTTP actions, `6792` dashboard).
3. Sets unique `container_name` values so multiple stacks can coexist cleanly.

Save as `docker-compose.override.local.yml` alongside `docker-compose.yml` (replace `<app>` and ports as needed):

```yaml
services:
  backend:
    container_name: <app>-convex-backend
    ports: !override
      - "127.0.0.1:${PORT:-3250}:3210"
      - "127.0.0.1:${SITE_PROXY_PORT:-3251}:3211"
    environment:
      - CONVEX_CLOUD_ORIGIN=${CONVEX_CLOUD_ORIGIN:-http://127.0.0.1:3250}
      - CONVEX_SITE_ORIGIN=${CONVEX_SITE_ORIGIN:-http://127.0.0.1:3251}
      - REDACT_LOGS_TO_CLIENT=${REDACT_LOGS_TO_CLIENT:-true}
      - DISABLE_BEACON=${DISABLE_BEACON:-true}

  dashboard:
    container_name: <app>-convex-dashboard
    ports: !override
      - "127.0.0.1:${DASHBOARD_PORT:-6792}:6791"
    environment:
      - NEXT_PUBLIC_DEPLOYMENT_URL=${NEXT_PUBLIC_DEPLOYMENT_URL:-http://127.0.0.1:3250}
```

### Start, Generate Admin Key, and Verify

```bash
# 1. Confirm chosen ports are free
ss -tlnp | grep -E ':(3250|3251|6792)\b' && echo "PORT IN USE - ABORT" && exit 1

# 2. Create a mode-0600 env file (never reuse committed demo keys from .env)
umask 077
cat <<'EOF' > .env.<app>
PORT=3250
SITE_PROXY_PORT=3251
DASHBOARD_PORT=6792
CONVEX_CLOUD_ORIGIN=http://127.0.0.1:3250
CONVEX_SITE_ORIGIN=http://127.0.0.1:3251
NEXT_PUBLIC_DEPLOYMENT_URL=http://127.0.0.1:3250
REDACT_LOGS_TO_CLIENT=true
DISABLE_BEACON=true
EOF

# 3. Launch isolated project (--env-file is required so a repo .env PORT=3210 does not override defaults)
docker compose -p <app>-convex --env-file .env.<app> \
  -f docker-compose.yml -f docker-compose.override.local.yml up -d

# 4. Verify container health and loopback API
docker compose -p <app>-convex --env-file .env.<app> \
  -f docker-compose.yml -f docker-compose.override.local.yml ps
curl -fsS http://127.0.0.1:3250/version

# 5. Generate a fresh admin key for this instance (write directly to 0600 file; do not echo)
mkdir -p -m 700 ~/.secrets
umask 077
ADMIN_KEY=$(docker compose -p <app>-convex --env-file .env.<app> \
  -f docker-compose.yml -f docker-compose.override.local.yml \
  exec -T backend bash -c 'source ./read_credentials.sh && ./generate_key "$INSTANCE_NAME" "$INSTANCE_SECRET"' \
  | grep -m1 '|')
printf "CONVEX_SELF_HOSTED_URL=http://127.0.0.1:3250\nCONVEX_SELF_HOSTED_ADMIN_KEY=%s\n" "$ADMIN_KEY" > ~/.secrets/<app>-convex.env
unset ADMIN_KEY
```

### Graceful Stop (Preserving Volumes)

```bash
# Preserves convex_data volume; NEVER pass `-v` unless intentional data wipe
docker compose -p <app>-convex --env-file .env.<app> \
  -f docker-compose.yml -f docker-compose.override.local.yml down
```

## 2. SSH Port Forwarding for Remote Access

Access the loopback-bound API, HTTP actions, and dashboard securely from a workstation without exposing public admin ports:

```bash
ssh -N \
  -L 127.0.0.1:3250:127.0.0.1:3250 \
  -L 127.0.0.1:3251:127.0.0.1:3251 \
  -L 127.0.0.1:6792:127.0.0.1:6792 \
  <user>@<vps-host>
```

Point local CLI commands and browser sessions at `http://127.0.0.1:3250` (API) and `http://127.0.0.1:6792` (dashboard).

## 3. Deploying Functions (`npx convex deploy`) Safely

```bash
# Clear Convex Cloud variables so CLI cannot target Cloud or collide with .env.local
unset CONVEX_DEPLOYMENT CONVEX_DEPLOY_KEY

# Load 0600 credentials into environment only (never pass --admin-key in argv)
set -a
source ~/.secrets/<app>-convex.env
set +a

# Verify target instance before pushing
curl -fsS "${CONVEX_SELF_HOSTED_URL}/version"
curl -fsS "${CONVEX_SELF_HOSTED_URL}/instance_name" || true

# Typecheck, dry-run, then deploy
npx convex codegen && npx tsc --noEmit
npx convex deploy --dry-run
npx convex deploy
```

For web frontends (e.g., Next.js):
- Set `NEXT_PUBLIC_CONVEX_URL=http://127.0.0.1:3250` (local/tunneled) or `https://<your-convex-domain>` (public TLS).
- Never expose `CONVEX_SELF_HOSTED_ADMIN_KEY` in `NEXT_PUBLIC_*` variables or client bundles.

## 4. Calling the Self-Hosted HTTP API & Python `ConvexManager`

### Safe `curl` (Authorization Header via Stdin Config)

```bash
set -a && source ~/.secrets/<app>-convex.env && set +a

# Query (POST /api/query; use /api/mutation or /api/action similarly)
curl -fsS --config - -X POST "${CONVEX_SELF_HOSTED_URL}/api/query" \
  -H "Content-Type: application/json" \
  -d '{"path":"module:fn","args":{},"format":"json"}' <<EOF
header = "Authorization: Convex ${CONVEX_SELF_HOSTED_ADMIN_KEY}"
EOF
```

### Python `ConvexManager` (`python-management/convex_manager.py`)

```python
import os
from dotenv import load_dotenv
from convex_manager import ConvexManager

load_dotenv(os.path.expanduser("~/.secrets/<app>-convex.env"))
manager = ConvexManager(
    base_url=os.environ["CONVEX_SELF_HOSTED_URL"],
    admin_key=os.environ["CONVEX_SELF_HOSTED_ADMIN_KEY"],
)
print(manager.get_stats())
result = manager.query("module:fn", {})
```

*(Note: `ConvexManager.health_check()` replaces `:3210` with `:3211` and `:6791`; when running on custom ports such as `3250`/`3251`/`6792`, probe `/version` directly rather than relying on `health_check()`.)*

## 5. Backups & Reverse-Proxy Checklist

- **Logical export:** Prefer official Convex exports (including stored files) via `npx convex export` against your loopback URL with isolated admin env vars.
- **Cold SQLite backup:** Stop the backend cleanly (`SIGINT` via `docker compose stop backend`) before copying `/convex/data` (SQLite + WAL + storage files); copying a live SQLite file alone risks corruption.
- **Public TLS proxy:** If fronting the backend publicly, reverse-proxy WebSocket/API to `127.0.0.1:<PORT>` (with streaming flush enabled) and HTTP actions to `127.0.0.1:<SITE_PROXY_PORT>`, while blocking `Authorization: Convex ...`, deploy, export, and metrics routes on public ingress.
