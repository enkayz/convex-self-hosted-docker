# 📖 Usage Guide

This guide provides detailed instructions for using the Convex Self-Hosted Docker solution.

## Table of Contents
- [Installation](#installation)
- [Basic Usage](#basic-usage)
- [Advanced Configuration](#advanced-configuration)
- [API Reference](#api-reference)
- [Management Tools](#management-tools)
- [Troubleshooting](#troubleshooting)

## Installation

### System Requirements

- **Operating System**: Linux, macOS, Windows (with WSL2)
- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher
- **Memory**: Minimum 4GB RAM (8GB recommended)
- **Storage**: 10GB free disk space
- **Network**: Ports 3210, 3211, 5432, 6791 available

### Step-by-Step Installation

1. **Clone the Repository**
```bash
git clone https://github.com/Walid-Azur/convex-self-hosted-docker.git
cd convex-self-hosted-docker
```

2. **Configure Environment**
```bash
# Copy example environment file
cp .env.example .env

# Generate admin key
./generate_admin_key.sh

# Edit .env with your generated key
nano .env
```

3. **Start Services**
```bash
# Start all Docker services
./start.sh

# Verify services are running
docker-compose ps
```

4. **Verify Installation**
```bash
# Check backend health
curl http://127.0.0.1:3210/health

# Access dashboard
open http://localhost:6791
```

## Basic Usage

### Creating Your First Application

#### NextJS Application

1. **Initialize NextJS App**
```bash
cd sample-app
npm install
```

2. **Configure Convex**
```bash
# Point to self-hosted backend
npx convex init --url http://127.0.0.1:3210
```

3. **Deploy Functions**
```bash
npx convex deploy
```

4. **Start Development Server**
```bash
npm run dev
# Access at http://localhost:3000
```

#### Python Application

1. **Setup Python Environment**
```bash
cd python-management
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

2. **Run Management Script**
```bash
uv run python convex_manager.py
```

### Database Operations

#### Query Data
```python
from convex_manager import ConvexManager

manager = ConvexManager()
users = manager.query("users:list", {"limit": 10})
print(users)
```

#### Create Records
```python
user_id = manager.mutation("users:create", {
    "email": "user@example.com",
    "name": "John Doe",
    "role": "user"
})
```

#### Real-time Subscriptions
```javascript
// NextJS component
import { useQuery } from "convex/react";
import { api } from "@/convex/_generated/api";

function UsersList() {
  const users = useQuery(api.users.list);
  // Component automatically re-renders on data changes
}
```

### File Storage

#### Upload Files
```python
# Python file upload
manager.upload_file("path/to/file.pdf", folder="medical-records")
```

```javascript
// NextJS file upload
const generateUploadUrl = useMutation(api.files.generateUploadUrl);
const uploadUrl = await generateUploadUrl();
// Upload file to URL
```

#### Available Folders
- `medical-records` - Patient medical records
- `lab-results` - Laboratory test results
- `prescriptions` - Medical prescriptions
- `imaging` - Medical imaging files
- `insurance` - Insurance documents
- `consent-forms` - Patient consent forms
- `reports` - Medical reports
- `admin-documents` - Administrative files
- `certificates` - Medical certificates

## Advanced Configuration

### Authentication Setup

#### JWT Configuration
```env
# Generate PKCS8 keys
openssl genpkey -algorithm RSA -out private.pem -pkeyopt rsa_keygen_bits:2048
openssl rsa -pubout -in private.pem -out public.pem

# Convert to PKCS8 format
openssl pkcs8 -topk8 -inform PEM -in private.pem -out private_pkcs8.pem -nocrypt

# Add to .env
JWT_PRIVATE_KEY=$(cat private_pkcs8.pem | base64)
```

#### Session Management
```typescript
// Configure session duration
export const AUTH_CONFIG = {
  sessionDuration: 24 * 60 * 60 * 1000, // 24 hours
  refreshTokenDuration: 7 * 24 * 60 * 60 * 1000, // 7 days
  maxSessions: 5, // Maximum concurrent sessions per user
};
```

### Scheduled Functions

#### Register Cron Jobs
```typescript
// convex/crons.ts
import { cronJobs } from "convex/server";

export default cronJobs({
  "cleanup": {
    schedule: "0 2 * * *", // Daily at 2 AM
    handler: "scheduled:cleanupOldSessions",
  },
  "backup": {
    schedule: "0 */6 * * *", // Every 6 hours
    handler: "scheduled:backupDatabase",
  },
  "reports": {
    schedule: "0 9 * * 1", // Weekly Monday 9 AM
    handler: "scheduled:generateWeeklyReport",
  },
});
```

#### Manual Scheduling
```python
# Schedule a task to run in 5 minutes
manager.schedule_function(
    "notifications:send",
    delay_ms=5 * 60 * 1000,
    args={"userId": "user123", "message": "Reminder"}
)
```

### Performance Optimization

#### Database Indexing
```typescript
// convex/schema.ts
import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";

export default defineSchema({
  users: defineTable({
    email: v.string(),
    name: v.string(),
    createdAt: v.number(),
  })
    .index("by_email", ["email"])
    .index("by_created", ["createdAt"]),
});
```

#### Query Optimization
```typescript
// Use indexes for efficient queries
export const getUserByEmail = query({
  args: { email: v.string() },
  handler: async (ctx, args) => {
    return await ctx.db
      .query("users")
      .withIndex("by_email", q => q.eq("email", args.email))
      .unique();
  },
});
```

## API Reference

### REST Endpoints

#### Authentication
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "secure123"
}
```

#### Users
```http
GET /api/users
Authorization: Bearer <token>

POST /api/users
Authorization: Bearer <token>
Content-Type: application/json

{
  "email": "new@example.com",
  "name": "New User",
  "role": "user"
}
```

#### Files
```http
POST /api/files/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data

file: <binary>
folder: "medical-records"
```

### WebSocket Subscriptions

```javascript
// Connect to WebSocket
const ws = new WebSocket('ws://127.0.0.1:3210');

// Subscribe to query
ws.send(JSON.stringify({
  type: 'subscribe',
  query: 'users.list',
  args: { limit: 10 },
  id: 'sub_1'
}));

// Receive updates
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Update:', data);
};
```

## Management Tools

### Backup & Restore

#### Automated Backup
```bash
# Run backup script
./scripts/backup.sh

# Backup with timestamp
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 \
  ".backup /backup/backup_$(date +%Y%m%d_%H%M%S).db"
```

#### Restore from Backup
```bash
# List available backups
ls -la ./backups/

# Restore specific backup
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 \
  ".restore /backup/backup_20240815_120000.db"
```

### Monitoring

#### Real-time Monitoring
```python
# monitor.py
from convex_manager import ConvexManager
import time

manager = ConvexManager()

while True:
    stats = manager.query("system:stats")
    print(f"""
    System Status ({time.strftime('%H:%M:%S')})
    =====================================
    Active Users: {stats['activeUsers']}
    Total Files: {stats['totalFiles']}
    Storage Used: {stats['storageUsed'] / 1024 / 1024:.2f} MB
    API Calls/min: {stats['apiCallsPerMinute']}
    """)
    time.sleep(60)
```

#### Log Analysis
```bash
# View recent errors
docker-compose logs backend | grep ERROR | tail -20

# Monitor real-time logs
docker-compose logs -f backend

# Export logs for analysis
docker-compose logs > system_logs_$(date +%Y%m%d).txt
```

### Database Management

#### Direct Database Access
```bash
# Connect to SQLite
docker-compose exec backend sqlite3 /convex/data/db.sqlite3

# Common SQLite commands
.tables              # List all tables
.schema users        # Show table structure
.mode column         # Format output
.headers on          # Show column headers
SELECT * FROM users LIMIT 10;
.exit
```

#### Database Maintenance
```bash
# Vacuum database (optimize storage)
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 "VACUUM;"

# Analyze database (update statistics)
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 "ANALYZE;"

# Check integrity
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 "PRAGMA integrity_check;"
```

## Troubleshooting

### Common Issues

#### Connection Refused
```bash
# Check if services are running
docker-compose ps

# Restart backend
docker-compose restart backend

# Check port availability
lsof -i :3210
```

#### CORS Errors
```javascript
// Always use 127.0.0.1 instead of localhost
const client = new ConvexReactClient("http://127.0.0.1:3210");
// NOT: "http://localhost:3210"
```

#### Admin Key Issues
```bash
# Regenerate admin key
./generate_admin_key.sh

# Update .env and restart
docker-compose down
docker-compose up -d
```

### Debug Mode

#### Enable Debug Logging
```bash
# Set debug environment variable
export DEBUG=convex:*

# Run with verbose logging
docker-compose up --verbose
```

#### Performance Profiling
```javascript
// Add timing to functions
export const slowQuery = query({
  handler: async (ctx, args) => {
    const start = Date.now();
    // Your query logic
    const duration = Date.now() - start;
    console.log(`Query took ${duration}ms`);
    return result;
  },
});
```

## Security Best Practices

1. **Always use HTTPS in production**
2. **Rotate admin keys regularly**
3. **Implement rate limiting**
4. **Use environment variables for secrets**
5. **Enable audit logging**
6. **Regular security updates**
7. **Backup data frequently**
8. **Monitor for suspicious activity**

## Additional Resources

- [Main README](README.md)
- [Contributing Guide](CONTRIBUTING.md)
- [API Documentation](CLAUDE_annex_01_api.md)
- [NextJS Guide](CLAUDE_annex_02_nextjs.md)
- [Python Guide](CLAUDE_annex_03_python.md)
- [Troubleshooting](CLAUDE_annex_04_troubleshooting.md)

---

For more help, contact: walid@acceleate.com