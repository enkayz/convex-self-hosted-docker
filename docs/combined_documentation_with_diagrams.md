# Convex Self-Hosted Backend - Complete Documentation

**Version:** 1.0.0  
**Generated:** August 2024

---

## Important Note on Diagrams

This PDF contains placeholders for Mermaid diagrams. For the best experience with interactive diagrams, please view the online documentation or use the markdown files directly in VS Code with the Mermaid extension.

To view diagrams:
1. **Online**: Upload to GitHub/GitLab (automatic rendering)
2. **VS Code**: Install "Markdown Preview Mermaid Support" extension
3. **Web Tool**: Copy diagram code to https://mermaid.live

---


---

# System Architecture

## Overview

The self-hosted Convex backend is a complete Backend-as-a-Service (BaaS) solution running in Docker containers, providing reactive database, authentication, file storage, and scheduled functions.

## 🏗️ High-Level Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph TB
    subgraph "Client Layer"
        Web[NextJS Application]
        Python[Python Management Scripts]
        API[REST API Clients]
    end
    
    subgraph "Docker Container Layer"
    subgraph "Backend Container"
            Core[Convex Core Engine]
            WS[WebSocket Server]
            HTTP[HTTP API Server]
            Actions[HTTP Actions Server]
        end
        
    subgraph "Dashboard Container"
            UI[Web Dashboard UI]
            Monitor[System Monitor]
        end
    end
    
    subgraph "Data Layer"
        SQLite[" (SQLite Database)"]
        FileStore[" (File Storage)"]
        Logs[" (Audit Logs)"]
    end
    
    Web -->|WebSocket| WS
    Web -->|HTTP| HTTP
    Python -->|Admin API| HTTP
    API -->|REST| Actions
    
    UI -->|Manage| Core
    Monitor -->|Metrics| Core
    
    Core --> SQLite
    Core --> FileStore
    Core --> Logs
    
    style Core fill:#f96,stroke:#333,stroke-width:4px
    style SQLite fill:#9cf,stroke:#333,stroke-width:2px
```

## 🔄 Data Flow Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
sequenceDiagram
    participant C as Client (NextJS)
    participant A as Auth System
    participant B as Backend API
    participant D as Database
    participant S as Scheduler
    participant F as File Storage
    
    C->>A: Login Request
    A->>D: Verify Credentials
    D-->>A: User Data
    A-->>C: JWT Token + Session
    
    C->>B: Authenticated Request
    B->>D: Query/Mutation
    D-->>B: Data Response
    B-->>C: Result
    
    C->>F: Upload File
    F->>D: Store Metadata
    F-->>C: Storage URL
    
    S->>B: Cron Trigger
    B->>D: Execute Job
    D-->>S: Log Result
```

## 🗄️ Database Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
erDiagram
    users ||--o{ authSessions : has
    users ||--o{ authAccounts : has
    users ||--o{ profiles : has
    users ||--o{ doctors : is
    users ||--o{ files : owns
    users ||--o{ messages : sends
    
    authSessions ||--o{ authRefreshTokens : has
    authAccounts ||--o{ authVerifiers : has
    
    doctors ||--o{ files : manages
    
    users {
        id string PK
        email string
        name string
        phone string
        emailVerificationTime number
        isAnonymous boolean
    }
    
    doctors {
        id string PK
        userId string FK
        licenseNumber string
        specialty string
        yearsOfExperience number
        hospitalAffiliation string
    }
    
    files {
        id string PK
        userId string FK
        storageId string
        folder string
        filename string
        mimeType string
        size number
    }
    
    authSessions {
        id string PK
        userId string FK
        expirationTime number
    }
    
    authLogs {
        id string PK
        action string
        userId string FK
        success boolean
        timestamp number
    }
```

## 🔐 Authentication Flow


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
stateDiagram-v2
    [*] --> Anonymous
    Anonymous --> Registration : Sign Up
    Registration --> EmailVerification : Send Code
    EmailVerification --> Authenticated : Verify
    Anonymous --> Login : Sign In
    Login --> Authenticated : Valid Credentials
    Authenticated --> SessionActive : Create Session
    SessionActive --> RefreshToken : Token Expires
    RefreshToken --> SessionActive : Refresh Success
    SessionActive --> [*] : Logout
```

## 📁 File Storage Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph LR
    subgraph "File Upload Process"
        Client[Client]
        GenerateURL[Generate Upload URL]
        Upload[Upload to Storage]
        StoreMeta[Store Metadata]
        Complete[Complete]
    end
    
    Client --> GenerateURL
    GenerateURL --> Upload
    Upload --> StoreMeta
    StoreMeta --> Complete
    
    subgraph "Storage Structure"
        Root[File Storage]
        Root --> Medical[medical-records/]
        Root --> Lab[lab-results/]
        Root --> Prescriptions[prescriptions/]
        Root --> Imaging[imaging/]
        Root --> Insurance[insurance/]
        Root --> Consent[consent-forms/]
        Root --> Reports[reports/]
        Root --> Admin[admin-documents/]
        Root --> Certs[certificates/]
    end
```

## ⏰ Scheduled Functions Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph TB
    subgraph "Cron Jobs"
        Minute[Every Minute - Health Check]
        Five[Every 5 Min - DB Stats]
        Fifteen[Every 15 Min - Cache Cleanup]
        Thirty[Every 30 Min - Session Cleanup]
        Hourly[Every Hour - Backup Check]
        Daily[Daily Jobs - Reports & Maintenance]
    end
    
    subgraph "Scheduled Functions"
        RunAt[scheduler.runAt - Specific Time]
        RunAfter[scheduler.runAfter - After Delay]
    end
    
    subgraph "Execution"
        Queue[Job Queue]
        Executor[Function Executor]
        Logger[Audit Logger]
    end
    
    Minute --> Queue
    Five --> Queue
    Fifteen --> Queue
    Thirty --> Queue
    Hourly --> Queue
    Daily --> Queue
    
    RunAt --> Queue
    RunAfter --> Queue
    
    Queue --> Executor
    Executor --> Logger
    Logger --> |Store| authLogs[" (authLogs)"]
```

## 🔌 API Layer Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph TB
    subgraph "API Endpoints"
        Query[Query API - Read Operations]
        Mutation[Mutation API - Write Operations]
        Action[Action API - Side Effects]
        Internal[Internal API - System Functions]
    end
    
    subgraph "Function Types"
        Public[Public Functions]
        Auth[Authenticated Functions]
        Admin[Admin Functions]
        System[System Functions]
    end
    
    Query --> Public
    Query --> Auth
    Mutation --> Auth
    Mutation --> Admin
    Action --> Auth
    Internal --> System
    
    subgraph "Security"
        JWT[JWT Validation]
        RBAC[Role-Based Access]
        Audit[Audit Logging]
    end
    
    Auth --> JWT
    Admin --> RBAC
    System --> Audit
```

## 🐳 Docker Container Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph LR
    subgraph "Docker Network"
    subgraph "Backend Container"
            BE[Convex Backend - :3210]
            HA[HTTP Actions - :3211]
        end
        
        subgraph "Dashboard Container"
            DA[Dashboard - :6791]
        end
        
        subgraph "Volumes"
            Data[convex_data]
            Logs[logs]
        end
    end
    
    BE --> Data
    BE --> Logs
    DA --> BE
    
    subgraph "Host Network"
        Host[Host Machine]
    end
    
    Host -->|3210| BE
    Host -->|3211| HA
    Host -->|6791| DA
```

## 📊 Component Dependencies


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph TD
    subgraph "Core Components"
        Auth[Authentication]
        DB[Database]
        Storage[File Storage]
        Scheduler[Scheduler]
    end
    
    subgraph "Features"
        Users[User Management]
        Doctors[Doctor Profiles]
        Files[File Management]
        Reports[Reporting]
        Billing[Billing System]
    end
    
    subgraph "Infrastructure"
        Docker[Docker]
        Network[Network]
        Volumes[Volumes]
    end
    
    Users --> Auth
    Users --> DB
    Doctors --> Users
    Doctors --> DB
    Files --> Storage
    Files --> Auth
    Reports --> Scheduler
    Reports --> DB
    Billing --> Scheduler
    Billing --> DB
    
    Auth --> Docker
    DB --> Volumes
    Storage --> Volumes
    Scheduler --> Docker
```

## 🔄 Request Lifecycle


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
sequenceDiagram
    participant Client
    participant Load Balancer
    participant Convex Backend
    participant Auth Middleware
    participant Function Handler
    participant Database
    participant Response
    
    Client->>Load Balancer: HTTP Request
    Load Balancer->>Convex Backend: Route Request
    Convex Backend->>Auth Middleware: Validate Token
    Auth Middleware->>Function Handler: Execute Function
    Function Handler->>Database: Query/Mutation
    Database-->>Function Handler: Result
    Function Handler-->>Response: Format Response
    Response-->>Client: JSON Response
```

## 🚀 Deployment Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph TB
    subgraph "Development"
        DevDocker[Docker Desktop]
        DevDB[SQLite]
        DevFiles[Local Storage]
    end
    
    subgraph "Production"
        ProdDocker[Docker Swarm/K8s]
        ProdDB[PostgreSQL/MySQL]
        ProdFiles[S3/Cloud Storage]
        ProdLB[Load Balancer]
        ProdCache[Redis Cache]
    end
    
    subgraph "Monitoring"
        Logs[Log Aggregation]
        Metrics[Metrics Collection]
        Alerts[Alert System]
    end
    
    DevDocker -->|Deploy| ProdDocker
    DevDB -->|Migrate| ProdDB
    DevFiles -->|Sync| ProdFiles
    
    ProdDocker --> Logs
    ProdDocker --> Metrics
    Metrics --> Alerts
```

## 📈 Performance Characteristics

| Component | Capacity | Latency | Throughput |
|-----------|----------|---------|------------|
| WebSocket Connections | 10,000 concurrent | <100ms | 1000 msg/sec |
| Database Queries | 10,000 concurrent reads | <10ms | 5000 qps |
| File Storage | Unlimited | <500ms | 100 MB/s |
| Scheduled Functions | 1000 pending | N/A | 100/min |
| API Requests | 5000 concurrent | <50ms | 2000 rps |

## 🔒 Security Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph TB
    subgraph "Security Layers"
        Network[Network Security - HTTPS/TLS]
        Auth[Authentication - JWT/PKCS8]
        Author[Authorization - RBAC]
        Audit[Audit - Logging]
        Data[Data Security - Encryption]
    end
    
    Request[Incoming Request]
    Request --> Network
    Network --> Auth
    Auth --> Author
    Author --> Data
    Data --> Audit
    
    Audit --> Logs[" (Security Logs)"]
```

## 🔄 Backup and Recovery


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph LR
    subgraph "Backup Strategy"
        Live[Live System]
        Snapshot[Snapshots - Every Hour]
        Daily[Daily Backup - Midnight]
        Weekly[Weekly Backup - Sunday]
        Offsite[Offsite Storage - Cloud]
    end
    
    Live --> Snapshot
    Snapshot --> Daily
    Daily --> Weekly
    Weekly --> Offsite
    
    subgraph "Recovery"
        Restore[Restore Process]
        Verify[Verification]
        Switch[Switchover]
    end
    
    Offsite --> Restore
    Restore --> Verify
    Verify --> Switch
```

## Key Architectural Decisions

1. **SQLite Default**: Simple, fast, sufficient for most use cases
2. **Docker Compose**: Easy local development and deployment
3. **JWT Authentication**: Stateless, scalable authentication
4. **File Storage Integration**: Direct blob storage with metadata
5. **Scheduled Functions**: Built-in scheduling without external dependencies
6. **Reactive Database**: Real-time updates via WebSocket
7. **TypeScript Functions**: Type-safe backend development

## Next Steps

- Review the [Docker Setup Guide](02_docker_setup.md) for installation
- Explore the [Database Schema](08_database_schema.md) for data models
- Check the [API Reference](09_api_reference.md) for available functions

---

[← Back to Index](00_index.md) | [Next: Docker Setup →](02_docker_setup.md)
---

# Docker Setup Guide

## Prerequisites

Before setting up the Convex backend with Docker, ensure you have:

- Docker Desktop installed (version 20.10+)
- Docker Compose (usually included with Docker Desktop)
- At least 4GB of available RAM
- 10GB of free disk space
- macOS, Linux, or Windows with WSL2

## 📦 Installation Steps

### 1. Install Docker Desktop

#### macOS
```bash
# Using Homebrew
brew install --cask docker

# Or download from Docker website
# https://www.docker.com/products/docker-desktop/
```

#### Linux
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add user to docker group
sudo usermod -aG docker $USER
```

#### Windows
- Enable WSL2
- Download Docker Desktop from docker.com
- Enable WSL2 backend in Docker settings

### 2. Verify Installation
```bash
docker --version
# Docker version 24.0.x, build xxxxx

docker compose version
# Docker Compose version v2.20.x
```

## 🚀 Convex Backend Setup

### 1. Project Structure
```bash
mkdir dudoxx-convex-docker
cd dudoxx-convex-docker
```

### 2. Create Docker Compose Configuration

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  backend:
    image: ghcr.io/get-convex/convex-backend:latest
    restart: unless-stopped
    ports:
      - "${PORT:-3210}:3210"          # Main API
      - "${SITE_PROXY_PORT:-3211}:3211" # HTTP Actions
    environment:
      - HOSTNAME=${HOSTNAME:-127.0.0.1}
      - STORAGE=${STORAGE:-./convex_data}
      - JWT_PRIVATE_KEY=${JWT_PRIVATE_KEY}
      - JWKS=${JWKS}
    volumes:
      - ${STORAGE:-./convex_data}:/convex/data
      - ./logs:/var/log/convex
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3210/version"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  dashboard:
    image: ghcr.io/get-convex/convex-dashboard:latest
    restart: unless-stopped
    ports:
      - "${DASHBOARD_PORT:-6791}:6791"
    environment:
      - HOSTNAME=${DASHBOARD_HOSTNAME:-0.0.0.0}
      - BACKEND_URL=http://backend:3210
    depends_on:
      backend:
        condition: service_healthy
```

### 3. Environment Configuration

Create `.env` file:
```bash
# Core Configuration
HOSTNAME=127.0.0.1
PORT=3210
SITE_PROXY_PORT=3211
STORAGE=./convex_data

# Dashboard
DASHBOARD_HOSTNAME=0.0.0.0
DASHBOARD_PORT=6791

# Admin Key (will be generated)
ADMIN_KEY=

# JWT Configuration (for auth)
JWT_PRIVATE_KEY=
JWKS=
```

## 🔑 Admin Key Generation

### 1. Start Backend Container
```bash
docker compose up -d backend
```

### 2. Wait for Health Check
```bash
# Check container status
docker compose ps

# Should show:
# NAME                STATUS              PORTS
# convex-backend      Up (healthy)        0.0.0.0:3210->3210/tcp
```

### 3. Generate Admin Key

Create `generate_admin_key.sh`:
```bash
#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Generating Convex Admin Key...${NC}"

# Check if backend is running
if ! docker compose ps backend | grep -q "Up"; then
    echo -e "${RED}Error: Backend container is not running${NC}"
    echo "Run: docker compose up -d backend"
    exit 1
fi

# Wait for backend to be healthy
echo "Waiting for backend to be healthy..."
while ! docker compose exec backend curl -s http://localhost:3210/version > /dev/null 2>&1; do
    echo -n "."
    sleep 2
done
echo ""

# Get credentials and generate key
echo "Retrieving instance credentials..."
INSTANCE_NAME=$(docker compose exec backend bash -c 'source ./read_credentials.sh && echo $INSTANCE_NAME' | tr -d '\r\n')
INSTANCE_SECRET=$(docker compose exec backend bash -c 'source ./read_credentials.sh && echo $INSTANCE_SECRET' | tr -d '\r\n')

if [ -z "$INSTANCE_NAME" ] || [ -z "$INSTANCE_SECRET" ]; then
    echo -e "${RED}Error: Could not retrieve instance credentials${NC}"
    exit 1
fi

echo "Generating admin key..."
ADMIN_KEY=$(docker compose exec backend bash -c "source ./read_credentials.sh && ./generate_key \"$INSTANCE_NAME\" \"$INSTANCE_SECRET\"" | tr -d '\r\n')

if [ -z "$ADMIN_KEY" ]; then
    echo -e "${RED}Error: Failed to generate admin key${NC}"
    exit 1
fi

# Update .env file
if grep -q "^ADMIN_KEY=" .env; then
    sed -i.bak "s/^ADMIN_KEY=.*/ADMIN_KEY=$ADMIN_KEY/" .env
else
    echo "ADMIN_KEY=$ADMIN_KEY" >> .env
fi

echo -e "${GREEN}✅ Admin key generated and saved to .env${NC}"
echo -e "${GREEN}Admin Key: $ADMIN_KEY${NC}"
```

Make it executable and run:
```bash
chmod +x generate_admin_key.sh
./generate_admin_key.sh
```

## 🎯 Starting the Full Stack

### 1. Create Start Script

Create `start.sh`:
```bash
#!/bin/bash

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Starting Convex Backend Stack...${NC}"

# Create necessary directories
mkdir -p convex_data logs

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
fi

# Start services
echo "Starting backend service..."
docker compose up -d backend

# Wait for backend to be healthy
echo "Waiting for backend to be healthy..."
max_attempts=30
attempt=0

while [ $attempt -lt $max_attempts ]; do
    if docker compose exec backend curl -s http://localhost:3210/version > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Backend is healthy${NC}"
        break
    fi
    echo -n "."
    sleep 2
    attempt=$((attempt + 1))
done

if [ $attempt -eq $max_attempts ]; then
    echo "Backend failed to become healthy"
    exit 1
fi

# Generate admin key if not present
if ! grep -q "^ADMIN_KEY=." .env; then
    echo "Generating admin key..."
    ./generate_admin_key.sh
fi

# Start dashboard
echo "Starting dashboard..."
docker compose up -d dashboard

# Wait for dashboard
sleep 5

# Display status
docker compose ps

echo -e "${GREEN}✅ Convex stack is running!${NC}"
echo ""
echo "Access points:"
echo "  Backend API: http://127.0.0.1:3210"
echo "  Dashboard: http://localhost:6791"
echo "  HTTP Actions: http://127.0.0.1:3211"
echo ""
echo "To stop: ./stop.sh"
echo "To view logs: docker compose logs -f"
```

### 2. Create Stop Script

Create `stop.sh`:
```bash
#!/bin/bash

echo "Stopping Convex Backend Stack..."

# Stop containers
docker compose down

echo "✅ Convex stack stopped"
echo ""
echo "Data is preserved in ./convex_data"
echo "To completely remove data: docker compose down -v"
```

### 3. Make Scripts Executable
```bash
chmod +x start.sh stop.sh
```

## 🔄 Docker Commands

### Start Services
```bash
# Start all services
./start.sh

# Or manually
docker compose up -d

# Start specific service
docker compose up -d backend
```

### Stop Services
```bash
# Stop all services
./stop.sh

# Or manually
docker compose down

# Stop and remove volumes (DATA LOSS)
docker compose down -v
```

### View Logs
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f dashboard

# Last 100 lines
docker compose logs --tail 100 backend
```

### Service Management
```bash
# Check status
docker compose ps

# Restart service
docker compose restart backend

# Execute command in container
docker compose exec backend bash

# View resource usage
docker stats
```

## 🔧 Configuration Options

### Database Configuration

#### SQLite (Default)
```yaml
environment:
  - STORAGE=./convex_data
```

#### PostgreSQL
```yaml
environment:
  - DATABASE_URL=postgresql://user:pass@postgres:5432/convex
```

#### MySQL
```yaml
environment:
  - DATABASE_URL=mysql://user:pass@mysql:3306/convex
```

### Network Configuration
```yaml
# Custom network
networks:
  convex-net:
    driver: bridge

services:
  backend:
    networks:
      - convex-net
```

### Resource Limits
```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          cpus: '1.0'
          memory: 2G
```

## 📊 Health Monitoring

### Health Check Endpoint
```bash
# Check backend health
curl http://127.0.0.1:3210/version

# Check admin key
curl "http://127.0.0.1:3210/api/check_admin_key?adminKey=YOUR_ADMIN_KEY"
```

### Docker Health Status
```bash
# View health status
docker compose ps

# Detailed health info
docker inspect convex-backend | jq '.[0].State.Health'
```

## 🐞 Troubleshooting

### Container Won't Start
```bash
# Check logs
docker compose logs backend

# Check port availability
lsof -i :3210
netstat -an | grep 3210
```

### Admin Key Issues
```bash
# Regenerate admin key
docker compose exec backend bash
source ./read_credentials.sh
./generate_key "$INSTANCE_NAME" "$INSTANCE_SECRET"
```

### Permission Issues
```bash
# Fix volume permissions
sudo chown -R $USER:$USER convex_data
chmod -R 755 convex_data
```

### Reset Everything
```bash
# Stop and remove everything
docker compose down -v
rm -rf convex_data logs
./start.sh
```

## 🔒 Security Best Practices

1. **Use HTTPS in Production**
   ```yaml
   # Add reverse proxy with SSL
   nginx:
     image: nginx
     volumes:
       - ./nginx.conf:/etc/nginx/nginx.conf
       - ./certs:/etc/nginx/certs
   ```

2. **Restrict Network Access**
   ```yaml
   ports:
     - "127.0.0.1:3210:3210"  # Local only
   ```

3. **Regular Backups**
   ```bash
   # Backup data
   docker compose exec backend sqlite3 /convex/data/db.sqlite3 ".backup /tmp/backup.db"
   docker cp convex-backend:/tmp/backup.db ./backups/
   ```

4. **Update Regularly**
   ```bash
   docker compose pull
   docker compose up -d
   ```

## 🚀 Production Deployment

### Docker Swarm
```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml convex
```

### Kubernetes
```yaml
# Create deployment and service manifests
# Use Helm chart for easier management
```

### Cloud Providers
- AWS ECS/Fargate
- Google Cloud Run
- Azure Container Instances
- DigitalOcean App Platform

## Next Steps

- Configure [Authentication System](03_authentication.md)
- Set up [File Storage](04_file_storage.md)
- Review [Python Management](06_python_management.md)

---

[← Back to Index](00_index.md) | [Next: Authentication →](03_authentication.md)
---

# Authentication System

## Overview

The Convex authentication system provides secure, flexible authentication with JWT-based tokens, multiple auth providers, and complete session management.

## 🔐 Authentication Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph TB
    subgraph "Auth Providers"
        Password[Password Auth]
        Anonymous[Anonymous Auth]
        Custom[Custom JWT]
        OAuth[OAuth Providers]
    end
    
    subgraph "Auth Flow"
        Login[Login/Signup]
        Verify[Verification]
        Session[Session Creation]
        Token[Token Management]
    end
    
    subgraph "Security"
        JWT[JWT Tokens]
        PKCS8[PKCS8 Keys]
        Refresh[Refresh Tokens]
        Audit[Audit Logging]
    end
    
    Password --> Login
    Anonymous --> Login
    Custom --> Login
    OAuth --> Login
    
    Login --> Verify
    Verify --> Session
    Session --> Token
    
    Token --> JWT
    JWT --> PKCS8
    Token --> Refresh
    Session --> Audit
```

## 🔑 JWT Configuration

### Generate PKCS8 Keys

```bash
cd auth-setup
npm install
node generateKeys.mjs
```

This generates:
- `private_key.pem` - RSA private key in PKCS8 format
- `public_key.pem` - RSA public key
- `jwks.json` - JSON Web Key Set

### Configure Environment

```bash
# In .env file
JWT_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----
MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC6f...
-----END PRIVATE KEY-----"

JWKS='{
  "keys": [{
    "kty": "RSA",
    "use": "sig",
    "alg": "RS256",
    "n": "...",
    "e": "AQAB",
    "kid": "..."
  }]
}'
```

## 📋 Database Schema


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
erDiagram
    users ||--o{ authSessions : has
    users ||--o{ authAccounts : has
    authSessions ||--o{ authRefreshTokens : has
    authAccounts ||--o{ authVerifiers : has
    authAccounts ||--o{ authVerificationCodes : has
    
    users {
        id string PK
        email string UK
        name string
        phone string
        emailVerificationTime number
        phoneVerificationTime number
        isAnonymous boolean
    }
    
    authSessions {
        id string PK
        userId string FK
        expirationTime number
    }
    
    authRefreshTokens {
        id string PK
        sessionId string FK
        expirationTime number
    }
    
    authAccounts {
        id string PK
        userId string FK
        provider string
        providerAccountId string
        emailVerified boolean
        phoneVerified boolean
    }
    
    authVerifiers {
        id string PK
        sessionId string FK
        identifier string
    }
    
    authVerificationCodes {
        id string PK
        accountId string FK
        code string
        expirationTime number
        emailToVerify string
        phoneToVerify string
    }
    
    authLogs {
        id string PK
        action string
        userId string FK
        sessionId string
        ipAddress string
        userAgent string
        success boolean
        error string
        timestamp number
    }
```

## 🔄 Authentication Flow

### 1. Password Authentication


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant Auth
    participant DB
    participant Email
    
    User->>Client: Enter credentials
    Client->>Auth: signIn(email, password)
    Auth->>DB: Verify credentials
    DB-->>Auth: User data
    Auth->>DB: Create session
    Auth->>DB: Generate tokens
    Auth->>Email: Send verification (if needed)
    Auth-->>Client: Session + Tokens
    Client-->>User: Logged in
```

### 2. Anonymous Authentication

```typescript
// sample-app/convex/auth.ts
export const signInAnonymously = authActionFactory(
  signInProvider.anonymous
);

// Client usage
const { signIn } = useAuthActions();
await signIn("anonymous");
```

### 3. Custom JWT Authentication

```typescript
// Generate custom JWT
const jwt = require('jsonwebtoken');
const privateKey = process.env.JWT_PRIVATE_KEY;

const token = jwt.sign(
  { 
    sub: userId,
    email: userEmail,
    iat: Math.floor(Date.now() / 1000),
    exp: Math.floor(Date.now() / 1000) + (60 * 60) // 1 hour
  },
  privateKey,
  { algorithm: 'RS256' }
);

// Use in client
await signIn("custom", { token });
```

## 🛡️ Auth Configuration

### auth.config.js

```javascript
// sample-app/convex/auth.config.js
export default {
  providers: [
    // Password provider
    {
      domain: process.env.CONVEX_SITE_URL,
      applicationID: "convex",
      type: "password",
    },
    
    // Anonymous provider
    {
      type: "anonymous",
    },
    
    // Custom JWT provider
    {
      domain: process.env.AUTH0_DOMAIN,
      applicationID: process.env.AUTH0_CLIENT_ID,
      type: "custom",
      JWKS: process.env.JWKS,
    },
  ],
  
  // Session configuration
  sessionConfig: {
    totalDurationMs: 1000 * 60 * 60 * 24 * 30, // 30 days
    inactiveDurationMs: 1000 * 60 * 60 * 24 * 7, // 7 days
  },
  
  // Email configuration
  email: {
    provider: "resend",
    apiKey: process.env.RESEND_API_KEY,
    from: "noreply@example.com",
  },
  
  // Callbacks
  callbacks: {
    async signIn({ user, account, profile }) {
      // Custom logic on sign in
      return true;
    },
    
    async redirect({ url, baseUrl }) {
      return url.startsWith(baseUrl) ? url : baseUrl;
    },
  },
};
```

## 📝 Authentication Functions

### Core Auth Functions

```typescript
// convex/auth.ts

// Sign up with password
export const signUp = mutation({
  args: {
    email: v.string(),
    password: v.string(),
    name: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    // Create user account
    const userId = await createUser(ctx, args);
    
    // Send verification email
    await sendVerificationEmail(ctx, args.email);
    
    // Create session
    return await createSession(ctx, userId);
  },
});

// Sign in
export const signIn = mutation({
  args: {
    email: v.string(),
    password: v.string(),
  },
  handler: async (ctx, args) => {
    // Verify credentials
    const user = await verifyCredentials(ctx, args);
    
    // Create session
    return await createSession(ctx, user._id);
  },
});

// Get current user
export const getCurrentUser = query({
  handler: async (ctx) => {
    const userId = await getUserId(ctx);
    if (!userId) return null;
    
    return await ctx.db.get(userId);
  },
});

// Sign out
export const signOut = mutation({
  handler: async (ctx) => {
    const sessionId = await getSessionId(ctx);
    if (!sessionId) return;
    
    // Delete session and tokens
    await ctx.db.delete(sessionId);
    
    // Log the action
    await logAuthAction(ctx, "signOut", { success: true });
  },
});
```

### Verification Functions

```typescript
// Email verification
export const verifyEmail = mutation({
  args: {
    code: v.string(),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    // Verify code
    const valid = await verifyCode(ctx, userId, args.code);
    if (!valid) throw new Error("Invalid code");
    
    // Update user
    await ctx.db.patch(userId, {
      emailVerificationTime: Date.now(),
    });
    
    return { success: true };
  },
});

// Phone verification
export const verifyPhone = mutation({
  args: {
    code: v.string(),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    // Verify code
    const valid = await verifyCode(ctx, userId, args.code);
    if (!valid) throw new Error("Invalid code");
    
    // Update user
    await ctx.db.patch(userId, {
      phoneVerificationTime: Date.now(),
    });
    
    return { success: true };
  },
});
```

## 🔄 Session Management

### Session Lifecycle


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
stateDiagram-v2
    [*] --> Created: User logs in
    Created --> Active: Verification complete
    Active --> Refreshing: Token expires
    Refreshing --> Active: Token refreshed
    Active --> Expired: Inactive timeout
    Active --> Revoked: User logs out
    Expired --> [*]
    Revoked --> [*]
```

### Session Functions

```typescript
// Create session
async function createSession(ctx, userId) {
  const sessionId = await ctx.db.insert("authSessions", {
    userId,
    expirationTime: Date.now() + SESSION_DURATION,
  });
  
  // Create refresh token
  const refreshToken = await ctx.db.insert("authRefreshTokens", {
    sessionId,
    expirationTime: Date.now() + REFRESH_TOKEN_DURATION,
  });
  
  // Generate JWT
  const jwt = await generateJWT(userId, sessionId);
  
  return { sessionId, jwt, refreshToken };
}

// Refresh session
export const refreshSession = mutation({
  args: {
    refreshToken: v.string(),
  },
  handler: async (ctx, args) => {
    // Verify refresh token
    const token = await verifyRefreshToken(ctx, args.refreshToken);
    if (!token) throw new Error("Invalid refresh token");
    
    // Generate new tokens
    const jwt = await generateJWT(token.userId, token.sessionId);
    const newRefreshToken = await createRefreshToken(ctx, token.sessionId);
    
    // Delete old refresh token
    await ctx.db.delete(token._id);
    
    return { jwt, refreshToken: newRefreshToken };
  },
});
```

## 🔒 Security Features

### 1. Password Security
```typescript
// Password hashing with bcrypt
import bcrypt from 'bcryptjs';

async function hashPassword(password: string): Promise<string> {
  return await bcrypt.hash(password, 10);
}

async function verifyPassword(password: string, hash: string): Promise<boolean> {
  return await bcrypt.compare(password, hash);
}
```

### 2. Rate Limiting
```typescript
// Rate limit auth attempts
const rateLimiter = new Map();

function checkRateLimit(identifier: string): boolean {
  const attempts = rateLimiter.get(identifier) || 0;
  if (attempts >= 5) return false;
  
  rateLimiter.set(identifier, attempts + 1);
  setTimeout(() => rateLimiter.delete(identifier), 60000); // Reset after 1 minute
  
  return true;
}
```

### 3. Audit Logging
```typescript
// Log all auth actions
async function logAuthAction(ctx, action, details) {
  await ctx.db.insert("authLogs", {
    action,
    userId: details.userId,
    sessionId: details.sessionId,
    ipAddress: details.ipAddress,
    userAgent: details.userAgent,
    success: details.success,
    error: details.error,
    timestamp: Date.now(),
  });
}
```

## 🐍 Python Integration

### Using Auth with Python

```python
# python-management/auth_example.py
from convex_manager import ConvexManager
import jwt
import time
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

manager = ConvexManager()

# Generate custom JWT
def generate_custom_jwt(user_id, email):
    # Load private key
    with open('auth-setup/private_key.pem', 'rb') as f:
        private_key = serialization.load_pem_private_key(
            f.read(),
            password=None,
            backend=default_backend()
        )
    
    # Create JWT payload
    payload = {
        'sub': user_id,
        'email': email,
        'iat': int(time.time()),
        'exp': int(time.time()) + 3600  # 1 hour
    }
    
    # Sign token
    token = jwt.encode(
        payload,
        private_key,
        algorithm='RS256'
    )
    
    return token

# Create user with Python
def create_user(email, password, name=None):
    result = manager.mutation("auth:signUp", {
        "email": email,
        "password": password,
        "name": name
    })
    return result

# Sign in user
def sign_in(email, password):
    result = manager.mutation("auth:signIn", {
        "email": email,
        "password": password
    })
    return result

# Get current sessions
def get_active_sessions():
    result = manager.query("auth:getActiveSessions", {})
    return result
```

## 🎯 Best Practices

### 1. Secure Configuration
- Always use HTTPS in production
- Store JWT keys securely
- Rotate keys regularly
- Use strong passwords

### 2. Session Management
- Set appropriate expiration times
- Implement refresh token rotation
- Clear sessions on logout
- Monitor for suspicious activity

### 3. Error Handling
- Don't leak user existence
- Use generic error messages
- Log security events
- Implement account lockout

### 4. Data Protection
- Hash passwords with bcrypt
- Encrypt sensitive data
- Use secure random generators
- Implement CSRF protection

## 🔧 Troubleshooting

### Common Issues

1. **JWT Verification Failed**
   ```bash
   # Regenerate keys
   cd auth-setup
   node generateKeys.mjs
   # Update .env with new keys
   ```

2. **Session Expired**
   ```typescript
   // Implement auto-refresh
   if (isTokenExpired(jwt)) {
     const newTokens = await refreshSession(refreshToken);
     saveTokens(newTokens);
   }
   ```

3. **Rate Limit Exceeded**
   ```typescript
   // Wait before retry
   setTimeout(() => {
     signIn(email, password);
   }, 60000);
   ```

## 📊 Monitoring Auth

### Dashboard Views
- Active Sessions: http://localhost:6791/data?table=authSessions
- User Accounts: http://localhost:6791/data?table=users
- Auth Logs: http://localhost:6791/data?table=authLogs
- Failed Attempts: http://localhost:6791/data?table=authLogs&filter=success:false

### Metrics to Track
- Login success rate
- Average session duration
- Failed login attempts
- Verification completion rate
- Token refresh frequency

## Next Steps

- Configure [File Storage](04_file_storage.md) with auth
- Set up [Scheduled Functions](05_scheduled_functions.md) for session cleanup
- Review [API Reference](09_api_reference.md) for auth endpoints

---

[← Previous: Docker Setup](02_docker_setup.md) | [Back to Index](00_index.md) | [Next: File Storage →](04_file_storage.md)
---

# File Storage System

## Overview

Convex File Storage provides secure, organized file management with blob storage, metadata tracking, and folder organization. The system handles various file types with automatic MIME type detection and supports large file uploads.

## 📁 Storage Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph TB
    subgraph "Upload Flow"
        Client[Client Upload]
        Generate[Generate Upload URL]
        Upload[Direct Upload]
        Store[Store Metadata]
        Complete[Upload Complete]
    end
    
    subgraph "Storage Structure"
        Blob[Blob Storage]
        Meta[Metadata DB]
        Folders[Folder System]
    end
    
    subgraph "File Categories"
        Medical[Medical Records]
        Lab[Lab Results]
        Prescriptions[Prescriptions]
        Imaging[Imaging/X-rays]
        Insurance[Insurance Docs]
        Consent[Consent Forms]
        Reports[Reports]
        Admin[Admin Documents]
        Certs[Certificates]
    end
    
    Client --> Generate
    Generate --> Upload
    Upload --> Blob
    Upload --> Store
    Store --> Meta
    Store --> Folders
    Complete --> Client
    
    Folders --> Medical
    Folders --> Lab
    Folders --> Prescriptions
    Folders --> Imaging
    Folders --> Insurance
    Folders --> Consent
    Folders --> Reports
    Folders --> Admin
    Folders --> Certs
```

## 🗂️ Folder Structure

### Organized Categories

```
/file-storage/
├── medical-records/      # Patient medical history
├── lab-results/         # Laboratory test results
├── prescriptions/       # Medication prescriptions
├── imaging/            # X-rays, MRIs, CT scans
├── insurance/          # Insurance documents
├── consent-forms/      # Patient consent forms
├── reports/            # Medical reports
├── admin-documents/    # Administrative files
└── certificates/       # Medical certificates
```

### Database Schema


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
erDiagram
    users ||--o{ files : owns
    files ||--o{ fileVersions : has
    files ||--o{ fileTags : has
    
    files {
        id string PK
        storageId string UK
        userId string FK
        folder string
        filename string
        originalName string
        mimeType string
        size number
        uploadedAt number
        lastModified number
        description string
        isPublic boolean
        metadata object
    }
    
    fileVersions {
        id string PK
        fileId string FK
        storageId string
        version number
        uploadedAt number
        uploadedBy string
        changeLog string
    }
    
    fileTags {
        id string PK
        fileId string FK
        tag string
        addedAt number
        addedBy string
    }
    
    fileShares {
        id string PK
        fileId string FK
        sharedWith string
        permission string
        expiresAt number
    }
```

## 📤 File Upload Implementation

### Upload Function

```typescript
// convex/files.ts
import { mutation, query } from "./_generated/server";
import { v } from "convex/values";

// Generate upload URL
export const generateUploadUrl = mutation({
  handler: async (ctx) => {
    // Check authentication
    const userId = await getUserId(ctx);
    if (!userId) throw new Error("Not authenticated");
    
    // Generate secure upload URL
    return await ctx.storage.generateUploadUrl();
  },
});

// Store file metadata
export const storeFile = mutation({
  args: {
    storageId: v.string(),
    folder: v.string(),
    filename: v.string(),
    mimeType: v.string(),
    size: v.number(),
    description: v.optional(v.string()),
    tags: v.optional(v.array(v.string())),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    if (!userId) throw new Error("Not authenticated");
    
    // Validate folder
    const validFolders = [
      "medical-records",
      "lab-results",
      "prescriptions",
      "imaging",
      "insurance",
      "consent-forms",
      "reports",
      "admin-documents",
      "certificates",
    ];
    
    if (!validFolders.includes(args.folder)) {
      throw new Error("Invalid folder");
    }
    
    // Store file metadata
    const fileId = await ctx.db.insert("files", {
      storageId: args.storageId,
      userId,
      folder: args.folder,
      filename: args.filename,
      originalName: args.filename,
      mimeType: args.mimeType,
      size: args.size,
      description: args.description,
      uploadedAt: Date.now(),
      lastModified: Date.now(),
      isPublic: false,
      metadata: {},
    });
    
    // Add tags if provided
    if (args.tags) {
      for (const tag of args.tags) {
        await ctx.db.insert("fileTags", {
          fileId,
          tag,
          addedAt: Date.now(),
          addedBy: userId,
        });
      }
    }
    
    return fileId;
  },
});
```

### Client Upload Component

```typescript
// components/FileUpload.tsx
import { useMutation } from "convex/react";
import { api } from "@/convex/_generated/api";

export function FileUpload({ folder }: { folder: string }) {
  const generateUploadUrl = useMutation(api.files.generateUploadUrl);
  const storeFile = useMutation(api.files.storeFile);
  
  const handleUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    
    try {
      // Step 1: Get upload URL
      const uploadUrl = await generateUploadUrl();
      
      // Step 2: Upload file to storage
      const response = await fetch(uploadUrl, {
        method: "POST",
        headers: { "Content-Type": file.type },
        body: file,
      });
      
      const { storageId } = await response.json();
      
      // Step 3: Store metadata
      await storeFile({
        storageId,
        folder,
        filename: file.name,
        mimeType: file.type,
        size: file.size,
      });
      
      console.log("File uploaded successfully");
    } catch (error) {
      console.error("Upload failed:", error);
    }
  };
  
  return (
    <input
      type="file"
      onChange={handleUpload}
      accept=".pdf,.md,.txt,.jpg,.png"
    />
  );
}
```

## 📥 File Retrieval

### Query Functions

```typescript
// Get files by folder
export const getFilesByFolder = query({
  args: {
    folder: v.string(),
    limit: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    if (!userId) return [];
    
    const files = await ctx.db
      .query("files")
      .withIndex("by_user_folder", (q) =>
        q.eq("userId", userId).eq("folder", args.folder)
      )
      .take(args.limit || 50);
    
    // Get storage URLs
    return await Promise.all(
      files.map(async (file) => ({
        ...file,
        url: await ctx.storage.getUrl(file.storageId),
      }))
    );
  },
});

// Get file by ID
export const getFile = query({
  args: {
    fileId: v.id("files"),
  },
  handler: async (ctx, args) => {
    const file = await ctx.db.get(args.fileId);
    if (!file) return null;
    
    // Check permissions
    const userId = await getUserId(ctx);
    if (file.userId !== userId && !file.isPublic) {
      throw new Error("Access denied");
    }
    
    return {
      ...file,
      url: await ctx.storage.getUrl(file.storageId),
    };
  },
});

// Search files
export const searchFiles = query({
  args: {
    query: v.string(),
    folder: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    if (!userId) return [];
    
    let filesQuery = ctx.db
      .query("files")
      .withIndex("by_user", (q) => q.eq("userId", userId));
    
    const files = await filesQuery.collect();
    
    // Filter by search query
    return files.filter((file) => {
      const matchesQuery = 
        file.filename.toLowerCase().includes(args.query.toLowerCase()) ||
        file.description?.toLowerCase().includes(args.query.toLowerCase());
      
      const matchesFolder = !args.folder || file.folder === args.folder;
      
      return matchesQuery && matchesFolder;
    });
  },
});
```

## 🐍 Python File Management

### Upload Files with Python

```python
# python-management/upload_100_files.py
import base64
import io
from pathlib import Path
from convex_manager import ConvexManager
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import markdown2
from faker import Faker

fake = Faker()
manager = ConvexManager()

def create_pdf_content(title, content):
    """Generate PDF file content"""
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    
    # Add content
    pdf.setTitle(title)
    pdf.drawString(100, 750, title)
    
    # Add paragraphs
    y = 700
    for line in content.split('\n'):
        if y < 100:
            pdf.showPage()
            y = 750
        pdf.drawString(100, y, line[:80])
        y -= 20
    
    pdf.save()
    buffer.seek(0)
    return buffer.read()

def create_markdown_content(title, sections):
    """Generate markdown file content"""
    content = f"# {title}\n\n"
    for section in sections:
        content += f"## {section['title']}\n\n"
        content += f"{section['content']}\n\n"
    return content.encode('utf-8')

def upload_medical_files(count=100):
    """Upload sample medical files"""
    
    folders = [
        "medical-records",
        "lab-results",
        "prescriptions",
        "imaging",
        "insurance",
        "consent-forms",
        "reports",
        "admin-documents",
        "certificates"
    ]
    
    files_created = []
    
    for i in range(count):
        # Determine file type and folder
        folder = folders["i % len (folders)"]
        is_pdf = i % 2 == 0
        
        # Generate content based on folder
        if folder == "medical-records":
            title = f"Medical Record - {fake.name()}"
            content = f"Patient: {fake.name()}\nDate: {fake.date()}\n"
            content += f"Diagnosis: {fake.sentence()}\n"
            content += f"Treatment: {fake.paragraph()}"
        elif folder == "lab-results":
            title = f"Lab Result - {fake.uuid4()[:8]}"
            content = f"Test: {fake.word()}\nResult: {fake.random_number()}\n"
            content += f"Reference Range: {fake.random_int(0, 100)}-{fake.random_int(100, 200)}"
        elif folder == "prescriptions":
            title = f"Prescription - {fake.date()}"
            content = f"Medication: {fake.word()}\nDosage: {fake.random_int(1, 500)}mg\n"
            content += f"Instructions: {fake.sentence()}"
        else:
            title = f"{folder.replace('-', ' ').title()} - {fake.uuid4()[:8]}"
            content = fake.paragraph()
        
        # Create file content
        if is_pdf:
            file_content = create_pdf_content(title, content)
            filename = f"{title.replace(' ', '_')}.pdf"
            mime_type = "application/pdf"
        else:
            sections = [
                {"title": "Overview", "content": fake.paragraph()},
                {"title": "Details", "content": fake.paragraph()},
                {"title": "Notes", "content": fake.sentence()}
            ]
            file_content = create_markdown_content(title, sections)
            filename = f"{title.replace(' ', '_')}.md"
            mime_type = "text/markdown"
        
        # Encode content
        encoded_content = base64.b64encode(file_content).decode('utf-8')
        
        # Generate upload URL
        upload_url_result = manager.mutation("files:generateUploadUrl", {})
        upload_url = upload_url_result["url"]
        
        # Upload file
        storage_id = manager.upload_file(upload_url, file_content, mime_type)
        
        # Store metadata
        file_id = manager.mutation("files:storeFile", {
            "storageId": storage_id,
            "folder": folder,
            "filename": filename,
            "mimeType": mime_type,
            "size": len(file_content),
            "description": f"Auto-generated {folder} file",
            "tags": [folder, "sample", "auto-generated"]
        })
        
        files_created.append({
            "id": file_id,
            "filename": filename,
            "folder": folder,
            "size": len(file_content)
        })
        
        print(f"✅ Uploaded {i+1}/{count}: {filename} to {folder}")
    
    return files_created

# Run upload
if __name__ == "__main__":
    files = upload_medical_files(100)
    print(f"\n✅ Successfully uploaded {len(files)} files!")
```

## 📊 File Storage Statistics

### Current Storage Metrics

| Metric | Count |
|--------|-------|
| Total Files | 424 |
| Total Storage | 547 MB |
| File Types | MD, PDF |
| Folders | 9 |
| Average File Size | 1.3 MB |

### Storage by Folder


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
pie title Storage Distribution
    "Medical Records" : 15
    "Lab Results" : 12
    "Prescriptions" : 10
    "Imaging" : 18
    "Insurance" : 8
    "Consent Forms" : 7
    "Reports" : 13
    "Admin Documents" : 9
    "Certificates" : 8
```

## 🔒 Security Features

### 1. Access Control

```typescript
// File permissions
export const shareFile = mutation({
  args: {
    fileId: v.id("files"),
    shareWith: v.string(), // User ID or email
    permission: v.union(v.literal("view"), v.literal("edit")),
    expiresIn: v.optional(v.number()), // Hours
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    // Check ownership
    const file = await ctx.db.get(args.fileId);
    if (file?.userId !== userId) {
      throw new Error("Only file owner can share");
    }
    
    // Create share link
    await ctx.db.insert("fileShares", {
      fileId: args.fileId,
      sharedWith: args.shareWith,
      permission: args.permission,
      expiresAt: args.expiresIn 
        ? Date.now() + args.expiresIn * 3600000
        : null,
    });
  },
});
```

### 2. File Validation

```typescript
// Validate file before upload
function validateFile(file: File): void {
  const MAX_SIZE = 50 * 1024 * 1024; // 50MB
  const ALLOWED_TYPES = [
    'application/pdf',
    'text/markdown',
    'text/plain',
    'image/jpeg',
    'image/png',
  ];
  
  if (file.size > MAX_SIZE) {
    throw new Error('File too large (max 50MB)');
  }
  
  if (!ALLOWED_TYPES.includes(file.type)) {
    throw new Error('File type not allowed');
  }
}
```

### 3. Virus Scanning

```typescript
// Scan file for viruses (placeholder)
async function scanFile(storageId: string): Promise<boolean> {
  // Integrate with virus scanning service
  // e.g., ClamAV, VirusTotal API
  return true; // Placeholder
}
```

## 🔄 File Operations

### File Versioning

```typescript
// Upload new version
export const uploadNewVersion = mutation({
  args: {
    fileId: v.id("files"),
    storageId: v.string(),
    changeLog: v.string(),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    // Get current file
    const file = await ctx.db.get(args.fileId);
    if (!file || file.userId !== userId) {
      throw new Error("File not found or access denied");
    }
    
    // Get current version number
    const versions = await ctx.db
      .query("fileVersions")
      .withIndex("by_file", (q) => q.eq("fileId", args.fileId))
      .collect();
    
    const versionNumber = versions.length + 1;
    
    // Store new version
    await ctx.db.insert("fileVersions", {
      fileId: args.fileId,
      storageId: file.storageId, // Previous version
      version: versionNumber - 1,
      uploadedAt: file.lastModified,
      uploadedBy: file.userId,
      changeLog: "Previous version",
    });
    
    // Update file with new storage ID
    await ctx.db.patch(args.fileId, {
      storageId: args.storageId,
      lastModified: Date.now(),
    });
    
    return { version: versionNumber };
  },
});
```

### Bulk Operations

```typescript
// Delete multiple files
export const bulkDelete = mutation({
  args: {
    fileIds: v.array(v.id("files")),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    for (const fileId of args.fileIds) {
      const file = await ctx.db.get(fileId);
      
      if (file?.userId === userId) {
        // Delete file metadata
        await ctx.db.delete(fileId);
        
        // Delete from storage
        await ctx.storage.delete(file.storageId);
        
        // Delete related data
        const tags = await ctx.db
          .query("fileTags")
          .withIndex("by_file", (q) => q.eq("fileId", fileId))
          .collect();
        
        for (const tag of tags) {
          await ctx.db.delete(tag._id);
        }
      }
    }
    
    return { deleted: args.fileIds.length };
  },
});

// Move files to different folder
export const moveFiles = mutation({
  args: {
    fileIds: v.array(v.id("files")),
    targetFolder: v.string(),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    for (const fileId of args.fileIds) {
      const file = await ctx.db.get(fileId);
      
      if (file?.userId === userId) {
        await ctx.db.patch(fileId, {
          folder: args.targetFolder,
          lastModified: Date.now(),
        });
      }
    }
    
    return { moved: args.fileIds.length };
  },
});
```

## 📈 Performance Optimization

### 1. Chunked Uploads

```typescript
// Upload large files in chunks
async function uploadChunked(file: File, chunkSize = 1024 * 1024) {
  const chunks = Math.ceil(file.size / chunkSize);
  
  for (let i = 0; i < chunks; i++) {
    const start = i * chunkSize;
    const end = Math.min(start + chunkSize, file.size);
    const chunk = file.slice(start, end);
    
    // Upload chunk
    await uploadChunk(chunk, i, chunks);
  }
}
```

### 2. Caching

```typescript
// Cache file URLs
const urlCache = new Map<string, { url: string; expires: number }>();

async function getCachedUrl(storageId: string): Promise<string> {
  const cached = urlCache.get(storageId);
  
  if (cached && cached.expires > Date.now()) {
    return cached.url;
  }
  
  const url = await ctx.storage.getUrl(storageId);
  urlCache.set(storageId, {
    url,
    expires: Date.now() + 3600000, // 1 hour
  });
  
  return url;
}
```

## 🔧 Troubleshooting

### Common Issues

1. **Upload Failed**
   ```typescript
   // Check file size and type
   // Verify authentication
   // Check network connection
   ```

2. **File Not Found**
   ```typescript
   // Verify file ID
   // Check permissions
   // Ensure file wasn't deleted
   ```

3. **Storage Quota Exceeded**
   ```typescript
   // Clean up old files
   // Compress large files
   // Archive unused files
   ```

## 📊 Dashboard Views

- **Files Overview**: http://localhost:6791/files
- **Storage Metrics**: http://localhost:6791/data?table=files
- **File Tags**: http://localhost:6791/data?table=fileTags
- **Shared Files**: http://localhost:6791/data?table=fileShares

## Next Steps

- Configure [Scheduled Functions](05_scheduled_functions.md) for file cleanup
- Set up [Python Management](06_python_management.md) for bulk operations
- Review [API Reference](09_api_reference.md) for file endpoints

---

[← Previous: Authentication](03_authentication.md) | [Back to Index](00_index.md) | [Next: Scheduled Functions →](05_scheduled_functions.md)
---

# Scheduled Functions

## Overview

Convex provides powerful scheduling capabilities with cron jobs for recurring tasks and scheduled functions for one-time or delayed execution. The system currently runs 21 permanent scheduled functions and 13 cron jobs.

## ⏰ Scheduling Architecture


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph TB
    subgraph "Scheduling Types"
        Cron[Cron Jobs - Recurring Tasks]
        RunAt[scheduler.runAt() - Specific Time]
        RunAfter[scheduler.runAfter() - After Delay]
    end
    
    subgraph "Scheduler Engine"
        Queue[Job Queue]
        Executor[Function Executor]
        Monitor[Execution Monitor]
        Logger[Audit Logger]
    end
    
    subgraph "Medical Operations"
        Health[Health Checks]
        Backup[Data Backups]
        Reports[Report Generation]
        Reminders[Appointment Reminders]
        Billing[Billing Cycles]
        Cleanup[System Cleanup]
    end
    
    Cron --> Queue
    RunAt --> Queue
    RunAfter --> Queue
    
    Queue --> Executor
    Executor --> Monitor
    Monitor --> Logger
    
    Executor --> Health
    Executor --> Backup
    Executor --> Reports
    Executor --> Reminders
    Executor --> Billing
    Executor --> Cleanup
```

## 📅 Cron Jobs

### Current Cron Schedule

| Job | Schedule | Purpose | Function |
|-----|----------|---------|----------|
| **Health Monitor** | * * * * * | Every minute | System health check |
| **Stats Collector** | */5 * * * * | Every 5 minutes | Database statistics |
| **Cache Cleaner** | */15 * * * * | Every 15 minutes | Clear expired cache |
| **Session Cleanup** | */30 * * * * | Every 30 minutes | Remove expired sessions |
| **Backup Check** | 0 * * * * | Every hour | Verify backups |
| **Data Sync** | 0 */2 * * * | Every 2 hours | Sync data |
| **Report Generator** | 0 */4 * * * | Every 4 hours | Generate reports |
| **Log Rotation** | 0 */6 * * * | Every 6 hours | Rotate logs |
| **Email Queue** | 0 */8 * * * | Every 8 hours | Process email queue |
| **Metrics Calc** | 0 0 * * * | Daily at midnight | Calculate metrics |
| **Audit Review** | 0 3 * * * | Daily at 3 AM | Review audit logs |
| **Weekly Digest** | 0 0 * * 0 | Weekly Sunday | Weekly summary |
| **Monthly Billing** | 0 0 1 * * | Monthly 1st | Process billing |

### Cron Implementation

```typescript
// convex/crons.ts
import { cronJobs } from "convex/server";
import { internal } from "./_generated/api";

const crons: cronJobs.CronJobs = {
  // Every minute health check
  "health-monitor": {
    schedule: "* * * * *",
    handler: internal.crons.healthCheck,
  },
  
  // Every 5 minutes stats
  "stats-collector": {
    schedule: "*/5 * * * *",
    handler: internal.crons.collectStats,
  },
  
  // Every 15 minutes cache cleanup
  "cache-cleaner": {
    schedule: "*/15 * * * *",
    handler: internal.crons.cleanCache,
  },
  
  // Every 30 minutes session cleanup
  "session-cleanup": {
    schedule: "*/30 * * * *",
    handler: internal.crons.cleanupSessions,
  },
  
  // Hourly backup check
  "backup-check": {
    schedule: "0 * * * *",
    handler: internal.crons.checkBackups,
  },
  
  // Daily metrics at midnight
  "daily-metrics": {
    schedule: "0 0 * * *",
    handler: internal.crons.calculateDailyMetrics,
  },
  
  // Weekly report on Sunday
  "weekly-report": {
    schedule: "0 0 * * 0",
    handler: internal.crons.generateWeeklyReport,
  },
  
  // Monthly billing on the 1st
  "monthly-billing": {
    schedule: "0 0 1 * *",
    handler: internal.crons.processBilling,
  },
};

export default crons;
```

### Cron Handler Functions

```typescript
// convex/crons.ts continued

// Health check every minute
export const healthCheck = internalMutation({
  handler: async (ctx) => {
    const timestamp = Date.now();
    
    // Check system components
    const checks = {
      database: await checkDatabase(ctx),
      storage: await checkStorage(ctx),
      memory: await checkMemory(),
      queue: await checkQueue(ctx),
    };
    
    // Log results
    await ctx.db.insert("authLogs", {
      action: "cron:healthCheck",
      userId: "system",
      timestamp,
      success: Object.values(checks).every(c => c),
      metadata: checks,
    });
    
    // Alert if issues found
    if (!Object.values(checks).every(c => c)) {
      await sendAlert("System health check failed", checks);
    }
  },
});

// Collect statistics every 5 minutes
export const collectStats = internalMutation({
  handler: async (ctx) => {
    const stats = {
      users: await ctx.db.query("users").count(),
      files: await ctx.db.query("files").count(),
      sessions: await ctx.db.query("authSessions").count(),
      doctors: await ctx.db.query("doctors").count(),
      timestamp: Date.now(),
    };
    
    await ctx.db.insert("systemStats", stats);
    
    console.log(`Stats collected: ${JSON.stringify(stats)}`);
  },
});

// Clean expired sessions every 30 minutes
export const cleanupSessions = internalMutation({
  handler: async (ctx) => {
    const now = Date.now();
    
    // Find expired sessions
    const expiredSessions = await ctx.db
      .query("authSessions")
      .filter((q) => q.lt(q.field("expirationTime"), now))
      .collect();
    
    // Delete expired sessions
    for (const session of expiredSessions) {
      await ctx.db.delete(session._id);
      
      // Delete associated refresh tokens
      const tokens = await ctx.db
        .query("authRefreshTokens")
        .withIndex("by_session", (q) => q.eq("sessionId", session._id))
        .collect();
      
      for (const token of tokens) {
        await ctx.db.delete(token._id);
      }
    }
    
    console.log(`Cleaned up ${expiredSessions.length} expired sessions`);
  },
});
```

## 🎯 Scheduled Functions (Permanent)

### Long-Duration Tasks


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
timeline
    title Scheduled Functions Timeline
    
    section Hour Scale
        5 min : Quick Health Check
        10 min : Cache Warmup
        15 min : Database Sync
        30 min : Metrics Generation
        45 min : Temp Files Cleanup
        1 hour : Hourly System Check
    
    section Day Scale
        4 hours : Lab Results Processing
        6 hours : Data Backup
        14 hours : Insurance Verification
        18 hours : Appointment Reminders
        24 hours : Daily Report
    
    section Week Scale
        2 days : Medication Refill Check
        3 days : Weekly Analysis
        7 days : System Maintenance
        30 days : Monthly Billing Cycle
```

### Implementation with runAt()

```typescript
// convex/permanentScheduled.ts
import { mutation, internalMutation } from "./_generated/server";
import { v } from "convex/values";

// Create permanent scheduled tasks
export const createPermanentScheduledTasks = mutation({
  handler: async (ctx) => {
    const now = Date.now();
    const tasks = [];
    
    // Schedule hourly system check (1 hour from now)
    const hourlyCheckId = await ctx.scheduler.runAt(
      now + 60 * 60 * 1000, // 1 hour
      internal.permanentScheduled.performHourlyCheck,
      { checkType: "system_health" }
    );
    tasks.push({ name: "Hourly System Check", id: hourlyCheckId, runsIn: "1 hour" });
    
    // Schedule data backup (6 hours from now)
    const backupId = await ctx.scheduler.runAt(
      now + 6 * 60 * 60 * 1000, // 6 hours
      internal.permanentScheduled.performDataBackup,
      { backupType: "incremental" }
    );
    tasks.push({ name: "Data Backup", id: backupId, runsIn: "6 hours" });
    
    // Schedule daily report (24 hours from now)
    const dailyReportId = await ctx.scheduler.runAt(
      now + 24 * 60 * 60 * 1000, // 24 hours
      internal.permanentScheduled.generateDailyReport,
      { reportDate: new Date(now).toISOString() }
    );
    tasks.push({ name: "Daily Report", id: dailyReportId, runsIn: "24 hours" });
    
    // Schedule weekly analysis (3 days from now)
    const weeklyAnalysisId = await ctx.scheduler.runAt(
      now + 3 * 24 * 60 * 60 * 1000, // 3 days
      internal.permanentScheduled.performWeeklyAnalysis,
      { analysisType: "comprehensive" }
    );
    tasks.push({ name: "Weekly Analysis", id: weeklyAnalysisId, runsIn: "3 days" });
    
    // Schedule system maintenance (7 days from now)
    const maintenanceId = await ctx.scheduler.runAt(
      now + 7 * 24 * 60 * 60 * 1000, // 7 days
      internal.permanentScheduled.performSystemMaintenance,
      { maintenanceLevel: "full" }
    );
    tasks.push({ name: "System Maintenance", id: maintenanceId, runsIn: "7 days" });
    
    // Medical-specific tasks
    
    // Appointment reminders (18 hours from now)
    const reminderID = await ctx.scheduler.runAt(
      now + 18 * 60 * 60 * 1000, // 18 hours
      internal.permanentScheduled.sendAppointmentReminders,
      { reminderType: "24hour" }
    );
    tasks.push({ name: "Appointment Reminders", id: reminderID, runsIn: "18 hours" });
    
    // Medication refill check (2 days from now)
    const refillId = await ctx.scheduler.runAt(
      now + 2 * 24 * 60 * 60 * 1000, // 2 days
      internal.permanentScheduled.checkMedicationRefills,
      { checkType: "auto_refill" }
    );
    tasks.push({ name: "Medication Refill Check", id: refillId, runsIn: "2 days" });
    
    // Lab results processing (4 hours from now)
    const labResultsId = await ctx.scheduler.runAt(
      now + 4 * 60 * 60 * 1000, // 4 hours
      internal.permanentScheduled.processLabResults,
      { priority: "normal" }
    );
    tasks.push({ name: "Lab Results Processing", id: labResultsId, runsIn: "4 hours" });
    
    // Insurance verification (14 hours from now)
    const insuranceId = await ctx.scheduler.runAt(
      now + 14 * 60 * 60 * 1000, // 14 hours
      internal.permanentScheduled.verifyInsurance,
      { verificationType: "eligibility" }
    );
    tasks.push({ name: "Insurance Verification", id: insuranceId, runsIn: "14 hours" });
    
    // Monthly billing cycle (30 days from now)
    const billingId = await ctx.scheduler.runAt(
      now + 30 * 24 * 60 * 60 * 1000, // 30 days
      internal.permanentScheduled.processBillingCycle,
      { billingMonth: new Date(now).getMonth() + 1 }
    );
    tasks.push({ name: "Monthly Billing Cycle", id: billingId, runsIn: "30 days" });
    
    return {
      message: `Created ${tasks.length} permanent scheduled tasks`,
      tasks,
    };
  },
});
```

### Implementation with runAfter()

```typescript
// Short-duration delayed tasks
export const createDelayedTasks = mutation({
  handler: async (ctx) => {
    const tasks = [];
    
    // Quick health check (5 minutes)
    const quickCheckId = await ctx.scheduler.runAfter(
      5 * 60 * 1000, // 5 minutes
      internal.permanentScheduled.quickHealthCheck,
      { checkId: `check_${Date.now()}` }
    );
    tasks.push({ name: "Quick Health Check", id: quickCheckId, delay: "5 minutes" });
    
    // Cache warmup (10 minutes)
    const cacheWarmupId = await ctx.scheduler.runAfter(
      10 * 60 * 1000, // 10 minutes
      internal.permanentScheduled.warmupCache,
      { cacheType: "frequently_accessed" }
    );
    tasks.push({ name: "Cache Warmup", id: cacheWarmupId, delay: "10 minutes" });
    
    // Database sync (15 minutes)
    const dbSyncId = await ctx.scheduler.runAfter(
      15 * 60 * 1000, // 15 minutes
      internal.permanentScheduled.syncDatabase,
      { syncType: "incremental" }
    );
    tasks.push({ name: "Database Sync", id: dbSyncId, delay: "15 minutes" });
    
    // Metrics generation (30 minutes)
    const metricsId = await ctx.scheduler.runAfter(
      30 * 60 * 1000, // 30 minutes
      internal.permanentScheduled.generateMetrics,
      { metricsType: "performance" }
    );
    tasks.push({ name: "Metrics Generation", id: metricsId, delay: "30 minutes" });
    
    // Temp files cleanup (45 minutes)
    const cleanupId = await ctx.scheduler.runAfter(
      45 * 60 * 1000, // 45 minutes
      internal.permanentScheduled.cleanupTempFiles,
      { olderThan: 24 * 60 * 60 * 1000 } // 24 hours
    );
    tasks.push({ name: "Temp Files Cleanup", id: cleanupId, delay: "45 minutes" });
    
    return {
      message: `Created ${tasks.length} delayed tasks`,
      tasks,
    };
  },
});
```

## 📊 Query Scheduled Functions

### System Table Access

```typescript
// Query scheduled functions from system table
export const getScheduledFunctions = query({
  args: {
    limit: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    // Access system table
    const scheduled = await ctx.db
      .system.query("_scheduled_functions")
      .order("desc")
      .take(args.limit || 50);
    
    const functions = scheduled.map(func => ({
      id: func._id,
      functionName: func.name,
      scheduledTime: func.scheduled_time,
      state: func.state,
      args: func.args,
    }));
    
    return {
      total: functions.length,
      functions,
    };
  },
});

// Cancel scheduled function
export const cancelScheduledFunction = mutation({
  args: {
    functionId: v.string(),
  },
  handler: async (ctx, args) => {
    await ctx.scheduler.cancel(args.functionId);
    
    await ctx.db.insert("authLogs", {
      action: "scheduled:cancelled",
      metadata: { functionId: args.functionId },
      timestamp: Date.now(),
      success: true,
    });
    
    return { cancelled: true };
  },
});
```

## 🐍 Python Management

### Monitor Schedules with Python

```python
# python-management/monitor_schedules.py
from convex_manager import ConvexManager
from datetime import datetime
from tabulate import tabulate
import time

manager = ConvexManager()

def monitor_scheduled_functions():
    """Monitor scheduled functions in real-time"""
    
    print("=" * 70)
    print("MONITORING SCHEDULED FUNCTIONS")
    print("=" * 70)
    
    while True:
        try:
            # Query scheduled functions
            result = manager.query("permanentScheduled:getScheduledFunctions", {
                "limit": 20
            })
            
            if result and result.get('functions'):
                functions = result['functions']
                
                # Format for display
                table_data = []
                for func in functions:
                    scheduled_time = datetime.fromtimestamp(
                        func['scheduledTime'] / 1000
                    )
                    time_until = scheduled_time - datetime.now()
                    
                    if time_until.total_seconds() > 0:
                        hours = int(time_until.total_seconds() // 3600)
                        minutes = int((time_until.total_seconds() % 3600) // 60)
                        time_str = f"{hours}h {minutes}m"
                    else:
                        time_str = "Executing..."
                    
                    table_data.append([
                        func['functionName'].split(':')[-1][:30],
                        func['state'],
                        scheduled_time.strftime('%H:%M:%S'),
                        time_str
                    ])
                
                # Clear screen and display
                print("\033[2J\033[H")  # Clear screen
                print(f"Monitoring Scheduled Functions - {datetime.now()}")
                print("=" * 70)
                print(tabulate(
                    table_data,
                    headers=["Function", "State", "Scheduled", "Time Until"],
                    tablefmt="simple"
                ))
                print(f"\nTotal: {result.get('total', 0)} functions")
                print("\nPress Ctrl+C to stop monitoring")
            
            time.sleep(5)  # Refresh every 5 seconds
            
        except KeyboardInterrupt:
            print("\n\nMonitoring stopped")
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)

def check_cron_status():
    """Check status of all cron jobs"""
    
    cron_jobs = [
        ("health-monitor", "* * * * *", "Every minute"),
        ("stats-collector", "*/5 * * * *", "Every 5 minutes"),
        ("cache-cleaner", "*/15 * * * *", "Every 15 minutes"),
        ("session-cleanup", "*/30 * * * *", "Every 30 minutes"),
        ("backup-check", "0 * * * *", "Every hour"),
        ("daily-metrics", "0 0 * * *", "Daily at midnight"),
        ("weekly-report", "0 0 * * 0", "Weekly Sunday"),
        ("monthly-billing", "0 0 1 * *", "Monthly 1st"),
    ]
    
    print("=" * 70)
    print("CRON JOB STATUS")
    print("=" * 70)
    
    table_data = []
    for name, schedule, description in cron_jobs:
        # Check last execution from logs
        logs = manager.query("authLogs:getByAction", {
            "action": f"cron:{name}",
            "limit": 1
        })
        
        if logs and logs.get('logs'):
            last_run = datetime.fromtimestamp(
                logs['logs'][0]['timestamp'] / 1000
            )
            status = "✅ Active" if logs['logs'][0]['success'] else "❌ Failed"
        else:
            last_run = "Never"
            status = "⚠️ No runs"
        
        table_data.append([name, schedule, description, last_run, status])
    
    print(tabulate(
        table_data,
        headers=["Job", "Schedule", "Description", "Last Run", "Status"],
        tablefmt="simple"
    ))

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "cron":
        check_cron_status()
    else:
        monitor_scheduled_functions()
```

## 📈 Performance Metrics

### Execution Statistics


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
graph LR
    subgraph "Execution Metrics"
        Total[21 Scheduled - 13 Cron Jobs]
        Success[95% Success Rate]
        Latency[<100ms Latency]
        Throughput[100 jobs/min]
    end
    
    subgraph "Resource Usage"
        CPU[2% CPU Usage]
        Memory[50MB Memory]
        Queue[<1000 Pending]
    end
    
    Total --> Success
    Success --> Latency
    Latency --> Throughput
    
    Throughput --> CPU
    CPU --> Memory
    Memory --> Queue
```

## 🔧 Advanced Scheduling

### Chained Tasks

```typescript
// Create dependent tasks
export const createTaskChain = mutation({
  handler: async (ctx) => {
    // Task 1: Initial processing
    await ctx.scheduler.runAfter(
      1000,
      internal.tasks.processStep1,
      { 
        onComplete: async (result) => {
          // Task 2: Depends on Task 1
          await ctx.scheduler.runAfter(
            1000,
            internal.tasks.processStep2,
            { input: result }
          );
        }
      }
    );
  },
});
```

### Recurring Scheduled Functions

```typescript
// Self-rescheduling function
export const recurringTask = internalMutation({
  args: {
    interval: v.number(),
    maxRuns: v.optional(v.number()),
    runCount: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    const runCount = args.runCount || 0;
    
    // Perform task
    console.log(`Recurring task run #${runCount + 1}`);
    
    // Reschedule if not at max
    if (!args.maxRuns || runCount < args.maxRuns - 1) {
      await ctx.scheduler.runAfter(
        args.interval,
        internal.permanentScheduled.recurringTask,
        {
          interval: args.interval,
          maxRuns: args.maxRuns,
          runCount: runCount + 1,
        }
      );
    }
  },
});
```

## 🔒 Security Considerations

1. **Function Authorization**: Ensure scheduled functions check permissions
2. **Rate Limiting**: Prevent scheduling abuse
3. **Audit Logging**: Log all scheduled function executions
4. **Error Handling**: Implement retry logic for critical tasks
5. **Resource Limits**: Monitor queue size and execution time

## 📊 Dashboard Access

- **Scheduled Functions**: http://localhost:6791/schedules/functions
- **Cron Jobs**: http://localhost:6791/schedules/crons
- **System Table**: http://localhost:6791/data?table=_scheduled_functions
- **Execution Logs**: http://localhost:6791/data?table=authLogs

## Next Steps

- Configure [Python Management](06_python_management.md) for monitoring
- Set up [NextJS Integration](07_nextjs_integration.md) for UI
- Review [API Reference](09_api_reference.md) for scheduling endpoints

---

[← Previous: File Storage](04_file_storage.md) | [Back to Index](00_index.md) | [Next: Python Management →](06_python_management.md)
---

# Python Management API

## Overview

The Python Management API provides comprehensive tools for managing your self-hosted Convex instance, including data seeding, file uploads, monitoring, and administrative operations. All tools automatically load configuration from the Docker environment.

## 🐍 Setup and Configuration

### Installation with uv

```bash
cd python-management

# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment and install dependencies
uv venv
uv pip install -r requirements.txt

# Or run directly with uv
uv run python convex_manager.py
```

### Project Structure

```
python-management/
├── convex_manager.py       # Core management client
├── examples.py             # Usage examples
├── seed_doctors.py         # Create doctor profiles
├── upload_100_files.py     # Bulk file upload
├── monitor_schedules.py    # Monitor cron/scheduled functions
├── test_schedules.py       # Test scheduling
├── create_permanent_schedules.py  # Create permanent schedules
├── pyproject.toml          # Project configuration
├── requirements.txt        # Dependencies
└── .env                   # NOT USED - loads from parent
```

## 🔧 Core Manager Class

### ConvexManager Implementation

```python
# convex_manager.py
import os
import requests
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, Any, Optional
import json

class ConvexManager:
    """
    Convex Management API Client
    Automatically loads configuration from parent .env file
    """
    
    def __init__(self, admin_key: Optional[str] = None, url: Optional[str] = None):
        # Load from parent .env (Docker configuration)
        parent_env_path = Path(__file__).parent.parent / '.env'
        if parent_env_path.exists():
            load_dotenv(parent_env_path)
            print(f"✅ Loaded configuration from {parent_env_path}")
        
        # Use provided values or load from environment
        self.admin_key = admin_key or os.getenv('ADMIN_KEY')
        self.url = url or os.getenv('CONVEX_URL', 'http://127.0.0.1:3210')
        
        if not self.admin_key:
            raise ValueError("Admin key not found. Check parent .env file")
        
        self.headers = {
            'Convex-Client': 'python-management-1.0.0',
        }
        
        print(f"📡 Connected to Convex at {self.url}")
    
    def query(self, function_name: str, args: Dict[str, Any] = {}) -> Any:
        """Execute a query function"""
        response = requests.post(
            f"{self.url}/api/query",
            headers=self.headers,
            json={
                "path": function_name,
                "args": args,
                "adminKey": self.admin_key,
                "format": "json"
            }
        )
        
        if response.status_code != 200:
            raise Exception(f"Query failed: {response.text}")
        
        result = response.json()
        
        # Unwrap nested value if present
        if isinstance(result, dict) and 'value' in result:
            return result['value']
        
        return result
    
    def mutation(self, function_name: str, args: Dict[str, Any] = {}) -> Any:
        """Execute a mutation function"""
        response = requests.post(
            f"{self.url}/api/mutation",
            headers=self.headers,
            json={
                "path": function_name,
                "args": args,
                "adminKey": self.admin_key,
                "format": "json"
            }
        )
        
        if response.status_code != 200:
            raise Exception(f"Mutation failed: {response.text}")
        
        result = response.json()
        
        # Unwrap nested value if present
        if isinstance(result, dict) and 'value' in result:
            return result['value']
        
        return result
    
    def action(self, function_name: str, args: Dict[str, Any] = {}) -> Any:
        """Execute an action function"""
        response = requests.post(
            f"{self.url}/api/action",
            headers=self.headers,
            json={
                "path": function_name,
                "args": args,
                "adminKey": self.admin_key,
                "format": "json"
            }
        )
        
        if response.status_code != 200:
            raise Exception(f"Action failed: {response.text}")
        
        result = response.json()
        
        # Unwrap nested value if present
        if isinstance(result, dict) and 'value' in result:
            return result['value']
        
        return result
    
    def upload_file(self, upload_url: str, file_content: bytes, mime_type: str) -> str:
        """Upload file to storage"""
        response = requests.post(
            upload_url,
            headers={"Content-Type": mime_type},
            data=file_content
        )
        
        if response.status_code != 200:
            raise Exception(f"Upload failed: {response.text}")
        
        return response.json()["storageId"]
```

## 📊 Data Management

### Seeding Data

```python
# seed_doctors.py
from convex_manager import ConvexManager
from faker import Faker
import random

fake = Faker()
manager = ConvexManager()

def create_doctors(count=100):
    """Create doctor profiles with faker data"""
    
    specialties = [
        "Cardiology", "Neurology", "Pediatrics", "Orthopedics",
        "Dermatology", "Psychiatry", "Oncology", "Radiology",
        "Emergency Medicine", "Family Medicine", "Internal Medicine",
        "Surgery", "Anesthesiology", "Pathology", "Ophthalmology"
    ]
    
    hospitals = [
        "City General Hospital", "St. Mary's Medical Center",
        "University Hospital", "Regional Medical Center",
        "Memorial Hospital", "Children's Hospital",
        "Veterans Hospital", "Community Health Center"
    ]
    
    doctors_created = []
    
    for i in range(count):
        # Create user first
        user_data = {
            "email": fake.email(),
            "name": f"Dr. {fake.name()}",
            "phone": fake.phone_number(),
            "password": "demo1234"  # Default password
        }
        
        try:
            # Create user account
            user_result = manager.mutation("users:create", user_data)
            user_id = user_result["id"]
            
            # Create doctor profile
            doctor_data = {
                "userId": user_id,
                "licenseNumber": f"MD{fake.random_number(digits=8)}",
                "specialty": random.choice(specialties),
                "yearsOfExperience": random.randint(1, 30),
                "education": f"{fake.company()} Medical School",
                "certifications": [
                    f"Board Certified - {random.choice(specialties)}",
                    "ACLS Certified",
                    "BLS Certified"
                ],
                "languages": random.sample(
                    ["English", "Spanish", "French", "Mandarin", "Hindi"],
                    k=random.randint(1, 3)
                ),
                "hospitalAffiliation": random.choice(hospitals),
                "acceptingPatients": random.choice([True, False]),
                "consultationFee": random.randint(100, 500),
                "availability": {
                    "monday": "9:00 AM - 5:00 PM",
                    "tuesday": "9:00 AM - 5:00 PM",
                    "wednesday": "9:00 AM - 5:00 PM",
                    "thursday": "9:00 AM - 5:00 PM",
                    "friday": "9:00 AM - 3:00 PM"
                },
                "bio": fake.paragraph(nb_sentences=5),
                "rating": round(random.uniform(3.5, 5.0), 1),
                "reviewCount": random.randint(10, 500)
            }
            
            doctor_result = manager.mutation("doctors:create", doctor_data)
            
            doctors_created.append({
                "id": doctor_result["id"],
                "name": user_data["name"],
                "email": user_data["email"],
                "specialty": doctor_data["specialty"]
            })
            
            print(f"✅ Created doctor {i+1}/{count}: {user_data['name']}")
            
        except Exception as e:
            print(f"❌ Error creating doctor {i+1}: {e}")
    
    return doctors_created

if __name__ == "__main__":
    doctors = create_doctors(100)
    print(f"\n✅ Successfully created {len(doctors)} doctor profiles!")
```

### Bulk Operations

```python
# bulk_operations.py
from convex_manager import ConvexManager
from typing import List, Dict, Any
import csv
import json

manager = ConvexManager()

class BulkOperations:
    """Bulk data operations for Convex"""
    
    @staticmethod
    def import_csv(file_path: str, table: str, mapping: Dict[str, str]):
        """Import CSV data to Convex table"""
        results = []
        
        with open(file_path, 'r') as file:
            reader = csv.DictReader(file)
            
            for row in reader:
                # Map CSV columns to Convex fields
                data = {}
                for csv_field, convex_field in mapping.items():
                    if csv_field in row:
                        data[convex_field] = row[csv_field]
                
                try:
                    result = manager.mutation(f"{table}:create", data)
                    results.append(result)
                except Exception as e:
                    print(f"Error importing row: {e}")
        
        return results
    
    @staticmethod
    def export_to_json(table: str, query_args: Dict = {}) -> List[Dict]:
        """Export Convex table to JSON"""
        data = manager.query(f"{table}:getAll", query_args)
        
        with open(f"{table}_export.json", 'w') as file:
            json.dump(data, file, indent=2)
        
        return data
    
    @staticmethod
    def batch_update(table: str, updates: List[Dict[str, Any]]):
        """Batch update records"""
        results = []
        
        for update in updates:
            try:
                result = manager.mutation(f"{table}:update", update)
                results.append(result)
            except Exception as e:
                print(f"Error updating record {update.get('id')}: {e}")
        
        return results
    
    @staticmethod
    def batch_delete(table: str, ids: List[str]):
        """Batch delete records"""
        results = []
        
        for id in ids:
            try:
                result = manager.mutation(f"{table}:delete", {"id": id})
                results.append(result)
            except Exception as e:
                print(f"Error deleting record {id}: {e}")
        
        return results
```

## 📈 Monitoring Tools

### System Monitor

```python
# system_monitor.py
from convex_manager import ConvexManager
from datetime import datetime
import time
from tabulate import tabulate

manager = ConvexManager()

class SystemMonitor:
    """Monitor Convex system metrics"""
    
    @staticmethod
    def get_system_stats():
        """Get current system statistics"""
        stats = {
            "users": manager.query("users:count", {}),
            "sessions": manager.query("authSessions:count", {}),
            "files": manager.query("files:count", {}),
            "doctors": manager.query("doctors:count", {}),
            "scheduled": manager.query("permanentScheduled:getScheduledFunctions", {"limit": 1})
        }
        return stats
    
    @staticmethod
    def monitor_realtime(interval=5):
        """Monitor system in real-time"""
        print("Starting real-time monitoring (Ctrl+C to stop)")
        print("=" * 70)
        
        while True:
            try:
                stats = SystemMonitor.get_system_stats()
                
                # Clear screen
                print("\033[2J\033[H")
                
                # Display header
                print(f"Convex System Monitor - {datetime.now()}")
                print("=" * 70)
                
                # Display stats table
                table_data = [
                    ["Total Users", stats["users"]],
                    ["Active Sessions", stats["sessions"]],
                    ["Files Stored", stats["files"]],
                    ["Doctor Profiles", stats["doctors"]],
                    ["Scheduled Functions", stats["scheduled"]["total"]]
                ]
                
                print(tabulate(table_data, headers=["Metric", "Count"], tablefmt="simple"))
                
                # Display recent activity
                print("\nRecent Activity:")
                logs = manager.query("authLogs:getRecent", {"limit": 5})
                
                if logs:
                    log_data = []
                    for log in logs:
                        timestamp = datetime.fromtimestamp(log["timestamp"] / 1000)
                        log_data.append([
                            timestamp.strftime("%H:%M:%S"),
                            log["action"],
                            "✅" if log["success"] else "❌"
                        ])
                    
                    print(tabulate(log_data, headers=["Time", "Action", "Status"], tablefmt="simple"))
                
                time.sleep(interval)
                
            except KeyboardInterrupt:
                print("\n\nMonitoring stopped")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(interval)
    
    @staticmethod
    def generate_report():
        """Generate system health report"""
        stats = SystemMonitor.get_system_stats()
        
        report = f"""
        CONVEX SYSTEM HEALTH REPORT
        Generated: {datetime.now()}
        {"=" * 50}
        
        STATISTICS:
        - Total Users: {stats['users']}
        - Active Sessions: {stats['sessions']}
        - Files Stored: {stats['files']}
        - Doctor Profiles: {stats['doctors']}
        - Scheduled Functions: {stats['scheduled']['total']}
        
        RECOMMENDATIONS:
        """
        
        # Add recommendations based on stats
        if stats['sessions'] > stats['users'] * 0.5:
            report += "\n- High session count. Consider session cleanup."
        
        if stats['files'] > 1000:
            report += "\n- Large file storage. Consider archiving old files."
        
        return report
```

## 🔄 Integration Examples

### File Management

```python
# file_management.py
from convex_manager import ConvexManager
import base64
from pathlib import Path

manager = ConvexManager()

def upload_document(file_path: str, folder: str, description: str = ""):
    """Upload a document to Convex storage"""
    
    file_path = Path(file_path)
    
    # Read file content
    with open(file_path, 'rb') as file:
        content = file.read()
    
    # Determine MIME type
    mime_types = {
        '.pdf': 'application/pdf',
        '.md': 'text/markdown',
        '.txt': 'text/plain',
        '.jpg': 'image/jpeg',
        '.png': 'image/png'
    }
    
    mime_type = mime_types.get(file_path.suffix, 'application/octet-stream')
    
    # Generate upload URL
    upload_url_result = manager.mutation("files:generateUploadUrl", {})
    upload_url = upload_url_result["url"]
    
    # Upload file
    storage_id = manager.upload_file(upload_url, content, mime_type)
    
    # Store metadata
    file_id = manager.mutation("files:storeFile", {
        "storageId": storage_id,
        "folder": folder,
        "filename": file_path.name,
        "mimeType": mime_type,
        "size": len(content),
        "description": description
    })
    
    print(f"✅ Uploaded {file_path.name} to {folder}")
    return file_id

def download_file(file_id: str, output_path: str):
    """Download a file from Convex storage"""
    
    # Get file metadata and URL
    file_data = manager.query("files:getFile", {"fileId": file_id})
    
    if not file_data:
        raise Exception("File not found")
    
    # Download file content
    import requests
    response = requests.get(file_data["url"])
    
    # Save to local file
    with open(output_path, 'wb') as file:
        file.write(response.content)
    
    print(f"✅ Downloaded {file_data['filename']} to {output_path}")
    return output_path
```

### Authentication Management

```python
# auth_management.py
from convex_manager import ConvexManager
import jwt
import time
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

manager = ConvexManager()

class AuthManager:
    """Manage authentication and users"""
    
    @staticmethod
    def create_user(email: str, password: str, name: str = None):
        """Create a new user account"""
        return manager.mutation("auth:signUp", {
            "email": email,
            "password": password,
            "name": name
        })
    
    @staticmethod
    def list_users(limit: int = 100):
        """List all users"""
        return manager.query("users:list", {"limit": limit})
    
    @staticmethod
    def get_active_sessions():
        """Get all active sessions"""
        return manager.query("authSessions:getActive", {})
    
    @staticmethod
    def revoke_session(session_id: str):
        """Revoke a specific session"""
        return manager.mutation("authSessions:revoke", {
            "sessionId": session_id
        })
    
    @staticmethod
    def generate_custom_jwt(user_id: str, email: str):
        """Generate a custom JWT token"""
        
        # Load private key from auth-setup
        key_path = Path(__file__).parent.parent / 'auth-setup' / 'private_key.pem'
        
        with open(key_path, 'rb') as f:
            private_key = serialization.load_pem_private_key(
                f.read(),
                password=None,
                backend=default_backend()
            )
        
        # Create JWT payload
        payload = {
            'sub': user_id,
            'email': email,
            'iat': int(time.time()),
            'exp': int(time.time()) + 3600  # 1 hour
        }
        
        # Sign token
        token = jwt.encode(
            payload,
            private_key,
            algorithm='RS256'
        )
        
        return token
```

## 🎯 Advanced Usage

### Custom Queries

```python
# custom_queries.py
from convex_manager import ConvexManager

manager = ConvexManager()

# Complex query with filters
def find_doctors_by_specialty(specialty: str, accepting_patients: bool = True):
    """Find doctors by specialty who are accepting patients"""
    
    return manager.query("doctors:search", {
        "filters": {
            "specialty": specialty,
            "acceptingPatients": accepting_patients
        },
        "sort": "rating",
        "order": "desc",
        "limit": 20
    })

# Aggregation query
def get_statistics_by_specialty():
    """Get doctor count by specialty"""
    
    return manager.query("doctors:aggregateBySpecialty", {})

# Time-based query
def get_recent_activity(hours: int = 24):
    """Get activity from last N hours"""
    
    since = int((time.time() - hours * 3600) * 1000)
    
    return manager.query("authLogs:getSince", {
        "since": since,
        "limit": 100
    })
```

### Error Handling

```python
# error_handling.py
from convex_manager import ConvexManager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SafeManager:
    """Manager with comprehensive error handling"""
    
    def __init__(self):
        self.manager = ConvexManager()
        self.retry_count = 3
        self.retry_delay = 1
    
    def safe_query(self, function: str, args: dict = {}):
        """Execute query with retry logic"""
        
        for attempt in range(self.retry_count):
            try:
                return self.manager.query(function, args)
            except Exception as e:
                logger.error(f"Query failed (attempt {attempt + 1}): {e}")
                
                if attempt < self.retry_count - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                else:
                    raise
    
    def safe_mutation(self, function: str, args: dict = {}):
        """Execute mutation with validation"""
        
        # Validate args before sending
        if not self._validate_args(function, args):
            raise ValueError("Invalid arguments")
        
        try:
            result = self.manager.mutation(function, args)
            logger.info(f"Mutation successful: {function}")
            return result
        except Exception as e:
            logger.error(f"Mutation failed: {function} - {e}")
            raise
    
    def _validate_args(self, function: str, args: dict) -> bool:
        """Validate arguments based on function requirements"""
        
        # Add validation logic based on function
        required_fields = {
            "users:create": ["email", "password"],
            "files:storeFile": ["storageId", "folder", "filename"],
            "doctors:create": ["userId", "licenseNumber", "specialty"]
        }
        
        if function in required_fields:
            for field in required_fields[function]:
                if field not in args:
                    logger.error(f"Missing required field: {field}")
                    return False
        
        return True
```

## 📊 Reporting

### Generate Reports

```python
# reporting.py
from convex_manager import ConvexManager
from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt

manager = ConvexManager()

def generate_usage_report(days: int = 30):
    """Generate usage report for last N days"""
    
    # Get data
    since = int((time.time() - days * 86400) * 1000)
    
    data = {
        "users": manager.query("users:getCreatedSince", {"since": since}),
        "files": manager.query("files:getUploadedSince", {"since": since}),
        "sessions": manager.query("authSessions:getCreatedSince", {"since": since})
    }
    
    # Create DataFrame
    df = pd.DataFrame({
        "Date": pd.date_range(end=datetime.now(), periods=days),
        "Users": [len([u for u in data["users"] if u["createdAt"] < since + i * 86400000]) 
                  for i in range(1, days + 1)],
        "Files": [len([f for f in data["files"] if f["uploadedAt"] < since + i * 86400000]) 
                  for i in range(1, days + 1)],
        "Sessions": [len([s for s in data["sessions"] if s["createdAt"] < since + i * 86400000]) 
                     for i in range(1, days + 1)]
    })
    
    # Generate charts
    fig, axes = plt.subplots(3, 1, figsize=(10, 12))
    
    # Users growth
    axes[0].plot(df["Date"], df["Users"], 'b-')
    axes[0].set_title("User Growth")
    axes[0].set_ylabel("Total Users")
    
    # Files uploaded
    axes[1].plot(df["Date"], df["Files"], 'g-')
    axes[1].set_title("Files Uploaded")
    axes[1].set_ylabel("Total Files")
    
    # Active sessions
    axes[2].plot(df["Date"], df["Sessions"], 'r-')
    axes[2].set_title("Active Sessions")
    axes[2].set_ylabel("Sessions")
    
    plt.tight_layout()
    plt.savefig(f"usage_report_{datetime.now().strftime('%Y%m%d')}.png")
    
    return df
```

## 🔧 Troubleshooting

### Common Issues

1. **Connection Failed**
   ```python
   # Check if backend is running
   import requests
   try:
       response = requests.get("http://127.0.0.1:3210/version")
       print(f"Backend version: {response.json()}")
   except:
       print("Backend not reachable")
   ```

2. **Admin Key Invalid**
   ```python
   # Verify admin key
   manager = ConvexManager()
   result = manager.query("system:checkAdminKey", {})
   ```

3. **Import Error**
   ```bash
   # Reinstall dependencies
   uv pip install -r requirements.txt --force-reinstall
   ```

## 📚 API Reference

### Manager Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| `query()` | Execute read operation | function_name, args |
| `mutation()` | Execute write operation | function_name, args |
| `action()` | Execute side effect | function_name, args |
| `upload_file()` | Upload to storage | upload_url, content, mime_type |

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ADMIN_KEY` | Admin authentication key | Required |
| `CONVEX_URL` | Backend URL | http://127.0.0.1:3210 |

## Next Steps

- Review [NextJS Integration](07_nextjs_integration.md) for frontend
- Check [API Reference](09_api_reference.md) for all endpoints
- See [Deployment Guide](10_deployment_guide.md) for production

---

[← Previous: Scheduled Functions](05_scheduled_functions.md) | [Back to Index](00_index.md) | [Next: NextJS Integration →](07_nextjs_integration.md)
---

# NextJS Integration

## Overview

This guide covers integrating Next.js applications with the self-hosted Convex backend, including setup, real-time subscriptions, authentication, and best practices.

## 🚀 Quick Setup

### 1. Install Dependencies

```bash
npx create-next-app@latest my-app --typescript --tailwind --app
cd my-app

# Install Convex client
npm install convex
```

### 2. Configure Environment

Create `.env.local`:
```env
# Self-hosted Convex configuration
NEXT_PUBLIC_CONVEX_URL=http://127.0.0.1:3210
CONVEX_DEPLOY_URL=http://127.0.0.1:3210
CONVEX_ADMIN_KEY=convex-self-hosted|01a72e02e72d93f097e9bc1fee0ef4612276f9a9b019178c8bedaa3ed8ac83dc6b2e1da45f

# Auth configuration (if using)
NEXT_PUBLIC_SITE_URL=http://localhost:3000
```

### 3. Initialize Convex

```bash
npx convex init --url http://127.0.0.1:3210
```

## 📁 Project Structure

```
sample-app/
├── app/                    # Next.js App Router
│   ├── layout.tsx         # Root layout with providers
│   ├── page.tsx          # Home page
│   ├── auth/             # Authentication pages
│   └── dashboard/        # Protected pages
├── convex/               # Convex backend
│   ├── _generated/       # Generated files
│   ├── schema.ts        # Database schema
│   ├── auth.ts          # Auth functions
│   ├── users.ts         # User queries/mutations
│   ├── files.ts         # File storage
│   └── doctors.ts       # Doctor management
├── components/           # React components
│   ├── providers/       # Context providers
│   ├── auth/           # Auth components
│   └── ui/             # UI components
└── lib/                # Utilities
    ├── convex.ts       # Convex client setup
    └── utils.ts        # Helper functions
```

## 🔧 Convex Client Setup

### Create ConvexProvider

```typescript
// app/providers/ConvexProvider.tsx
"use client";

import { ConvexProvider, ConvexReactClient } from "convex/react";
import { ReactNode } from "react";

const convex = new ConvexReactClient(
  process.env.NEXT_PUBLIC_CONVEX_URL!,
  {
    // Optional: Configure WebSocket
    webSocketConstructor: (url: string) => {
      const ws = new WebSocket(url);
      ws.addEventListener('error', (e) => {
        console.error('WebSocket error:', e);
      });
      return ws;
    }
  }
);

export function ConvexClientProvider({
  children,
}: {
  children: ReactNode;
}) {
  return <ConvexProvider client={convex}>{children}</ConvexProvider>;
}
```

### Root Layout

```typescript
// app/layout.tsx
import { ConvexClientProvider } from "@/components/providers/ConvexProvider";
import { AuthProvider } from "@/components/providers/AuthProvider";
import "./globals.css";

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <ConvexClientProvider>
          <AuthProvider>
            {children}
          </AuthProvider>
        </ConvexClientProvider>
      </body>
    </html>
  );
}
```

## 🔐 Authentication Integration

### Auth Provider

```typescript
// components/providers/AuthProvider.tsx
"use client";

import { useAuth, useAuthActions } from "@convex-dev/auth/react";
import { createContext, useContext, ReactNode } from "react";
import { useRouter } from "next/navigation";

interface AuthContextType {
  isAuthenticated: boolean;
  isLoading: boolean;
  user: any;
  signIn: (provider: string, args?: any) => Promise<void>;
  signOut: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const { isAuthenticated, isLoading } = useAuth();
  const { signIn, signOut } = useAuthActions();
  const router = useRouter();
  
  const user = useQuery(api.users.getCurrentUser);
  
  const handleSignIn = async (provider: string, args?: any) => {
    await signIn(provider, args);
    router.push("/dashboard");
  };
  
  const handleSignOut = async () => {
    await signOut();
    router.push("/");
  };
  
  return (
    <AuthContext.Provider
      value={{
        isAuthenticated,
        isLoading,
        user,
        signIn: handleSignIn,
        signOut: handleSignOut,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export const useAuthContext = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuthContext must be used within AuthProvider");
  }
  return context;
};
```

### Login Component

```typescript
// components/auth/LoginForm.tsx
"use client";

import { useState } from "react";
import { useAuthContext } from "@/components/providers/AuthProvider";

export function LoginForm() {
  const { signIn } = useAuthContext();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    
    try {
      await signIn("password", { email, password });
    } catch (error) {
      console.error("Login failed:", error);
    } finally {
      setIsLoading(false);
    }
  };
  
  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="email" className="block text-sm font-medium">
          Email
        </label>
        <input
          id="email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          className="mt-1 block w-full rounded-md border-gray-300"
        />
      </div>
      
      <div>
        <label htmlFor="password" className="block text-sm font-medium">
          Password
        </label>
        <input
          id="password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          className="mt-1 block w-full rounded-md border-gray-300"
        />
      </div>
      
      <button
        type="submit"
        disabled={isLoading}
        className="w-full bg-blue-600 text-white rounded-md py-2 hover:bg-blue-700"
      >
        {isLoading ? "Signing in..." : "Sign In"}
      </button>
    </form>
  );
}
```

## 📊 Real-time Data Subscriptions

### Using Queries

```typescript
// app/dashboard/page.tsx
"use client";

import { useQuery } from "convex/react";
import { api } from "@/convex/_generated/api";

export default function Dashboard() {
  // Real-time subscription to doctors
  const doctors = useQuery(api.doctors.list, { limit: 10 });
  
  // Real-time subscription to files
  const files = useQuery(api.files.getFilesByFolder, { 
    folder: "medical-records" 
  });
  
  // Real-time subscription to stats
  const stats = useQuery(api.stats.getDashboardStats);
  
  if (!doctors || !files || !stats) {
    return <div>Loading...</div>;
  }
  
  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Dashboard</h1>
      
      <div className="grid grid-cols-3 gap-4 mb-8">
        <StatCard title="Doctors" value={stats.doctorCount} />
        <StatCard title="Files" value={stats.fileCount} />
        <StatCard title="Users" value={stats.userCount} />
      </div>
      
      <div className="grid grid-cols-2 gap-6">
        <DoctorList doctors={doctors} />
        <FileList files={files} />
      </div>
    </div>
  );
}
```

### Using Mutations

```typescript
// components/doctors/CreateDoctor.tsx
"use client";

import { useMutation } from "convex/react";
import { api } from "@/convex/_generated/api";
import { useState } from "react";

export function CreateDoctor() {
  const createDoctor = useMutation(api.doctors.create);
  const [formData, setFormData] = useState({
    name: "",
    specialty: "",
    licenseNumber: "",
  });
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    try {
      await createDoctor(formData);
      // Reset form
      setFormData({ name: "", specialty: "", licenseNumber: "" });
      // Show success message
      toast.success("Doctor created successfully");
    } catch (error) {
      toast.error("Failed to create doctor");
    }
  };
  
  return (
    <form onSubmit={handleSubmit}>
      {/* Form fields */}
    </form>
  );
}
```

## 📁 File Upload Component

```typescript
// components/files/FileUpload.tsx
"use client";

import { useMutation } from "convex/react";
import { api } from "@/convex/_generated/api";
import { useState, useRef } from "react";

export function FileUpload({ folder }: { folder: string }) {
  const generateUploadUrl = useMutation(api.files.generateUploadUrl);
  const storeFile = useMutation(api.files.storeFile);
  const [isUploading, setIsUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    
    setIsUploading(true);
    setProgress(0);
    
    try {
      // Step 1: Get upload URL
      const uploadUrl = await generateUploadUrl();
      setProgress(33);
      
      // Step 2: Upload file
      const xhr = new XMLHttpRequest();
      
      xhr.upload.addEventListener("progress", (e) => {
        if (e.lengthComputable) {
          const percentComplete = (e.loaded / e.total) * 67 + 33;
          setProgress(percentComplete);
        }
      });
      
      await new Promise((resolve, reject) => {
        xhr.onload = () => {
          if (xhr.status === 200) {
            resolve(JSON.parse(xhr.responseText));
          } else {
            reject(new Error("Upload failed"));
          }
        };
        xhr.onerror = reject;
        
        xhr.open("POST", uploadUrl);
        xhr.setRequestHeader("Content-Type", file.type);
        xhr.send(file);
      });
      
      const { storageId } = JSON.parse(xhr.responseText);
      
      // Step 3: Store metadata
      await storeFile({
        storageId,
        folder,
        filename: file.name,
        mimeType: file.type,
        size: file.size,
      });
      
      setProgress(100);
      toast.success("File uploaded successfully");
      
      // Reset input
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    } catch (error) {
      console.error("Upload failed:", error);
      toast.error("Upload failed");
    } finally {
      setIsUploading(false);
      setProgress(0);
    }
  };
  
  return (
    <div className="border-2 border-dashed border-gray-300 rounded-lg p-6">
      <input
        ref={fileInputRef}
        type="file"
        onChange={handleUpload}
        disabled={isUploading}
        className="hidden"
        id="file-upload"
      />
      
      <label
        htmlFor="file-upload"
        className="cursor-pointer flex flex-col items-center"
      >
        <UploadIcon className="w-12 h-12 text-gray-400" />
        <span className="mt-2 text-sm text-gray-600">
          {isUploading ? "Uploading..." : "Click to upload"}
        </span>
      </label>
      
      {isUploading && (
        <div className="mt-4">
          <div className="bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
```

## 🎨 UI Components

### Data Table Component

```typescript
// components/ui/DataTable.tsx
"use client";

import { useQuery } from "convex/react";
import { api } from "@/convex/_generated/api";
import { useState } from "react";

interface Column {
  key: string;
  label: string;
  render?: (value: any, row: any) => React.ReactNode;
}

interface DataTableProps {
  query: any;
  args?: any;
  columns: Column[];
}

export function DataTable({ query, args = {}, columns }: DataTableProps) {
  const [page, setPage] = useState(0);
  const [pageSize, setPageSize] = useState(10);
  
  const data = useQuery(query, {
    ...args,
    offset: page * pageSize,
    limit: pageSize,
  });
  
  if (!data) {
    return <TableSkeleton />;
  }
  
  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            {columns.map((column) => (
              <th
                key={column.key}
                className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase"
              >
                {column.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          {data.items.map((row, index) => (
            <tr key={row._id || index}>
              {columns.map((column) => (
                <td key={column.key} className="px-6 py-4 whitespace-nowrap">
                  {column.render
                    ? column.render(row[column.key], row)
                    : row[column.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      
      <Pagination
        page={page}
        pageSize={pageSize}
        total={data.total}
        onPageChange={setPage}
        onPageSizeChange={setPageSize}
      />
    </div>
  );
}
```

### Real-time Chart

```typescript
// components/charts/RealtimeChart.tsx
"use client";

import { useQuery } from "convex/react";
import { api } from "@/convex/_generated/api";
import { Line } from "react-chartjs-2";
import { useEffect, useState } from "react";

export function RealtimeMetricsChart() {
  const metrics = useQuery(api.metrics.getRealtimeMetrics, {
    window: 60, // Last 60 minutes
  });
  
  const [chartData, setChartData] = useState({
    labels: [],
    datasets: [],
  });
  
  useEffect(() => {
    if (!metrics) return;
    
    setChartData({
      labels: metrics.timestamps.map(t => 
        new Date(t).toLocaleTimeString()
      ),
      datasets: [
        {
          label: "Active Users",
          data: metrics.activeUsers,
          borderColor: "rgb(59, 130, 246)",
          backgroundColor: "rgba(59, 130, 246, 0.1)",
        },
        {
          label: "API Requests",
          data: metrics.apiRequests,
          borderColor: "rgb(34, 197, 94)",
          backgroundColor: "rgba(34, 197, 94, 0.1)",
        },
      ],
    });
  }, [metrics]);
  
  return (
    <div className="bg-white p-6 rounded-lg shadow">
      <h3 className="text-lg font-semibold mb-4">Real-time Metrics</h3>
      <Line data={chartData} options={{ responsive: true }} />
    </div>
  );
}
```

## 🔄 Optimistic Updates

```typescript
// components/tasks/TaskList.tsx
"use client";

import { useMutation, useQuery } from "convex/react";
import { api } from "@/convex/_generated/api";
import { Id } from "@/convex/_generated/dataModel";

export function TaskList() {
  const tasks = useQuery(api.tasks.list);
  const updateTask = useMutation(api.tasks.update);
  const deleteTask = useMutation(api.tasks.delete);
  
  const handleToggle = async (taskId: Id<"tasks">, completed: boolean) => {
    // Optimistic update
    await updateTask({
      id: taskId,
      completed: !completed,
    });
  };
  
  const handleDelete = async (taskId: Id<"tasks">) => {
    // Optimistic delete with confirmation
    if (confirm("Delete this task?")) {
      await deleteTask({ id: taskId });
    }
  };
  
  return (
    <div className="space-y-2">
      {tasks?.map((task) => (
        <div key={task._id} className="flex items-center gap-2 p-2 border rounded">
          <input
            type="checkbox"
            checked={task.completed}
            onChange={() => handleToggle(task._id, task.completed)}
            className="rounded"
          />
          <span className={task.completed ? "line-through" : ""}>
            {task.title}
          </span>
          <button
            onClick={() => handleDelete(task._id)}
            className="ml-auto text-red-600 hover:text-red-800"
          >
            Delete
          </button>
        </div>
      ))}
    </div>
  );
}
```

## 🎯 Best Practices

### 1. Error Handling

```typescript
// lib/convex-utils.ts
import { ConvexError } from "convex/values";

export function useQueryWithError(query: any, args?: any) {
  const [error, setError] = useState<Error | null>(null);
  
  const data = useQuery(query, args);
  
  useEffect(() => {
    if (data instanceof ConvexError) {
      setError(data);
    }
  }, [data]);
  
  return { data, error };
}
```

### 2. Loading States

```typescript
// components/LoadingBoundary.tsx
export function LoadingBoundary({ 
  children, 
  fallback = <Spinner /> 
}: { 
  children: React.ReactNode;
  fallback?: React.ReactNode;
}) {
  const isLoading = useConvexLoading();
  
  if (isLoading) {
    return <>{fallback}</>;
  }
  
  return <>{children}</>;
}
```

### 3. Type Safety

```typescript
// lib/types.ts
import { Doc, Id } from "@/convex/_generated/dataModel";

export type Doctor = Doc<"doctors">;
export type User = Doc<"users">;
export type File = Doc<"files">;

export interface DoctorWithUser extends Doctor {
  user: User;
}
```

## 🔧 Deployment

### Build Configuration

```json
// package.json
{
  "scripts": {
    "dev": "npm run convex:dev & next dev",
    "build": "npm run convex:deploy && next build",
    "convex:dev": "convex dev",
    "convex:deploy": "convex deploy"
  }
}
```

### Production Environment

```env
# .env.production
NEXT_PUBLIC_CONVEX_URL=https://your-domain.com:3210
CONVEX_DEPLOY_URL=https://your-domain.com:3210
CONVEX_ADMIN_KEY=your-production-admin-key
```

## 📊 Performance Optimization

### 1. Query Caching

```typescript
// Use React Query for additional caching
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 60 * 1000, // 1 minute
      cacheTime: 5 * 60 * 1000, // 5 minutes
    },
  },
});
```

### 2. Lazy Loading

```typescript
// Lazy load heavy components
const DoctorProfile = lazy(() => import("@/components/DoctorProfile"));

<Suspense fallback={<ProfileSkeleton />}>
  <DoctorProfile id={doctorId} />
</Suspense>
```

### 3. Pagination

```typescript
// Implement cursor-based pagination
const { data, loadMore, status } = usePaginatedQuery(
  api.doctors.paginated,
  { limit: 20 },
  { initialNumItems: 20 }
);
```

## Next Steps

- Review [Database Schema](08_database_schema.md) for data models
- Check [API Reference](09_api_reference.md) for all endpoints
- See [Deployment Guide](10_deployment_guide.md) for production

---

[← Previous: Python Management](06_python_management.md) | [Back to Index](00_index.md) | [Next: Database Schema →](08_database_schema.md)
---

# Database Schema

## Overview

Complete database schema documentation for the self-hosted Convex backend, including all tables, relationships, indexes, and data types.

## 📊 Schema Overview


**[DIAGRAM - View in Mermaid-compatible viewer]**

```mermaid
erDiagram
    users ||--o{ authSessions : has
    users ||--o{ authAccounts : has
    users ||--o{ authRefreshTokens : through
    users ||--o{ profiles : has
    users ||--o{ doctors : is
    users ||--o{ files : owns
    users ||--o{ messages : sends
    
    authSessions ||--o{ authRefreshTokens : has
    authAccounts ||--o{ authVerifiers : has
    authAccounts ||--o{ authVerificationCodes : has
    
    doctors ||--o{ appointments : manages
    doctors ||--o{ prescriptions : writes
    doctors ||--o{ patientRecords : creates
    
    files ||--o{ fileVersions : has
    files ||--o{ fileTags : has
    files ||--o{ fileShares : has
    
    appointments ||--o{ appointmentReminders : has
    prescriptions ||--o{ medications : contains
```

## 📋 Core Tables

### users

Primary user table containing authentication and basic profile information.

```typescript
// convex/schema.ts
users: defineTable({
  // Identity
  email: v.optional(v.string()),
  name: v.optional(v.string()),
  phone: v.optional(v.string()),
  
  // Verification
  emailVerificationTime: v.optional(v.number()),
  phoneVerificationTime: v.optional(v.number()),
  
  // Auth flags
  isAnonymous: v.optional(v.boolean()),
  
  // Profile
  avatarUrl: v.optional(v.string()),
  bio: v.optional(v.string()),
  dateOfBirth: v.optional(v.string()),
  gender: v.optional(v.string()),
  address: v.optional(v.object({
    street: v.string(),
    city: v.string(),
    state: v.string(),
    zipCode: v.string(),
    country: v.string(),
  })),
  
  // Metadata
  createdAt: v.optional(v.number()),
  updatedAt: v.optional(v.number()),
  lastLoginAt: v.optional(v.number()),
  status: v.optional(v.union(
    v.literal("active"),
    v.literal("suspended"),
    v.literal("deleted")
  )),
})
.index("by_email", ["email"])
.index("by_phone", ["phone"])
.index("by_status", ["status"])
.index("by_created", ["createdAt"]),
```

### doctors

Medical professional profiles linked to user accounts.

```typescript
doctors: defineTable({
  // Relationship
  userId: v.id("users"),
  
  // Professional Info
  licenseNumber: v.string(),
  specialty: v.string(),
  subSpecialties: v.optional(v.array(v.string())),
  yearsOfExperience: v.number(),
  
  // Education
  education: v.string(),
  medicalSchool: v.string(),
  graduationYear: v.number(),
  residency: v.optional(v.string()),
  fellowship: v.optional(v.string()),
  
  // Certifications
  certifications: v.array(v.string()),
  boardCertifications: v.optional(v.array(v.object({
    board: v.string(),
    specialty: v.string(),
    year: v.number(),
    expiry: v.optional(v.number()),
  }))),
  
  // Practice Info
  hospitalAffiliation: v.string(),
  clinicAddress: v.optional(v.object({
    name: v.string(),
    street: v.string(),
    city: v.string(),
    state: v.string(),
    zipCode: v.string(),
  })),
  
  // Availability
  acceptingPatients: v.boolean(),
  consultationFee: v.number(),
  insuranceAccepted: v.optional(v.array(v.string())),
  languages: v.array(v.string()),
  
  // Schedule
  availability: v.object({
    monday: v.optional(v.string()),
    tuesday: v.optional(v.string()),
    wednesday: v.optional(v.string()),
    thursday: v.optional(v.string()),
    friday: v.optional(v.string()),
    saturday: v.optional(v.string()),
    sunday: v.optional(v.string()),
  }),
  
  // Professional Summary
  bio: v.string(),
  specialInterests: v.optional(v.array(v.string())),
  publications: v.optional(v.array(v.string())),
  awards: v.optional(v.array(v.string())),
  
  // Ratings
  rating: v.number(),
  reviewCount: v.number(),
  
  // Metadata
  verifiedAt: v.optional(v.number()),
  profileCompleteness: v.optional(v.number()),
})
.index("by_user", ["userId"])
.index("by_specialty", ["specialty"])
.index("by_accepting", ["acceptingPatients"])
.index("by_rating", ["rating"])
.index("by_hospital", ["hospitalAffiliation"]),
```

## 🔐 Authentication Tables

### authSessions

Active user sessions.

```typescript
authSessions: defineTable({
  userId: v.id("users"),
  sessionToken: v.optional(v.string()),
  expirationTime: v.number(),
  
  // Session info
  ipAddress: v.optional(v.string()),
  userAgent: v.optional(v.string()),
  deviceId: v.optional(v.string()),
  deviceName: v.optional(v.string()),
  
  // Metadata
  createdAt: v.number(),
  lastActivityAt: v.optional(v.number()),
})
.index("by_user", ["userId"])
.index("by_token", ["sessionToken"])
.index("by_expiration", ["expirationTime"]),
```

### authAccounts

External authentication provider accounts.

```typescript
authAccounts: defineTable({
  userId: v.id("users"),
  provider: v.string(),
  providerAccountId: v.string(),
  
  // Provider data
  accessToken: v.optional(v.string()),
  refreshToken: v.optional(v.string()),
  expiresAt: v.optional(v.number()),
  tokenType: v.optional(v.string()),
  scope: v.optional(v.string()),
  
  // Verification
  emailVerified: v.optional(v.boolean()),
  phoneVerified: v.optional(v.boolean()),
  
  // Metadata
  createdAt: v.number(),
  updatedAt: v.number(),
})
.index("by_user", ["userId"])
.index("by_provider", ["provider", "providerAccountId"]),
```

### authRefreshTokens

Refresh tokens for session management.

```typescript
authRefreshTokens: defineTable({
  sessionId: v.id("authSessions"),
  token: v.string(),
  expirationTime: v.number(),
  
  // Usage tracking
  usedAt: v.optional(v.number()),
  revokedAt: v.optional(v.number()),
  
  // Metadata
  createdAt: v.number(),
})
.index("by_session", ["sessionId"])
.index("by_token", ["token"])
.index("by_expiration", ["expirationTime"]),
```

### authVerificationCodes

Email/SMS verification codes.

```typescript
authVerificationCodes: defineTable({
  accountId: v.id("authAccounts"),
  code: v.string(),
  type: v.union(v.literal("email"), v.literal("phone")),
  
  // Target
  emailToVerify: v.optional(v.string()),
  phoneToVerify: v.optional(v.string()),
  
  // Expiration
  expirationTime: v.number(),
  attempts: v.number(),
  
  // Status
  verifiedAt: v.optional(v.number()),
  
  // Metadata
  createdAt: v.number(),
})
.index("by_account", ["accountId"])
.index("by_code", ["code"])
.index("by_expiration", ["expirationTime"]),
```

### authLogs

Audit log for all authentication events.

```typescript
authLogs: defineTable({
  action: v.string(),
  userId: v.optional(v.id("users")),
  sessionId: v.optional(v.id("authSessions")),
  
  // Request info
  ipAddress: v.optional(v.string()),
  userAgent: v.optional(v.string()),
  
  // Result
  success: v.boolean(),
  error: v.optional(v.string()),
  
  // Additional data
  metadata: v.optional(v.any()),
  
  // Timestamp
  timestamp: v.number(),
})
.index("by_user", ["userId"])
.index("by_action", ["action"])
.index("by_timestamp", ["timestamp"])
.index("by_success", ["success"]),
```

## 📁 File Storage Tables

### files

File metadata and storage references.

```typescript
files: defineTable({
  // Storage
  storageId: v.string(),
  folder: v.string(),
  
  // Ownership
  userId: v.id("users"),
  
  // File info
  filename: v.string(),
  originalName: v.string(),
  mimeType: v.string(),
  size: v.number(),
  
  // Metadata
  description: v.optional(v.string()),
  isPublic: v.boolean(),
  metadata: v.optional(v.any()),
  
  // Medical specific
  patientId: v.optional(v.id("users")),
  category: v.optional(v.union(
    v.literal("medical-record"),
    v.literal("lab-result"),
    v.literal("prescription"),
    v.literal("imaging"),
    v.literal("insurance"),
    v.literal("consent-form"),
    v.literal("report"),
    v.literal("certificate"),
    v.literal("other")
  )),
  
  // Timestamps
  uploadedAt: v.number(),
  lastModified: v.number(),
  lastAccessedAt: v.optional(v.number()),
})
.index("by_user", ["userId"])
.index("by_folder", ["folder"])
.index("by_user_folder", ["userId", "folder"])
.index("by_storage", ["storageId"])
.index("by_patient", ["patientId"])
.index("by_category", ["category"]),
```

### fileVersions

Version history for files.

```typescript
fileVersions: defineTable({
  fileId: v.id("files"),
  storageId: v.string(),
  version: v.number(),
  
  // Change tracking
  uploadedAt: v.number(),
  uploadedBy: v.id("users"),
  changeLog: v.string(),
  
  // Size tracking
  size: v.number(),
  sizeDelta: v.number(),
})
.index("by_file", ["fileId"])
.index("by_version", ["fileId", "version"]),
```

### fileTags

Tagging system for files.

```typescript
fileTags: defineTable({
  fileId: v.id("files"),
  tag: v.string(),
  
  // Metadata
  addedAt: v.number(),
  addedBy: v.id("users"),
})
.index("by_file", ["fileId"])
.index("by_tag", ["tag"])
.index("by_file_tag", ["fileId", "tag"]),
```

## 🏥 Medical Tables

### appointments

Patient appointments with doctors.

```typescript
appointments: defineTable({
  // Participants
  doctorId: v.id("doctors"),
  patientId: v.id("users"),
  
  // Schedule
  scheduledAt: v.number(),
  duration: v.number(), // minutes
  
  // Type
  type: v.union(
    v.literal("consultation"),
    v.literal("follow-up"),
    v.literal("procedure"),
    v.literal("emergency"),
    v.literal("telemedicine")
  ),
  
  // Status
  status: v.union(
    v.literal("scheduled"),
    v.literal("confirmed"),
    v.literal("in-progress"),
    v.literal("completed"),
    v.literal("cancelled"),
    v.literal("no-show")
  ),
  
  // Details
  reason: v.string(),
  notes: v.optional(v.string()),
  symptoms: v.optional(v.array(v.string())),
  
  // Location
  location: v.optional(v.union(
    v.literal("clinic"),
    v.literal("hospital"),
    v.literal("online"),
    v.literal("home-visit")
  )),
  roomNumber: v.optional(v.string()),
  
  // Metadata
  createdAt: v.number(),
  updatedAt: v.number(),
  confirmedAt: v.optional(v.number()),
  completedAt: v.optional(v.number()),
  cancelledAt: v.optional(v.number()),
  cancellationReason: v.optional(v.string()),
})
.index("by_doctor", ["doctorId"])
.index("by_patient", ["patientId"])
.index("by_scheduled", ["scheduledAt"])
.index("by_status", ["status"])
.index("by_doctor_date", ["doctorId", "scheduledAt"]),
```

### prescriptions

Medical prescriptions issued by doctors.

```typescript
prescriptions: defineTable({
  // Participants
  doctorId: v.id("doctors"),
  patientId: v.id("users"),
  appointmentId: v.optional(v.id("appointments")),
  
  // Prescription details
  prescriptionNumber: v.string(),
  dateIssued: v.number(),
  validUntil: v.number(),
  
  // Status
  status: v.union(
    v.literal("active"),
    v.literal("filled"),
    v.literal("partially-filled"),
    v.literal("expired"),
    v.literal("cancelled")
  ),
  
  // Pharmacy
  pharmacyId: v.optional(v.string()),
  pharmacyName: v.optional(v.string()),
  filledAt: v.optional(v.number()),
  
  // Notes
  instructions: v.string(),
  notes: v.optional(v.string()),
  
  // Metadata
  createdAt: v.number(),
  updatedAt: v.number(),
})
.index("by_doctor", ["doctorId"])
.index("by_patient", ["patientId"])
.index("by_appointment", ["appointmentId"])
.index("by_status", ["status"])
.index("by_number", ["prescriptionNumber"]),
```

### medications

Individual medications in prescriptions.

```typescript
medications: defineTable({
  prescriptionId: v.id("prescriptions"),
  
  // Drug info
  name: v.string(),
  genericName: v.optional(v.string()),
  strength: v.string(),
  form: v.string(), // tablet, capsule, liquid, etc.
  
  // Dosage
  dosage: v.string(),
  frequency: v.string(),
  duration: v.string(),
  quantity: v.number(),
  
  // Instructions
  instructions: v.string(),
  withFood: v.optional(v.boolean()),
  warnings: v.optional(v.array(v.string())),
  
  // Refills
  refills: v.number(),
  refillsRemaining: v.number(),
  
  // Substitution
  allowGeneric: v.boolean(),
})
.index("by_prescription", ["prescriptionId"])
.index("by_name", ["name"]),
```

## 📊 Analytics Tables

### systemStats

System-wide statistics and metrics.

```typescript
systemStats: defineTable({
  // Metrics
  userCount: v.number(),
  doctorCount: v.number(),
  fileCount: v.number(),
  appointmentCount: v.number(),
  sessionCount: v.number(),
  
  // Storage
  totalStorageBytes: v.number(),
  
  // Activity
  dailyActiveUsers: v.number(),
  weeklyActiveUsers: v.number(),
  monthlyActiveUsers: v.number(),
  
  // Timestamp
  timestamp: v.number(),
  date: v.string(), // YYYY-MM-DD
})
.index("by_date", ["date"])
.index("by_timestamp", ["timestamp"]),
```

### userActivity

User activity tracking.

```typescript
userActivity: defineTable({
  userId: v.id("users"),
  action: v.string(),
  
  // Context
  entityType: v.optional(v.string()),
  entityId: v.optional(v.string()),
  
  // Metadata
  metadata: v.optional(v.any()),
  
  // Request info
  ipAddress: v.optional(v.string()),
  userAgent: v.optional(v.string()),
  
  // Timestamp
  timestamp: v.number(),
})
.index("by_user", ["userId"])
.index("by_action", ["action"])
.index("by_timestamp", ["timestamp"])
.index("by_user_time", ["userId", "timestamp"]),
```

## 🔄 Migration Guide

### Schema Updates

```typescript
// migrations/add_new_field.ts
import { internalMutation } from "../_generated/server";

export const addFieldToUsers = internalMutation({
  handler: async (ctx) => {
    const users = await ctx.db.query("users").collect();
    
    for (const user of users) {
      await ctx.db.patch(user._id, {
        newField: "default_value",
      });
    }
    
    return { migrated: users.length };
  },
});
```

### Data Validation

```typescript
// utils/validation.ts
import { ConvexError } from "convex/values";

export function validateEmail(email: string): boolean {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(email)) {
    throw new ConvexError("Invalid email format");
  }
  return true;
}

export function validatePhone(phone: string): boolean {
  const phoneRegex = /^\+?[1-9]\d{1,14}$/;
  if (!phoneRegex.test(phone)) {
    throw new ConvexError("Invalid phone format");
  }
  return true;
}
```

## 📈 Index Optimization

### Query Performance

```typescript
// Optimized queries using indexes

// Fast user lookup by email
const user = await ctx.db
  .query("users")
  .withIndex("by_email", (q) => q.eq("email", email))
  .unique();

// Fast doctor search by specialty
const doctors = await ctx.db
  .query("doctors")
  .withIndex("by_specialty", (q) => q.eq("specialty", specialty))
  .filter((q) => q.eq(q.field("acceptingPatients"), true))
  .take(10);

// Fast file retrieval by folder
const files = await ctx.db
  .query("files")
  .withIndex("by_user_folder", (q) =>
    q.eq("userId", userId).eq("folder", folder)
  )
  .order("desc")
  .take(50);
```

## 🔒 Security Considerations

1. **PII Protection**: Encrypt sensitive fields
2. **Access Control**: Implement row-level security
3. **Audit Logging**: Track all data modifications
4. **Data Retention**: Implement deletion policies
5. **Backup Strategy**: Regular automated backups

## Next Steps

- Review [API Reference](09_api_reference.md) for CRUD operations
- Check [Deployment Guide](10_deployment_guide.md) for production
- See [Troubleshooting](11_troubleshooting.md) for common issues

---

[← Previous: NextJS Integration](07_nextjs_integration.md) | [Back to Index](00_index.md) | [Next: API Reference →](09_api_reference.md)
---

# API Reference

## Overview

Complete API reference for all Convex functions including queries, mutations, actions, and internal functions.

## 🔌 API Endpoints

### Base URLs

| Environment | URL |
|------------|-----|
| Backend API | http://127.0.0.1:3210 |
| HTTP Actions | http://127.0.0.1:3211 |
| Dashboard | http://localhost:6791 |
| WebSocket | ws://127.0.0.1:3210 |

### Authentication Headers

```http
POST /api/query
Content-Type: application/json
Convex-Client: your-client-id

{
  "path": "function:name",
  "args": {},
  "adminKey": "convex-self-hosted|..."
}
```

## 📖 User Management

### users:create

Create a new user account.

```typescript
// Mutation
users:create

// Arguments
{
  email: string;
  password: string;
  name?: string;
  phone?: string;
}

// Returns
{
  id: Id<"users">;
  email: string;
  name?: string;
  createdAt: number;
}

// Example
const user = await mutation("users:create", {
  email: "john@example.com",
  password: "secure123",
  name: "John Doe"
});
```

### users:get

Get user by ID.

```typescript
// Query
users:get

// Arguments
{
  userId: Id<"users">;
}

// Returns
{
  _id: Id<"users">;
  email?: string;
  name?: string;
  phone?: string;
  emailVerificationTime?: number;
  phoneVerificationTime?: number;
  isAnonymous?: boolean;
  createdAt?: number;
}
```

### users:list

List all users with pagination.

```typescript
// Query
users:list

// Arguments
{
  limit?: number;  // Default: 50
  offset?: number; // Default: 0
  filter?: {
    status?: "active" | "suspended" | "deleted";
    isAnonymous?: boolean;
    verified?: boolean;
  };
  sort?: "createdAt" | "name" | "email";
  order?: "asc" | "desc";
}

// Returns
{
  items: User[];
  total: number;
  hasMore: boolean;
}
```

### users:update

Update user profile.

```typescript
// Mutation
users:update

// Arguments
{
  userId: Id<"users">;
  updates: {
    name?: string;
    phone?: string;
    bio?: string;
    avatarUrl?: string;
    address?: {
      street: string;
      city: string;
      state: string;
      zipCode: string;
      country: string;
    };
  };
}

// Returns
{
  success: boolean;
  user: User;
}
```

### users:delete

Soft delete a user account.

```typescript
// Mutation
users:delete

// Arguments
{
  userId: Id<"users">;
  reason?: string;
}

// Returns
{
  success: boolean;
  deletedAt: number;
}
```

### users:getCurrentUser

Get currently authenticated user.

```typescript
// Query
users:getCurrentUser

// Arguments
{} // No arguments needed

// Returns
User | null
```

## 🔐 Authentication

### auth:signUp

Register a new user account.

```typescript
// Mutation
auth:signUp

// Arguments
{
  email: string;
  password: string;
  name?: string;
  phone?: string;
}

// Returns
{
  userId: Id<"users">;
  sessionId: Id<"authSessions">;
  jwt: string;
  refreshToken: string;
}
```

### auth:signIn

Sign in with credentials.

```typescript
// Mutation
auth:signIn

// Arguments
{
  email: string;
  password: string;
}

// Returns
{
  sessionId: Id<"authSessions">;
  jwt: string;
  refreshToken: string;
  user: User;
}
```

### auth:signOut

Sign out and invalidate session.

```typescript
// Mutation
auth:signOut

// Arguments
{
  sessionId?: Id<"authSessions">; // Current session if not provided
}

// Returns
{
  success: boolean;
}
```

### auth:refreshSession

Refresh authentication tokens.

```typescript
// Mutation
auth:refreshSession

// Arguments
{
  refreshToken: string;
}

// Returns
{
  jwt: string;
  refreshToken: string;
  expiresIn: number;
}
```

### auth:verifyEmail

Verify email with code.

```typescript
// Mutation
auth:verifyEmail

// Arguments
{
  code: string;
  email?: string;
}

// Returns
{
  success: boolean;
  verifiedAt: number;
}
```

### auth:sendVerificationCode

Send verification code via email/SMS.

```typescript
// Mutation
auth:sendVerificationCode

// Arguments
{
  type: "email" | "phone";
  target: string; // Email or phone number
}

// Returns
{
  success: boolean;
  expiresIn: number; // Seconds
}
```

## 🏥 Doctor Management

### doctors:create

Create doctor profile.

```typescript
// Mutation
doctors:create

// Arguments
{
  userId: Id<"users">;
  licenseNumber: string;
  specialty: string;
  yearsOfExperience: number;
  education: string;
  certifications: string[];
  languages: string[];
  hospitalAffiliation: string;
  acceptingPatients: boolean;
  consultationFee: number;
  availability: {
    monday?: string;
    tuesday?: string;
    wednesday?: string;
    thursday?: string;
    friday?: string;
    saturday?: string;
    sunday?: string;
  };
  bio: string;
}

// Returns
{
  id: Id<"doctors">;
  userId: Id<"users">;
  // ... all doctor fields
}
```

### doctors:list

List doctors with filters.

```typescript
// Query
doctors:list

// Arguments
{
  limit?: number;
  offset?: number;
  filters?: {
    specialty?: string;
    acceptingPatients?: boolean;
    minRating?: number;
    hospital?: string;
    language?: string;
  };
  sort?: "rating" | "experience" | "fee" | "name";
  order?: "asc" | "desc";
}

// Returns
{
  items: Doctor[];
  total: number;
  hasMore: boolean;
}
```

### doctors:search

Search doctors by query.

```typescript
// Query
doctors:search

// Arguments
{
  query: string;
  limit?: number;
  filters?: {
    specialty?: string;
    location?: string;
    insurance?: string;
  };
}

// Returns
{
  results: Doctor[];
  total: number;
  suggestions: string[];
}
```

### doctors:getByUserId

Get doctor profile by user ID.

```typescript
// Query
doctors:getByUserId

// Arguments
{
  userId: Id<"users">;
}

// Returns
Doctor | null
```

### doctors:updateAvailability

Update doctor availability.

```typescript
// Mutation
doctors:updateAvailability

// Arguments
{
  doctorId: Id<"doctors">;
  availability: {
    monday?: string;
    tuesday?: string;
    wednesday?: string;
    thursday?: string;
    friday?: string;
    saturday?: string;
    sunday?: string;
  };
}

// Returns
{
  success: boolean;
  availability: object;
}
```

## 📁 File Storage

### files:generateUploadUrl

Generate URL for file upload.

```typescript
// Mutation
files:generateUploadUrl

// Arguments
{} // No arguments

// Returns
{
  url: string;
  expires: number;
}
```

### files:storeFile

Store file metadata after upload.

```typescript
// Mutation
files:storeFile

// Arguments
{
  storageId: string;
  folder: string;
  filename: string;
  mimeType: string;
  size: number;
  description?: string;
  tags?: string[];
  patientId?: Id<"users">;
  category?: string;
}

// Returns
{
  id: Id<"files">;
  storageId: string;
  url: string;
}
```

### files:getFile

Get file by ID.

```typescript
// Query
files:getFile

// Arguments
{
  fileId: Id<"files">;
}

// Returns
{
  _id: Id<"files">;
  filename: string;
  url: string;
  size: number;
  mimeType: string;
  // ... other fields
}
```

### files:getFilesByFolder

Get files in a folder.

```typescript
// Query
files:getFilesByFolder

// Arguments
{
  folder: string;
  limit?: number;
  offset?: number;
  sort?: "name" | "date" | "size";
  order?: "asc" | "desc";
}

// Returns
{
  items: File[];
  total: number;
  totalSize: number;
}
```

### files:deleteFile

Delete a file.

```typescript
// Mutation
files:deleteFile

// Arguments
{
  fileId: Id<"files">;
}

// Returns
{
  success: boolean;
  deletedAt: number;
}
```

### files:shareFile

Share file with another user.

```typescript
// Mutation
files:shareFile

// Arguments
{
  fileId: Id<"files">;
  shareWith: Id<"users"> | string; // User ID or email
  permission: "view" | "edit";
  expiresIn?: number; // Hours
}

// Returns
{
  shareId: Id<"fileShares">;
  shareUrl: string;
  expiresAt?: number;
}
```

## ⏰ Scheduled Functions

### permanentScheduled:createPermanentScheduledTasks

Create long-duration scheduled tasks.

```typescript
// Mutation
permanentScheduled:createPermanentScheduledTasks

// Arguments
{} // No arguments

// Returns
{
  message: string;
  tasks: Array<{
    name: string;
    id: string;
    runsIn: string;
  }>;
}
```

### permanentScheduled:createDelayedTasks

Create short-duration delayed tasks.

```typescript
// Mutation
permanentScheduled:createDelayedTasks

// Arguments
{} // No arguments

// Returns
{
  message: string;
  tasks: Array<{
    name: string;
    id: string;
    delay: string;
  }>;
}
```

### permanentScheduled:getScheduledFunctions

Query scheduled functions.

```typescript
// Query
permanentScheduled:getScheduledFunctions

// Arguments
{
  limit?: number;
  state?: "pending" | "running" | "completed" | "failed";
}

// Returns
{
  total: number;
  functions: Array<{
    id: string;
    functionName: string;
    scheduledTime: number;
    state: string;
    args: any;
  }>;
}
```

### permanentScheduled:cancelScheduledFunction

Cancel a scheduled function.

```typescript
// Mutation
permanentScheduled:cancelScheduledFunction

// Arguments
{
  functionId: string;
}

// Returns
{
  cancelled: boolean;
}
```

## 📊 Analytics & Monitoring

### stats:getDashboardStats

Get dashboard statistics.

```typescript
// Query
stats:getDashboardStats

// Arguments
{} // No arguments

// Returns
{
  userCount: number;
  doctorCount: number;
  fileCount: number;
  appointmentCount: number;
  activeSessionCount: number;
  totalStorage: number;
  todayActivity: {
    newUsers: number;
    logins: number;
    filesUploaded: number;
  };
}
```

### metrics:getRealtimeMetrics

Get real-time metrics.

```typescript
// Query
metrics:getRealtimeMetrics

// Arguments
{
  window: number; // Minutes (e.g., 60 for last hour)
  interval?: number; // Data point interval in minutes
}

// Returns
{
  timestamps: number[];
  activeUsers: number[];
  apiRequests: number[];
  errorRate: number[];
  avgResponseTime: number[];
}
```

### authLogs:getRecent

Get recent authentication logs.

```typescript
// Query
authLogs:getRecent

// Arguments
{
  limit?: number;
  userId?: Id<"users">;
  action?: string;
  success?: boolean;
}

// Returns
Array<{
  _id: Id<"authLogs">;
  action: string;
  userId?: Id<"users">;
  timestamp: number;
  success: boolean;
  error?: string;
  metadata?: any;
}>
```

### authLogs:getByAction

Get logs by action type.

```typescript
// Query
authLogs:getByAction

// Arguments
{
  action: string;
  limit?: number;
  since?: number; // Timestamp
}

// Returns
{
  logs: AuthLog[];
  total: number;
}
```

## 🏥 Medical Operations

### appointments:create

Create an appointment.

```typescript
// Mutation
appointments:create

// Arguments
{
  doctorId: Id<"doctors">;
  patientId: Id<"users">;
  scheduledAt: number;
  duration: number; // minutes
  type: "consultation" | "follow-up" | "procedure" | "emergency" | "telemedicine";
  reason: string;
  symptoms?: string[];
  location?: "clinic" | "hospital" | "online" | "home-visit";
}

// Returns
{
  id: Id<"appointments">;
  confirmationCode: string;
  // ... appointment details
}
```

### appointments:list

List appointments.

```typescript
// Query
appointments:list

// Arguments
{
  doctorId?: Id<"doctors">;
  patientId?: Id<"users">;
  status?: "scheduled" | "confirmed" | "completed" | "cancelled";
  from?: number; // Start date timestamp
  to?: number; // End date timestamp
  limit?: number;
}

// Returns
{
  items: Appointment[];
  total: number;
}
```

### prescriptions:create

Create a prescription.

```typescript
// Mutation
prescriptions:create

// Arguments
{
  doctorId: Id<"doctors">;
  patientId: Id<"users">;
  appointmentId?: Id<"appointments">;
  medications: Array<{
    name: string;
    strength: string;
    dosage: string;
    frequency: string;
    duration: string;
    quantity: number;
    instructions: string;
    refills: number;
  }>;
  instructions: string;
  validUntil: number;
}

// Returns
{
  id: Id<"prescriptions">;
  prescriptionNumber: string;
  // ... prescription details
}
```

## 🔧 System Administration

### system:checkAdminKey

Verify admin key validity.

```typescript
// Query
system:checkAdminKey

// Arguments
{} // Admin key passed in request

// Returns
{
  valid: boolean;
  instanceName?: string;
}
```

### system:getVersion

Get system version information.

```typescript
// Query
system:getVersion

// Arguments
{} // No arguments

// Returns
{
  version: string;
  buildDate: string;
  features: string[];
}
```

### system:runMaintenance

Run system maintenance tasks.

```typescript
// Action
system:runMaintenance

// Arguments
{
  tasks: Array<"cleanup" | "optimize" | "backup" | "vacuum">;
  dryRun?: boolean;
}

// Returns
{
  success: boolean;
  tasksCompleted: string[];
  duration: number; // milliseconds
  report: object;
}
```

## 🐍 Python Client Usage

### Basic Example

```python
from convex_manager import ConvexManager

# Initialize client
manager = ConvexManager()

# Query
users = manager.query("users:list", {"limit": 10})

# Mutation
user = manager.mutation("users:create", {
    "email": "test@example.com",
    "password": "secure123",
    "name": "Test User"
})

# Action
result = manager.action("system:runMaintenance", {
    "tasks": ["cleanup"],
    "dryRun": True
})
```

### Error Handling

```python
try:
    result = manager.mutation("users:create", data)
except Exception as e:
    print(f"Error: {e}")
    # Handle error
```

## 🔄 WebSocket Subscriptions

### JavaScript Client

```javascript
import { ConvexReactClient } from "convex/react";

const client = new ConvexReactClient(process.env.NEXT_PUBLIC_CONVEX_URL);

// Subscribe to real-time updates
const unsubscribe = client.onUpdate(
  api.users.list,
  { limit: 10 },
  (data) => {
    console.log("Users updated:", data);
  }
);

// Cleanup
unsubscribe();
```

## 📝 Response Formats

### Success Response

```json
{
  "status": "success",
  "value": {
    // Function return value
  }
}
```

### Error Response

```json
{
  "status": "error",
  "error": {
    "message": "Error description",
    "code": "ERROR_CODE",
    "details": {}
  }
}
```

## 🔒 Rate Limiting

| Endpoint Type | Rate Limit |
|--------------|------------|
| Query | 1000 req/min |
| Mutation | 500 req/min |
| Action | 100 req/min |
| File Upload | 50 req/min |

## Next Steps

- Review [Deployment Guide](10_deployment_guide.md) for production
- Check [Troubleshooting](11_troubleshooting.md) for error handling
- See [Database Schema](08_database_schema.md) for data models

---

[← Previous: Database Schema](08_database_schema.md) | [Back to Index](00_index.md) | [Next: Deployment Guide →](10_deployment_guide.md)
---

# Deployment Guide

## Overview

Complete guide for deploying the self-hosted Convex backend to production environments, including cloud providers, scaling strategies, and security best practices.

## 🚀 Deployment Options


**[DIAGRAM - View in Mermaid-compatible viewer]**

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
---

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