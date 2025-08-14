# Convex Python Management Tools

Python scripts for managing your self-hosted Convex backend instance.

## 🚀 Quick Start

### Using uv (Recommended)

```bash
# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Setup environment
./setup-uv.sh

# Run examples
uv run python examples.py

# Or activate venv and run
source .venv/bin/activate
python examples.py
```

### Using pip (Fallback)

```bash
# Setup with traditional venv
./setup.sh

# Activate and run
source venv/bin/activate
python examples.py
```

## 🔑 Configuration

The scripts **automatically load** the admin key from the parent directory's `.env` file (`../.env`). No manual configuration needed!

The scripts look for:
- `CONVEX_SELF_HOSTED_URL` (default: `http://127.0.0.1:3210`)
- `CONVEX_SELF_HOSTED_ADMIN_KEY` (required, loaded from parent `.env`)

## 📁 Files

- `convex_manager.py` - Main management client class
- `examples.py` - Example usage scripts
- `pyproject.toml` - Project configuration and dependencies
- `setup-uv.sh` - Setup script using uv
- `.env.example` - Example environment file (fallback only)

## 🛠 Available Functions

### ConvexManager Class

```python
from convex_manager import ConvexManager

# Automatically loads admin key from ../.env
manager = ConvexManager()

# Query functions
result = manager.query("messages:list", {"limit": 10})

# Mutations
manager.mutation("messages:create", {"text": "Hello!"})

# Actions
manager.action("emails:send", {"to": "user@example.com"})

# Health check
health = manager.health_check()

# Backup operations
snapshots = manager.list_snapshots()
manager.export_snapshot(snapshot_id, "backup.json")

# Bulk import
manager.import_data("table_name", data_list)
```

### ConvexAuthManager Class

```python
from convex_manager import ConvexAuthManager

auth = ConvexAuthManager(manager)

# Verify auth setup
status = auth.verify_auth_setup()

# Configure JWT (saves to local config)
auth.configure_jwt(private_key, jwks)
```

## 🔍 Examples

Run all examples:
```bash
uv run python examples.py
```

Available examples:
- Basic CRUD operations
- Health monitoring
- Auth configuration verification
- Backup and restore
- Bulk data import
- Custom function calls

## 🐛 Troubleshooting

### "Admin key not found"
- Ensure Docker containers are running: `cd .. && ./start.sh`
- Check admin key exists in `../.env`
- Verify key with: `cd .. && ./generate_admin_key.sh`

### "Connection refused"
- Check backend is running: `docker compose ps`
- Verify URL: `http://127.0.0.1:3210`
- Check logs: `docker compose logs backend`

### Python environment issues
- Use uv for consistent environments: `./setup-uv.sh`
- Or fallback to pip: `./setup.sh`

## 📝 Development

### Running with uv
```bash
# Install dev dependencies
uv pip install -e ".[dev]"

# Format code
uv run black .

# Lint
uv run ruff check .

# Test
uv run pytest
```

### Direct Python usage
```python
# The scripts auto-load from parent .env
from pathlib import Path
from dotenv import load_dotenv

parent_env = Path(__file__).parent.parent / '.env'
load_dotenv(parent_env)
```

## 🔗 Resources

- [Convex HTTP API](https://docs.convex.dev/http-api)
- [Convex Management API](https://docs.convex.dev/management-api)
- [uv Documentation](https://github.com/astral-sh/uv)