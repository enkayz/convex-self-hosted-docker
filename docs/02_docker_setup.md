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