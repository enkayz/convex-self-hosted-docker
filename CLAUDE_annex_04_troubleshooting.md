# CLAUDE_annex_04_troubleshooting.md - Debugging & Troubleshooting Guide

## 🎯 Purpose
Comprehensive troubleshooting guide for resolving common issues with the self-hosted Convex Docker backend. Use this guide when encountering errors or unexpected behavior.

## 🚨 Critical Health Checks

### Quick System Status
```bash
# Check all services
docker-compose ps

# Check backend health
curl http://127.0.0.1:3210/health

# Check logs
docker-compose logs -f backend

# Check disk space
df -h /var/lib/docker

# Check memory usage
docker stats --no-stream
```

### Service Health Matrix
| Service | Healthy | Unhealthy Signs | Quick Fix |
|---------|---------|-----------------|-----------|
| Backend | Port 3210 responds | Connection refused | `docker-compose restart backend` |
| Site | Port 3211 responds | 502 errors | `docker-compose restart site` |
| Dashboard | Port 6791 accessible | Blank page | Clear browser cache |
| PostgreSQL | Port 5432 accepts connections | Connection timeout | Check disk space |
| Admin Key | Queries work | 401 Unauthorized | Regenerate key |

## 🔍 Common Issues & Solutions

### Issue 1: Connection Refused on Port 3210
**Symptoms:**
```
Error: connect ECONNREFUSED 127.0.0.1:3210
```

**Diagnosis:**
```bash
# Check if container is running
docker-compose ps backend

# Check port binding
netstat -an | grep 3210

# Check Docker logs
docker-compose logs --tail=50 backend
```

**Solutions:**
```bash
# Solution 1: Restart backend
docker-compose restart backend

# Solution 2: Recreate container
docker-compose down backend
docker-compose up -d backend

# Solution 3: Check port conflicts
lsof -i :3210
# Kill conflicting process if found

# Solution 4: Reset Docker network
docker network prune
docker-compose down
docker-compose up -d
```

### Issue 2: CORS Errors
**Symptoms:**
```
Access to fetch at 'http://localhost:3210' from origin 'http://localhost:3000' has been blocked by CORS policy
```

**Root Cause:** Using `localhost` instead of `127.0.0.1`

**Solutions:**
```javascript
// ❌ WRONG
const convex = new ConvexReactClient("http://localhost:3210");

// ✅ CORRECT
const convex = new ConvexReactClient("http://127.0.0.1:3210");
```

```bash
# Update .env.local
NEXT_PUBLIC_CONVEX_URL=http://127.0.0.1:3210
CONVEX_DEPLOY_URL=http://127.0.0.1:3210
```

### Issue 3: Admin Key Invalid
**Symptoms:**
```
Error: Invalid admin key
ConvexError: Unauthorized
```

**Diagnosis:**
```bash
# Check current admin key
cat .env | grep ADMIN_KEY

# Verify key format (should start with "convex-self-hosted|")
echo $ADMIN_KEY | head -c 20
```

**Solutions:**
```bash
# Solution 1: Regenerate admin key
./generate_admin_key.sh

# Solution 2: Manual key generation
openssl rand -hex 32 | awk '{print "convex-self-hosted|" $1}'

# Solution 3: Update all references
# Update .env
vim .env
# Update sample-app/.env.local
vim sample-app/.env.local
# Restart services
docker-compose restart
```

### Issue 4: WebSocket Disconnections
**Symptoms:**
```
WebSocket connection failed
Subscription dropped
Real-time updates not working
```

**Diagnosis:**
```javascript
// Add WebSocket debugging
const convex = new ConvexReactClient(url, {
  onWebSocketError: (error) => {
    console.error("WebSocket error:", error);
  },
  onWebSocketClose: (event) => {
    console.log("WebSocket closed:", event.code, event.reason);
  }
});
```

**Solutions:**
```bash
# Solution 1: Check WebSocket endpoint
wscat -c ws://127.0.0.1:3210

# Solution 2: Increase timeout
docker-compose exec backend \
  sh -c 'echo "websocket.timeout=300000" >> config.toml'

# Solution 3: Check proxy settings
# If behind proxy, configure WebSocket upgrade
# nginx.conf
location /socket {
    proxy_pass http://127.0.0.1:3210;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
}
```

### Issue 5: Database Locked
**Symptoms:**
```
Error: database is locked
SQLITE_BUSY: database is locked
```

**Diagnosis:**
```bash
# Check active connections
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 "PRAGMA journal_mode;"

# Check for locks
docker-compose exec backend \
  lsof | grep db.sqlite3
```

**Solutions:**
```bash
# Solution 1: Restart backend (graceful)
docker-compose restart backend

# Solution 2: Force unlock
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 "PRAGMA journal_mode=DELETE;"

# Solution 3: Backup and restore
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 ".backup /tmp/backup.db"
docker-compose down
docker-compose up -d
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 ".restore /tmp/backup.db"
```

### Issue 6: File Upload Failures
**Symptoms:**
```
Error: Failed to generate upload URL
413 Payload Too Large
```

**Diagnosis:**
```bash
# Check storage directory
docker-compose exec backend ls -la /convex/data/storage/

# Check disk space
docker-compose exec backend df -h

# Check file permissions
docker-compose exec backend ls -la /convex/data/
```

**Solutions:**
```bash
# Solution 1: Fix permissions
docker-compose exec backend \
  chmod -R 755 /convex/data/storage/

# Solution 2: Increase upload limit
# In convex/files.ts
export const generateUploadUrl = mutation({
  handler: async (ctx) => {
    return await ctx.storage.generateUploadUrl({
      maxSizeBytes: 50 * 1024 * 1024  // 50MB
    });
  },
});

# Solution 3: Clean up old files
docker-compose exec backend \
  find /convex/data/storage -mtime +30 -delete
```

### Issue 7: Memory Issues
**Symptoms:**
```
Container killed due to OOM
Slow performance
Random crashes
```

**Diagnosis:**
```bash
# Check memory usage
docker stats --no-stream

# Check container limits
docker inspect backend | grep -i memory

# Check system memory
free -h
```

**Solutions:**
```yaml
# Solution 1: Increase memory limits in docker-compose.yml
services:
  backend:
    mem_limit: 2g
    memswap_limit: 2g
```

```bash
# Solution 2: Optimize queries
# Use indexes and pagination

# Solution 3: Clear cache
docker-compose exec backend \
  sh -c 'echo 3 > /proc/sys/vm/drop_caches'

# Solution 4: Restart with cleanup
docker-compose down
docker system prune -a
docker-compose up -d
```

### Issue 8: Scheduled Functions Not Running
**Symptoms:**
```
Cron jobs not executing
Scheduled tasks delayed
No entries in scheduler table
```

**Diagnosis:**
```python
# Check scheduled functions
import convex_manager
manager = ConvexManager()
scheduled = manager.query("_scheduled_functions:list")
print(f"Scheduled functions: {len(scheduled)}")
```

**Solutions:**
```bash
# Solution 1: Restart scheduler service
docker-compose exec backend \
  pkill -f scheduler && sleep 2 && ./start-scheduler.sh

# Solution 2: Re-register cron jobs
cd sample-app
npx convex run scheduled:registerCronJobs

# Solution 3: Check timezone
docker-compose exec backend date
# Set correct timezone if needed
docker-compose exec backend \
  ln -sf /usr/share/zoneinfo/America/New_York /etc/localtime
```

## 🔧 Advanced Debugging

### Enable Debug Logging
```bash
# Backend debug mode
docker-compose exec backend \
  sh -c 'echo "log.level=debug" >> config.toml'
docker-compose restart backend

# Convex function logging
export DEBUG=convex:*
npx convex dev
```

### Database Inspection
```bash
# Connect to SQLite
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3

# Useful SQLite commands
.tables                    # List all tables
.schema users             # Show table schema
SELECT COUNT(*) FROM users;  # Count records
.dump users              # Export table
.exit                    # Exit SQLite
```

### Network Debugging
```bash
# Test internal connectivity
docker-compose exec backend ping site

# Check DNS resolution
docker-compose exec backend nslookup site

# Trace network path
docker-compose exec backend traceroute 127.0.0.1

# Monitor network traffic
docker-compose exec backend tcpdump -i any port 3210
```

### Performance Profiling
```javascript
// Add timing to Convex functions
export const slowFunction = mutation({
  handler: async (ctx, args) => {
    const start = Date.now();
    
    // Your code here
    
    const duration = Date.now() - start;
    if (duration > 1000) {
      console.warn(`Slow query: ${duration}ms`);
    }
    
    return result;
  },
});
```

## 📊 Monitoring Commands

### Real-time Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend

# Last 100 lines
docker-compose logs --tail=100 backend

# Grep for errors
docker-compose logs | grep -i error
```

### Resource Monitoring
```bash
# CPU and Memory usage
watch -n 1 docker stats

# Disk I/O
docker-compose exec backend iostat -x 1

# Network connections
docker-compose exec backend netstat -anp
```

### Database Monitoring
```python
# monitor_db.py
from convex_manager import ConvexManager
import time

manager = ConvexManager()

while True:
    stats = manager.query("system:getDatabaseStats")
    print(f"""
    Database Stats:
    - Tables: {stats['tableCount']}
    - Records: {stats['totalRecords']}
    - Size: {stats['sizeBytes'] / 1024 / 1024:.2f} MB
    - Indexes: {stats['indexCount']}
    """)
    time.sleep(60)
```

## 🛠️ Recovery Procedures

### Full System Reset
```bash
#!/bin/bash
# reset_system.sh

echo "⚠️ WARNING: This will delete all data!"
read -p "Continue? (y/n) " -n 1 -r
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    # Stop all services
    docker-compose down -v
    
    # Clean Docker
    docker system prune -a -f
    
    # Remove data
    rm -rf ./data
    
    # Recreate
    ./start.sh
    
    echo "✅ System reset complete"
fi
```

### Backup and Restore
```bash
# Backup
./backup.sh

# Restore from backup
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 ".restore /backup/$(date +%Y%m%d).db"
```

### Emergency Admin Access
```python
# emergency_admin.py
import os
import sqlite3
import bcrypt

# Direct database access (emergency only!)
conn = sqlite3.connect('./data/db.sqlite3')
cursor = conn.cursor()

# Create emergency admin
email = "emergency@admin.com"
password = bcrypt.hashpw(b"Emergency123!", bcrypt.gensalt())

cursor.execute("""
    INSERT INTO users (email, password, role, createdAt)
    VALUES (?, ?, 'admin', datetime('now'))
""", (email, password))

conn.commit()
conn.close()

print(f"Emergency admin created: {email}")
```

## 📝 Debug Checklist

### Before Reporting Issues
- [ ] Check Docker is running: `docker info`
- [ ] Verify all services are up: `docker-compose ps`
- [ ] Check logs for errors: `docker-compose logs | grep ERROR`
- [ ] Test health endpoint: `curl http://127.0.0.1:3210/health`
- [ ] Verify admin key is set: `echo $ADMIN_KEY`
- [ ] Check disk space: `df -h`
- [ ] Check memory: `free -h`
- [ ] Try restart: `docker-compose restart`
- [ ] Check for port conflicts: `lsof -i :3210,3211,5432,6791`
- [ ] Verify network: `docker network ls`

### Information to Collect
```bash
# System info
uname -a
docker --version
docker-compose --version

# Service status
docker-compose ps
docker-compose logs --tail=100

# Configuration
cat .env | grep -v KEY
cat docker-compose.yml

# Error messages
# Copy exact error from console/logs
```

## 🚑 Emergency Contacts

### Quick Commands
```bash
# Full restart
./stop.sh && ./start.sh

# View all logs
docker-compose logs > debug.log

# Export database
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 .dump > backup.sql

# System report
./debug_report.sh > system_report.txt
```

### Common Error Codes
| Code | Meaning | Action |
|------|---------|--------|
| 401 | Unauthorized | Check admin key |
| 403 | Forbidden | Check permissions |
| 404 | Not found | Verify endpoint |
| 413 | Payload too large | Increase limits |
| 429 | Rate limited | Reduce request rate |
| 500 | Internal error | Check logs |
| 502 | Bad gateway | Restart services |
| 503 | Service unavailable | Check Docker |

## 🔄 Maintenance Scripts

### Daily Maintenance
```bash
#!/bin/bash
# daily_maintenance.sh

# Cleanup old logs
find ./logs -mtime +7 -delete

# Vacuum database
docker-compose exec backend \
  sqlite3 /convex/data/db.sqlite3 "VACUUM;"

# Clear temp files
docker-compose exec backend \
  find /tmp -mtime +1 -delete

# Restart if memory > 80%
MEMORY=$(docker stats --no-stream --format "{{.MemPerc}}" backend | tr -d '%')
if [ ${MEMORY%.*} -gt 80 ]; then
    docker-compose restart backend
fi
```

### Health Monitor
```python
# health_monitor.py
import requests
import time
import smtplib
from email.mime.text import MIMEText

def check_health():
    try:
        response = requests.get("http://127.0.0.1:3210/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def send_alert(message):
    # Configure email alerts
    msg = MIMEText(message)
    msg['Subject'] = 'Convex Backend Alert'
    msg['From'] = 'monitor@example.com'
    msg['To'] = 'admin@example.com'
    
    # Send email (configure SMTP)
    # s = smtplib.SMTP('localhost')
    # s.send_message(msg)
    # s.quit()
    
    print(f"ALERT: {message}")

# Monitor loop
consecutive_failures = 0

while True:
    if not check_health():
        consecutive_failures += 1
        
        if consecutive_failures >= 3:
            send_alert(f"Backend down for {consecutive_failures} checks")
            
            # Attempt auto-recovery
            os.system("docker-compose restart backend")
            time.sleep(30)
    else:
        if consecutive_failures > 0:
            send_alert("Backend recovered")
        consecutive_failures = 0
    
    time.sleep(60)
```

---

**Remember**: Most issues can be resolved with a simple restart. Always check logs first. When in doubt, use `127.0.0.1` instead of `localhost` and verify the admin key is correctly set.