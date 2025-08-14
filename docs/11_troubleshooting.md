# Troubleshooting Guide

## Overview

Comprehensive troubleshooting guide for common issues with the self-hosted Convex backend, including diagnostic procedures, error resolutions, and recovery strategies.

## 🔍 Diagnostic Tools

### Health Check Script

```bash
#!/bin/bash
# health-check.sh

echo "=== Convex Health Check ==="
echo ""

# Check Docker containers
echo "📦 Container Status:"
docker-compose ps

# Check backend health
echo -e "\n🔌 Backend Health:"
curl -s http://127.0.0.1:3210/health | jq '.' || echo "Backend not responding"

# Check admin key
echo -e "\n🔑 Admin Key Validation:"
curl -s "http://127.0.0.1:3210/api/check_admin_key?adminKey=$ADMIN_KEY" | jq '.'

# Check database connection
echo -e "\n💾 Database Connection:"
docker-compose exec backend psql $DATABASE_URL -c "SELECT 1" || echo "Database connection failed"

# Check disk space
echo -e "\n💿 Disk Space:"
df -h | grep -E "/$|/var/lib/docker"

# Check memory usage
echo -e "\n🧠 Memory Usage:"
free -h

# Check logs for errors
echo -e "\n📝 Recent Errors:"
docker-compose logs --tail=20 | grep -i error

echo -e "\n✅ Health check complete"
```

## 🚨 Common Issues

### 1. Admin Key Invalid Error

**Symptoms:**
```
Error: The deployment URL or admin key is invalid
```

**Diagnosis:**
```bash
# Check current admin key
cat .env | grep ADMIN_KEY

# Verify backend is running
docker-compose ps backend

# Check if key matches instance
docker-compose exec backend bash -c 'source ./read_credentials.sh && echo "Instance: $INSTANCE_NAME"'
```

**Solutions:**

#### Solution A: Regenerate Admin Key
```bash
#!/bin/bash
# regenerate-admin-key.sh

# Stop services
docker-compose down

# Start backend only
docker-compose up -d backend

# Wait for health
sleep 10

# Generate new key
INSTANCE_NAME=$(docker-compose exec backend bash -c 'source ./read_credentials.sh && echo $INSTANCE_NAME' | tr -d '\r\n')
INSTANCE_SECRET=$(docker-compose exec backend bash -c 'source ./read_credentials.sh && echo $INSTANCE_SECRET' | tr -d '\r\n')
ADMIN_KEY=$(docker-compose exec backend bash -c "source ./read_credentials.sh && ./generate_key \"$INSTANCE_NAME\" \"$INSTANCE_SECRET\"" | tr -d '\r\n')

# Update .env
sed -i.bak "s/^ADMIN_KEY=.*/ADMIN_KEY=$ADMIN_KEY/" .env

echo "New admin key: $ADMIN_KEY"

# Restart all services
docker-compose up -d
```

#### Solution B: Reset Instance
```bash
# Complete reset (DATA LOSS WARNING)
docker-compose down -v
rm -rf convex_data
./start.sh
```

### 2. Container Won't Start

**Symptoms:**
```
convex-backend exited with code 1
Container constantly restarting
```

**Diagnosis:**
```bash
# Check logs
docker-compose logs backend

# Check port availability
lsof -i :3210
netstat -tulpn | grep 3210

# Check Docker resources
docker system df
docker stats
```

**Solutions:**

#### Port Conflict
```bash
# Kill process using port
sudo kill -9 $(lsof -t -i:3210)

# Or change port in .env
PORT=3220
SITE_PROXY_PORT=3221
```

#### Resource Issues
```bash
# Clean Docker resources
docker system prune -a --volumes
docker volume prune -f

# Increase Docker memory (Docker Desktop)
# Settings > Resources > Memory: 4GB minimum
```

### 3. Database Connection Failed

**Symptoms:**
```
Error: ECONNREFUSED 127.0.0.1:5432
Database connection timeout
```

**Diagnosis:**
```bash
# Check if using SQLite or PostgreSQL
cat .env | grep DATABASE_URL

# For PostgreSQL
docker-compose exec postgres psql -U postgres -c "SELECT 1"

# Check database logs
docker-compose logs postgres
```

**Solutions:**

#### SQLite Issues
```bash
# Check permissions
ls -la convex_data/
sudo chown -R $USER:$USER convex_data/

# Check corruption
sqlite3 convex_data/db.sqlite3 "PRAGMA integrity_check"
```

#### PostgreSQL Issues
```bash
# Restart database
docker-compose restart postgres

# Reset database (DATA LOSS)
docker-compose down
docker volume rm dudoxx-convex-docker_postgres_data
docker-compose up -d postgres

# Initialize new database
docker-compose exec postgres createdb -U postgres convex_prod
```

### 4. Authentication Failures

**Symptoms:**
```
JWT verification failed
Invalid signature
Session expired immediately
```

**Diagnosis:**
```bash
# Check JWT configuration
cat .env | grep JWT_PRIVATE_KEY
cat .env | grep JWKS

# Verify key format
openssl rsa -in auth-setup/private_key.pem -check
```

**Solutions:**

#### Regenerate JWT Keys
```bash
cd auth-setup
npm install
node generateKeys.mjs

# Update .env with new keys
JWT_PRIVATE_KEY=$(cat private_key.pem)
JWKS=$(cat jwks.json)
```

#### Fix Key Format
```bash
# Convert to PKCS8 if needed
openssl pkcs8 -topk8 -inform PEM -outform PEM -nocrypt \
  -in private_key.pem -out private_key_pkcs8.pem
```

### 5. File Upload Failures

**Symptoms:**
```
Upload failed with status 413
Storage quota exceeded
File not found after upload
```

**Diagnosis:**
```bash
# Check storage space
df -h convex_data/

# Check file count
find convex_data/files -type f | wc -l

# Check nginx limits (if using)
grep client_max_body_size /etc/nginx/nginx.conf
```

**Solutions:**

#### Increase Upload Limits
```nginx
# nginx.conf
http {
    client_max_body_size 100M;
    client_body_timeout 300s;
}
```

#### Clean Up Storage
```bash
# Remove old files
find convex_data/files -mtime +30 -delete

# Archive to S3
aws s3 sync convex_data/files s3://archive-bucket/
```

### 6. Performance Issues

**Symptoms:**
```
Slow queries
High CPU usage
Memory exhaustion
```

**Diagnosis:**
```bash
# Monitor resources
docker stats

# Check slow queries
docker-compose exec backend tail -f /var/log/convex/slow-queries.log

# Database performance
docker-compose exec postgres pg_stat_activity
```

**Solutions:**

#### Optimize Database
```sql
-- Add missing indexes
CREATE INDEX CONCURRENTLY idx_files_user_folder ON files(userId, folder);
CREATE INDEX CONCURRENTLY idx_sessions_expiration ON authSessions(expirationTime);

-- Vacuum and analyze
VACUUM ANALYZE;

-- Kill long-running queries
SELECT pg_terminate_backend(pid) 
FROM pg_stat_activity 
WHERE state = 'active' AND query_time > interval '5 minutes';
```

#### Scale Resources
```yaml
# docker-compose.yml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 8G
```

### 7. WebSocket Connection Issues

**Symptoms:**
```
WebSocket connection failed
Real-time updates not working
Connection constantly dropping
```

**Diagnosis:**
```javascript
// Test WebSocket connection
const ws = new WebSocket('ws://127.0.0.1:3210');
ws.onopen = () => console.log('Connected');
ws.onerror = (e) => console.error('Error:', e);
```

**Solutions:**

#### NGINX Configuration
```nginx
location / {
    proxy_pass http://backend:3210;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_read_timeout 86400;
}
```

#### Client Configuration
```typescript
const client = new ConvexReactClient(url, {
  webSocketConstructor: (url: string) => {
    const ws = new WebSocket(url);
    ws.addEventListener('error', (e) => {
      console.error('WebSocket error:', e);
      // Implement reconnection logic
    });
    return ws;
  }
});
```

### 8. Scheduled Functions Not Running

**Symptoms:**
```
Cron jobs not executing
Scheduled functions stuck in pending
No logs for scheduled tasks
```

**Diagnosis:**
```bash
# Check scheduler status
curl http://127.0.0.1:3210/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "path": "permanentScheduled:getScheduledFunctions",
    "args": {"limit": 10},
    "adminKey": "'$ADMIN_KEY'"
  }'

# Check cron logs
docker-compose logs backend | grep -i cron
```

**Solutions:**

#### Restart Scheduler
```typescript
// Force scheduler restart
await ctx.scheduler.cancel(functionId);
await ctx.scheduler.runAt(Date.now() + 1000, "function:name", args);
```

#### Clear Stuck Jobs
```sql
-- Clear old scheduled functions
DELETE FROM _scheduled_functions 
WHERE state = 'pending' AND scheduled_time < NOW() - INTERVAL '1 day';
```

## 🛠️ Recovery Procedures

### Database Recovery

```bash
#!/bin/bash
# database-recovery.sh

# 1. Stop services
docker-compose stop backend

# 2. Backup current database
docker-compose exec postgres pg_dump convex_prod > backup_$(date +%Y%m%d).sql

# 3. Check for corruption
docker-compose exec postgres psql convex_prod -c "
  SELECT schemaname, tablename 
  FROM pg_tables 
  WHERE schemaname = 'public'
" | while read schema table; do
  echo "Checking $table..."
  docker-compose exec postgres psql convex_prod -c "SELECT COUNT(*) FROM $table"
done

# 4. Repair if needed
docker-compose exec postgres psql convex_prod -c "REINDEX DATABASE convex_prod"
docker-compose exec postgres psql convex_prod -c "VACUUM FULL ANALYZE"

# 5. Restart services
docker-compose up -d
```

### File Storage Recovery

```bash
#!/bin/bash
# storage-recovery.sh

# 1. Check file integrity
find convex_data/files -type f -exec file {} \; | grep -i error

# 2. Verify metadata matches storage
docker-compose exec backend node -e "
  const files = db.query('files').collect();
  files.forEach(file => {
    if (!fs.existsSync(file.storageId)) {
      console.log('Missing:', file.filename);
    }
  });
"

# 3. Restore from backup
aws s3 sync s3://backup-bucket/files convex_data/files/

# 4. Update metadata
docker-compose exec backend node scripts/sync-storage.js
```

### Session Cleanup

```bash
#!/bin/bash
# session-cleanup.sh

# Clean expired sessions
docker-compose exec backend node -e "
  const now = Date.now();
  db.query('authSessions')
    .filter(s => s.expirationTime < now)
    .forEach(s => db.delete(s._id));
"

# Reset all sessions (force re-login)
docker-compose exec backend node -e "
  db.query('authSessions').forEach(s => db.delete(s._id));
  db.query('authRefreshTokens').forEach(t => db.delete(t._id));
"
```

## 📊 Performance Monitoring

### Query Performance Analysis

```sql
-- Find slow queries
SELECT 
  query,
  calls,
  mean_exec_time,
  total_exec_time
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 10;

-- Table sizes
SELECT 
  schemaname,
  tablename,
  pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Index usage
SELECT 
  schemaname,
  tablename,
  indexname,
  idx_scan,
  idx_tup_read,
  idx_tup_fetch
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;
```

### Resource Monitoring

```bash
#!/bin/bash
# monitor.sh

while true; do
  clear
  echo "=== Convex Monitor - $(date) ==="
  echo ""
  
  # Container stats
  docker stats --no-stream
  
  # Connection count
  echo -e "\nActive Connections:"
  curl -s http://127.0.0.1:3210/metrics | grep active_connections
  
  # Database connections
  echo -e "\nDatabase Connections:"
  docker-compose exec postgres psql -U postgres -c "
    SELECT COUNT(*) as connections FROM pg_stat_activity;
  "
  
  # Error rate
  echo -e "\nRecent Errors:"
  docker-compose logs --tail=5 | grep -i error
  
  sleep 5
done
```

## 🔐 Security Incident Response

### Suspicious Activity Detection

```bash
#!/bin/bash
# security-check.sh

# Check for unusual login attempts
docker-compose exec backend node -e "
  db.query('authLogs')
    .filter(l => !l.success)
    .group(l => l.ipAddress)
    .having(g => g.length > 10)
    .forEach(g => console.log('Suspicious IP:', g.key, 'Attempts:', g.length));
"

# Check for large data exports
docker-compose logs backend | grep -E "SELECT .* FROM .* LIMIT [0-9]{4,}"

# Check file access patterns
find convex_data/files -atime -1 -type f | wc -l
```

### Incident Response

```bash
# 1. Isolate the system
iptables -I INPUT -j DROP
iptables -I INPUT -s trusted_ip -j ACCEPT

# 2. Snapshot current state
docker-compose exec postgres pg_dump convex_prod > incident_$(date +%Y%m%d_%H%M%S).sql
tar -czf files_backup_$(date +%Y%m%d_%H%M%S).tar.gz convex_data/files/

# 3. Analyze logs
docker-compose logs > full_logs_$(date +%Y%m%d_%H%M%S).log
grep -i "auth\|login\|access" full_logs_*.log > auth_audit.log

# 4. Reset credentials
./regenerate-admin-key.sh
# Update all JWT keys
# Force password resets for all users

# 5. Restore service
iptables -D INPUT -j DROP
docker-compose restart
```

## 📝 Logging Configuration

### Enhanced Logging

```yaml
# docker-compose.yml
services:
  backend:
    environment:
      - LOG_LEVEL=debug
      - LOG_FORMAT=json
      - ENABLE_QUERY_LOGGING=true
      - ENABLE_AUDIT_LOGGING=true
    logging:
      driver: "json-file"
      options:
        max-size: "100m"
        max-file: "10"
        labels: "service=convex-backend"
```

### Log Aggregation

```bash
# Install Filebeat
curl -L -O https://artifacts.elastic.co/downloads/beats/filebeat/filebeat-8.0.0-linux-x86_64.tar.gz
tar xzvf filebeat-8.0.0-linux-x86_64.tar.gz

# Configure Filebeat
cat > filebeat.yml <<EOF
filebeat.inputs:
- type: container
  paths:
    - '/var/lib/docker/containers/*/*.log'
  processors:
    - add_docker_metadata:
        host: "unix:///var/run/docker.sock"

output.elasticsearch:
  hosts: ["localhost:9200"]
EOF

# Start Filebeat
./filebeat -e -c filebeat.yml
```

## 🆘 Getting Help

### Information to Provide

When seeking help, provide:

1. **System Information**
```bash
docker --version
docker-compose --version
uname -a
cat /etc/os-release
```

2. **Configuration**
```bash
cat .env | grep -v KEY | grep -v PASSWORD
docker-compose ps
```

3. **Error Logs**
```bash
docker-compose logs --tail=100 backend > error_logs.txt
```

4. **Health Check Output**
```bash
./health-check.sh > health_report.txt
```

### Support Channels

- **GitHub Issues**: https://github.com/get-convex/convex-backend/issues
- **Discord**: Convex Discord #self-hosted channel
- **Documentation**: https://docs.convex.dev/self-hosting
- **Stack Overflow**: Tag with `convex` and `self-hosted`

## 📚 Additional Resources

- [System Architecture](01_architecture.md)
- [Docker Setup](02_docker_setup.md)
- [API Reference](09_api_reference.md)
- [Deployment Guide](10_deployment_guide.md)

---

[← Previous: Deployment Guide](10_deployment_guide.md) | [Back to Index](00_index.md)