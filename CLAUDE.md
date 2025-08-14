# CLAUDE.md - Convex Self-Hosted Backend Development Guide

## 🎯 Purpose
This file provides Claude Code with essential context for developing applications using the self-hosted Convex backend. Follow these rules to ensure maintainability, security, and optimal performance.

## 🚀 Quick Start Commands

### Docker Services
```bash
# Start all services
./start.sh

# Stop all services  
./stop.sh

# View logs
docker-compose logs -f backend

# Regenerate admin key (if needed)
./generate_admin_key.sh
```

### Development Workflow
```bash
# Deploy Convex functions
cd sample-app && npx convex deploy

# Run Python management
cd python-management && uv run python convex_manager.py

# Monitor scheduled functions
uv run python monitor_schedules.py
```

## 🏗️ System Architecture

### Service URLs
- **Backend API**: `http://127.0.0.1:3210` (NEVER use localhost - CORS issues)
- **HTTP Actions**: `http://127.0.0.1:3211`
- **Dashboard**: `http://localhost:6791`
- **WebSocket**: `ws://127.0.0.1:3210`

### Critical Configuration
```env
# Located in dudoxx-convex-docker/.env
ADMIN_KEY=convex-self-hosted|01a72e02e72d93f097e9bc1fee0ef4612276f9a9b019178c8bedaa3ed8ac83dc6b2e1da45f
JWT_PRIVATE_KEY=[PKCS8 format required]
JWKS=[JSON Web Key Set]
```

## 📋 MUST Follow Rules

### 1. Environment Variables
- **ALWAYS** load admin key from parent `.env` using dotenv
- **NEVER** hardcode admin keys or credentials
- **ALWAYS** use `127.0.0.1` for API calls, not `localhost`

### 2. Authentication
- **MUST** use JWT with PKCS8 format for production
- **MUST** implement refresh token rotation
- **MUST** log all auth events to `authLogs` table

### 3. File Storage
- **MUST** use proper folder categories:
  - `medical-records`, `lab-results`, `prescriptions`
  - `imaging`, `insurance`, `consent-forms`
  - `reports`, `admin-documents`, `certificates`
- **MUST** validate file types and sizes before upload
- **MUST** store metadata in `files` table after upload

### 4. Database Operations
- **MUST** use indexes for queries (check existing indexes first)
- **MUST** use transactions for multi-table operations
- **MUST** validate all inputs with Convex validators

## 📚 Project Structure

```
dudoxx-convex-docker/
├── .env                    # SINGLE SOURCE OF TRUTH for config
├── docker-compose.yml      # Docker services definition
├── sample-app/            # NextJS + Convex application
│   ├── convex/           # Backend functions (EDIT HERE)
│   │   ├── schema.ts     # Database schema
│   │   ├── auth.ts       # Authentication functions
│   │   ├── users.ts      # User management
│   │   ├── doctors.ts    # Doctor profiles
│   │   └── files.ts      # File storage
│   └── .env.local        # Frontend config (auto-generated)
└── python-management/     # Python tools
    ├── convex_manager.py # Management client (AUTO-LOADS .env)
    └── *.py              # Various management scripts
```

## 🔧 Development Patterns

### NextJS + Convex Integration
```typescript
// ALWAYS use this pattern for mutations
const myMutation = useMutation(api.module.function);

// ALWAYS handle errors
try {
  await myMutation(args);
} catch (error) {
  console.error("Mutation failed:", error);
  // Show user-friendly error
}

// ALWAYS use optimistic updates for better UX
```

### Python Management Scripts
```python
# ALWAYS use this pattern
from pathlib import Path
from dotenv import load_dotenv
from convex_manager import ConvexManager

# Auto-load from parent .env
parent_env_path = Path(__file__).parent.parent / '.env'
load_dotenv(parent_env_path)

manager = ConvexManager()
```

### Convex Function Patterns
```typescript
// ALWAYS validate inputs
export const myFunction = mutation({
  args: {
    field: v.string(),
    optional: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    // ALWAYS check authentication
    const userId = await getUserId(ctx);
    if (!userId) throw new Error("Not authenticated");
    
    // Business logic here
  },
});
```

## 🔐 Security Requirements

### Authentication Flow
1. **ALWAYS** verify JWT signatures with PKCS8 public key
2. **ALWAYS** check token expiration
3. **ALWAYS** validate refresh tokens before issuing new ones
4. **NEVER** store plain text passwords
5. **ALWAYS** use bcrypt with salt rounds >= 10

### API Security
1. **ALWAYS** validate request origins (CORS)
2. **ALWAYS** rate limit API endpoints
3. **ALWAYS** sanitize user inputs
4. **NEVER** expose internal error messages
5. **ALWAYS** use HTTPS in production

## 📊 Database Schema Rules

### Core Tables
- `users` - Primary user accounts
- `doctors` - Medical professional profiles (1:1 with users)
- `files` - File metadata (actual files in blob storage)
- `authSessions` - Active user sessions
- `authLogs` - Audit trail (NEVER delete)

### Query Patterns
```typescript
// PREFER indexed queries
.withIndex("by_user", q => q.eq("userId", userId))

// AVOID full table scans
.filter(q => q.eq(q.field("field"), value)) // Only after index

// USE pagination for large datasets
.paginate(paginationOpts)
```

## 🚦 Testing Requirements

### Before Committing
1. Run TypeScript checks: `npm run typecheck`
2. Run tests: `npm test`
3. Check Convex deployment: `npx convex deploy --dry-run`
4. Verify Docker health: `docker-compose ps`

### Test Coverage
- Unit tests for all utility functions
- Integration tests for auth flows
- E2E tests for critical user paths
- Load tests before production

## 🔄 Scheduled Functions

### Cron Jobs (Already Configured)
- Every minute: Health check
- Every 5 min: Database stats
- Every 30 min: Session cleanup
- Daily: Reports and metrics

### Creating New Scheduled Tasks
```typescript
// Use runAt for specific times
await ctx.scheduler.runAt(timestamp, "module:function", args);

// Use runAfter for delays
await ctx.scheduler.runAfter(delayMs, "module:function", args);
```

## 📝 Documentation Standards

### Code Comments
```typescript
/**
 * Brief description
 * @param paramName - What it does
 * @returns What it returns
 * @throws When it throws
 */
```

### Git Commits
```
type(scope): description

- feat: New feature
- fix: Bug fix
- docs: Documentation
- refactor: Code refactoring
- test: Tests
- chore: Maintenance
```

## ⚠️ Common Pitfalls to Avoid

1. **DON'T** use `localhost` for API calls - use `127.0.0.1`
2. **DON'T** hardcode credentials - use environment variables
3. **DON'T** skip input validation - always validate
4. **DON'T** ignore TypeScript errors - fix them
5. **DON'T** create new files without checking existing patterns
6. **DON'T** bypass authentication checks
7. **DON'T** store sensitive data in plain text
8. **DON'T** use synchronous operations in mutations

## 🎬 Quick Actions

### Create New User
```python
uv run python -c "
from convex_manager import ConvexManager
m = ConvexManager()
m.mutation('users:create', {'email': 'test@example.com', 'password': 'secure123'})
"
```

### Upload File
```python
uv run python upload_100_files.py
```

### Check System Health
```bash
curl http://127.0.0.1:3210/health
```

## 🔗 Related Documentation
- See `CLAUDE_annex_01_api.md` for API patterns
- See `CLAUDE_annex_02_nextjs.md` for NextJS specifics
- See `CLAUDE_annex_03_python.md` for Python development
- See `CLAUDE_annex_04_troubleshooting.md` for debugging

## 🚨 Emergency Procedures

### If Admin Key Invalid
```bash
./generate_admin_key.sh
# Update .env with new key
docker-compose restart
```

### If Database Corrupted
```bash
# Restore from backup
docker-compose exec backend sqlite3 /convex/data/db.sqlite3 ".restore /backup/latest.db"
```

### If Services Won't Start
```bash
docker-compose down -v  # WARNING: Data loss
./start.sh             # Fresh start
```

---

**Remember**: This is a self-hosted Convex instance. Always verify service health before development. When in doubt, check the dashboard at http://localhost:6791