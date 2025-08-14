# Deployment Guide

## Overview

Complete guide for deploying the self-hosted Convex backend to production environments, including cloud providers, scaling strategies, and security best practices.

## 🚀 Deployment Options

```mermaid
graph TB
    subgraph "Deployment Targets"
        Local[Local Docker]
        VPS[VPS/Dedicated Server]
        AWS[AWS ECS/Fargate]
        GCP[Google Cloud Run]
        Azure[Azure Container]
        K8s[Kubernetes]
    end
    
    subgraph "Components"
        Backend[Convex Backend]
        Dashboard[Admin Dashboard]
        DB[Database]
        Storage[File Storage]
        LB[Load Balancer]
        CDN[CDN]
    end
    
    Local --> Backend
    VPS --> Backend
    AWS --> Backend
    GCP --> Backend
    Azure --> Backend
    K8s --> Backend
    
    Backend --> DB
    Backend --> Storage
    LB --> Backend
    CDN --> Storage
```

## 📋 Pre-Deployment Checklist

### Requirements

- [ ] Domain name with DNS control
- [ ] SSL certificate (Let's Encrypt or commercial)
- [ ] Production database (PostgreSQL/MySQL)
- [ ] Object storage (S3-compatible)
- [ ] Monitoring solution
- [ ] Backup strategy
- [ ] CI/CD pipeline

### Security Audit

- [ ] Change all default passwords
- [ ] Generate new JWT keys
- [ ] Configure firewall rules
- [ ] Enable rate limiting
- [ ] Set up intrusion detection
- [ ] Configure log aggregation
- [ ] Implement secrets management

## 🏗️ Production Configuration

### 1. Environment Variables

Create `.env.production`:

```bash
# Core Configuration
HOSTNAME=your-domain.com
PORT=3210
SITE_PROXY_PORT=3211
NODE_ENV=production

# Database (PostgreSQL)
DATABASE_URL=postgresql://user:password@db-host:5432/convex_prod
DATABASE_POOL_SIZE=20
DATABASE_SSL=require

# Storage (S3-compatible)
STORAGE_TYPE=s3
S3_BUCKET=convex-storage-prod
S3_REGION=us-east-1
S3_ACCESS_KEY_ID=your-access-key
S3_SECRET_ACCESS_KEY=your-secret-key
S3_ENDPOINT=https://s3.amazonaws.com

# Authentication
JWT_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----
[Production RSA Private Key]
-----END PRIVATE KEY-----"

JWKS='{
  "keys": [{
    "kty": "RSA",
    "use": "sig",
    "alg": "RS256",
    "n": "...",
    "e": "AQAB",
    "kid": "prod-key-1"
  }]
}'

# Admin Configuration
ADMIN_KEY=convex-self-hosted|[production-admin-key]
ADMIN_EMAIL=admin@your-domain.com

# Security
CORS_ORIGINS=https://your-app.com,https://www.your-app.com
RATE_LIMIT_WINDOW=60000
RATE_LIMIT_MAX_REQUESTS=100

# Monitoring
ENABLE_METRICS=true
METRICS_PORT=9090
LOG_LEVEL=info
SENTRY_DSN=https://xxx@sentry.io/xxx

# Dashboard
DASHBOARD_HOSTNAME=0.0.0.0
DASHBOARD_PORT=6791
DASHBOARD_BASE_URL=https://dashboard.your-domain.com
```

### 2. Docker Compose Production

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  backend:
    image: ghcr.io/get-convex/convex-backend:latest
    restart: always
    ports:
      - "127.0.0.1:3210:3210"
      - "127.0.0.1:3211:3211"
    environment:
      - NODE_ENV=production
      - DATABASE_URL=${DATABASE_URL}
      - JWT_PRIVATE_KEY=${JWT_PRIVATE_KEY}
      - JWKS=${JWKS}
    volumes:
      - ./data:/convex/data
      - ./logs:/var/log/convex
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3210/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
    logging:
      driver: "json-file"
      options:
        max-size: "100m"
        max-file: "10"

  dashboard:
    image: ghcr.io/get-convex/convex-dashboard:latest
    restart: always
    ports:
      - "127.0.0.1:6791:6791"
    environment:
      - NODE_ENV=production
      - BACKEND_URL=http://backend:3210
    depends_on:
      backend:
        condition: service_healthy

  nginx:
    image: nginx:alpine
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/sites:/etc/nginx/sites-enabled:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
      - ./nginx/logs:/var/log/nginx
    depends_on:
      - backend
      - dashboard

  postgres:
    image: postgres:15-alpine
    restart: always
    environment:
      - POSTGRES_DB=convex_prod
      - POSTGRES_USER=${DB_USER}
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backups:/backups
    ports:
      - "127.0.0.1:5432:5432"

  redis:
    image: redis:7-alpine
    restart: always
    command: redis-server --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data:/data
    ports:
      - "127.0.0.1:6379:6379"

volumes:
  postgres_data:
  redis_data:
```

## 🔒 NGINX Configuration

### SSL Configuration

Create `nginx/sites/convex.conf`:

```nginx
# Backend API
server {
    listen 443 ssl http2;
    server_name api.your-domain.com;

    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Strict-Transport-Security "max-age=31536000" always;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req zone=api burst=20 nodelay;

    location / {
        proxy_pass http://backend:3210;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket support
        proxy_read_timeout 86400;
    }

    # HTTP Actions endpoint
    location /actions {
        proxy_pass http://backend:3211;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# Dashboard
server {
    listen 443 ssl http2;
    server_name dashboard.your-domain.com;

    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;

    # IP whitelist for dashboard
    allow 10.0.0.0/8;
    allow 192.168.0.0/16;
    deny all;

    location / {
        proxy_pass http://dashboard:6791;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}

# HTTP to HTTPS redirect
server {
    listen 80;
    server_name api.your-domain.com dashboard.your-domain.com;
    return 301 https://$server_name$request_uri;
}
```

## ☁️ Cloud Deployments

### AWS ECS/Fargate

#### Task Definition

```json
{
  "family": "convex-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "2048",
  "memory": "4096",
  "containerDefinitions": [
    {
      "name": "convex-backend",
      "image": "ghcr.io/get-convex/convex-backend:latest",
      "portMappings": [
        {
          "containerPort": 3210,
          "protocol": "tcp"
        },
        {
          "containerPort": 3211,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "NODE_ENV",
          "value": "production"
        }
      ],
      "secrets": [
        {
          "name": "DATABASE_URL",
          "valueFrom": "arn:aws:secretsmanager:region:account:secret:convex-db"
        },
        {
          "name": "JWT_PRIVATE_KEY",
          "valueFrom": "arn:aws:secretsmanager:region:account:secret:convex-jwt"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/convex-backend",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:3210/health || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3
      }
    }
  ]
}
```

#### CDK Stack

```typescript
// infrastructure/convex-stack.ts
import * as cdk from 'aws-cdk-lib';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import * as rds from 'aws-cdk-lib/aws-rds';
import * as s3 from 'aws-cdk-lib/aws-s3';

export class ConvexStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);

    // VPC
    const vpc = new ec2.Vpc(this, 'ConvexVPC', {
      maxAzs: 2
    });

    // RDS PostgreSQL
    const database = new rds.DatabaseInstance(this, 'ConvexDB', {
      engine: rds.DatabaseInstanceEngine.postgres({
        version: rds.PostgresEngineVersion.VER_15
      }),
      instanceType: ec2.InstanceType.of(
        ec2.InstanceClass.T3,
        ec2.InstanceSize.MEDIUM
      ),
      vpc,
      multiAz: true,
      allocatedStorage: 100,
      storageEncrypted: true,
      backupRetention: cdk.Duration.days(7)
    });

    // S3 Bucket for storage
    const storageBucket = new s3.Bucket(this, 'ConvexStorage', {
      encryption: s3.BucketEncryption.S3_MANAGED,
      versioned: true,
      lifecycleRules: [{
        id: 'delete-old-versions',
        noncurrentVersionExpiration: cdk.Duration.days(30)
      }]
    });

    // ECS Cluster
    const cluster = new ecs.Cluster(this, 'ConvexCluster', {
      vpc,
      containerInsights: true
    });

    // Fargate Service
    const taskDefinition = new ecs.FargateTaskDefinition(this, 'ConvexTask', {
      memoryLimitMiB: 4096,
      cpu: 2048
    });

    const container = taskDefinition.addContainer('convex-backend', {
      image: ecs.ContainerImage.fromRegistry('ghcr.io/get-convex/convex-backend:latest'),
      environment: {
        NODE_ENV: 'production',
        S3_BUCKET: storageBucket.bucketName
      },
      secrets: {
        DATABASE_URL: ecs.Secret.fromSecretsManager(database.secret!, 'connectionString')
      },
      logging: ecs.LogDrivers.awsLogs({
        streamPrefix: 'convex'
      })
    });

    container.addPortMappings({
      containerPort: 3210,
      protocol: ecs.Protocol.TCP
    });

    const service = new ecs.FargateService(this, 'ConvexService', {
      cluster,
      taskDefinition,
      desiredCount: 2,
      assignPublicIp: false
    });

    // Auto-scaling
    const scaling = service.autoScaleTaskCount({
      minCapacity: 2,
      maxCapacity: 10
    });

    scaling.scaleOnCpuUtilization('CpuScaling', {
      targetUtilizationPercent: 70
    });

    scaling.scaleOnMemoryUtilization('MemoryScaling', {
      targetUtilizationPercent: 80
    });
  }
}
```

### Kubernetes Deployment

#### Deployment Manifest

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: convex-backend
  namespace: convex
spec:
  replicas: 3
  selector:
    matchLabels:
      app: convex-backend
  template:
    metadata:
      labels:
        app: convex-backend
    spec:
      containers:
      - name: convex-backend
        image: ghcr.io/get-convex/convex-backend:latest
        ports:
        - containerPort: 3210
        - containerPort: 3211
        env:
        - name: NODE_ENV
          value: "production"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: convex-secrets
              key: database-url
        - name: JWT_PRIVATE_KEY
          valueFrom:
            secretKeyRef:
              name: convex-secrets
              key: jwt-private-key
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 3210
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 3210
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: convex-backend
  namespace: convex
spec:
  selector:
    app: convex-backend
  ports:
  - name: api
    port: 3210
    targetPort: 3210
  - name: actions
    port: 3211
    targetPort: 3211
  type: ClusterIP
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: convex-ingress
  namespace: convex
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
    nginx.ingress.kubernetes.io/websocket-services: convex-backend
spec:
  tls:
  - hosts:
    - api.your-domain.com
    secretName: convex-tls
  rules:
  - host: api.your-domain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: convex-backend
            port:
              number: 3210
```

#### Helm Chart

```yaml
# helm/convex/values.yaml
replicaCount: 3

image:
  repository: ghcr.io/get-convex/convex-backend
  tag: latest
  pullPolicy: Always

service:
  type: ClusterIP
  ports:
    api: 3210
    actions: 3211

ingress:
  enabled: true
  className: nginx
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
  hosts:
    - host: api.your-domain.com
      paths:
        - path: /
          pathType: Prefix
  tls:
    - secretName: convex-tls
      hosts:
        - api.your-domain.com

resources:
  limits:
    cpu: 2000m
    memory: 4Gi
  requests:
    cpu: 1000m
    memory: 2Gi

autoscaling:
  enabled: true
  minReplicas: 3
  maxReplicas: 10
  targetCPUUtilizationPercentage: 70

postgresql:
  enabled: true
  auth:
    database: convex_prod
    username: convex
  primary:
    persistence:
      size: 100Gi
  metrics:
    enabled: true

redis:
  enabled: true
  auth:
    enabled: true
  replica:
    replicaCount: 2
```

## 📊 Monitoring & Observability

### Prometheus Metrics

```yaml
# monitoring/prometheus-config.yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'convex-backend'
    static_configs:
      - targets: ['convex-backend:9090']
    metrics_path: /metrics
```

### Grafana Dashboard

```json
{
  "dashboard": {
    "title": "Convex Backend Monitoring",
    "panels": [
      {
        "title": "Request Rate",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])"
          }
        ]
      },
      {
        "title": "Response Time",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))"
          }
        ]
      },
      {
        "title": "Active Connections",
        "targets": [
          {
            "expr": "convex_active_connections"
          }
        ]
      },
      {
        "title": "Database Connections",
        "targets": [
          {
            "expr": "pg_stat_database_numbackends"
          }
        ]
      }
    ]
  }
}
```

## 🔄 CI/CD Pipeline

### GitHub Actions

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: npm ci
      - run: npm test
      - run: npm run lint

  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build Docker image
        run: |
          docker build -t ghcr.io/${{ github.repository }}:${{ github.sha }} .
          docker tag ghcr.io/${{ github.repository }}:${{ github.sha }} ghcr.io/${{ github.repository }}:latest
      
      - name: Push to registry
        run: |
          echo ${{ secrets.GITHUB_TOKEN }} | docker login ghcr.io -u ${{ github.actor }} --password-stdin
          docker push ghcr.io/${{ github.repository }}:${{ github.sha }}
          docker push ghcr.io/${{ github.repository }}:latest

  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to production
        uses: appleboy/ssh-action@v0.1.5
        with:
          host: ${{ secrets.PROD_HOST }}
          username: ${{ secrets.PROD_USER }}
          key: ${{ secrets.PROD_SSH_KEY }}
          script: |
            cd /opt/convex
            docker-compose pull
            docker-compose up -d --remove-orphans
            docker system prune -f
```

## 🔐 Security Best Practices

### 1. Network Security

```bash
# Firewall rules (ufw)
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 2. Database Security

```sql
-- Create dedicated user with limited permissions
CREATE USER convex_app WITH PASSWORD 'strong_password';
GRANT CONNECT ON DATABASE convex_prod TO convex_app;
GRANT USAGE ON SCHEMA public TO convex_app;
GRANT CREATE ON SCHEMA public TO convex_app;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO convex_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO convex_app;

-- Enable SSL
ALTER SYSTEM SET ssl = on;
```

### 3. Secrets Management

```bash
# Use Docker secrets
echo "your-secret-value" | docker secret create jwt_private_key -

# Or use external service
vault kv put secret/convex jwt_private_key=@private_key.pem
```

## 📈 Performance Optimization

### 1. Database Optimization

```sql
-- Add indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_files_user_folder ON files(userId, folder);
CREATE INDEX idx_appointments_doctor_date ON appointments(doctorId, scheduledAt);

-- Analyze tables
ANALYZE users;
ANALYZE files;
ANALYZE appointments;
```

### 2. Caching Strategy

```yaml
# Redis configuration
redis:
  maxmemory: 2gb
  maxmemory-policy: allkeys-lru
  save: ""  # Disable persistence for cache
```

### 3. CDN Configuration

```javascript
// CloudFlare configuration
const cloudflareConfig = {
  zone: 'your-domain.com',
  routes: [
    {
      pattern: 'api.your-domain.com/*',
      cache: false
    },
    {
      pattern: 'cdn.your-domain.com/*',
      cache: {
        ttl: 86400,
        cacheEverything: true
      }
    }
  ]
};
```

## 🔄 Backup & Recovery

### Automated Backups

```bash
#!/bin/bash
# backup.sh

# Database backup
pg_dump $DATABASE_URL | gzip > /backups/db-$(date +%Y%m%d-%H%M%S).sql.gz

# File storage backup
aws s3 sync s3://convex-storage-prod s3://convex-backup-prod --delete

# Keep last 30 days
find /backups -name "*.sql.gz" -mtime +30 -delete
```

### Recovery Procedure

```bash
# Restore database
gunzip -c /backups/db-20240814-120000.sql.gz | psql $DATABASE_URL

# Restore files
aws s3 sync s3://convex-backup-prod s3://convex-storage-prod
```

## 📝 Post-Deployment

### Health Checks

```bash
# Check all services
curl https://api.your-domain.com/health
curl https://dashboard.your-domain.com/

# Check database
psql $DATABASE_URL -c "SELECT COUNT(*) FROM users;"

# Check logs
docker-compose logs --tail=100
```

### Performance Testing

```bash
# Load testing with k6
k6 run --vus 100 --duration 30s load-test.js

# Stress testing
ab -n 10000 -c 100 https://api.your-domain.com/api/health
```

## Next Steps

- Set up [Troubleshooting](11_troubleshooting.md) procedures
- Review [API Reference](09_api_reference.md) for endpoints
- Configure monitoring dashboards

---

[← Previous: API Reference](09_api_reference.md) | [Back to Index](00_index.md) | [Next: Troubleshooting →](11_troubleshooting.md)