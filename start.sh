#!/bin/bash

# Convex Backend Startup Script
# ==============================

echo "Starting Convex Backend Stack..."
echo "================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "Error: Docker is not running. Please start Docker Desktop first."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Error: .env file not found. Please create it from .env.example"
    exit 1
fi

# Start the services
echo "Starting services..."
docker compose up -d

# Wait for backend to be healthy
echo ""
echo "Waiting for backend to be healthy..."
MAX_RETRIES=30
RETRY_COUNT=0

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if docker compose ps | grep -q "convex-backend.*healthy"; then
        echo "✓ Backend is healthy!"
        break
    fi
    echo -n "."
    sleep 2
    RETRY_COUNT=$((RETRY_COUNT + 1))
done

if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
    echo ""
    echo "Error: Backend failed to become healthy after 60 seconds"
    echo "Check logs with: docker compose logs backend"
    exit 1
fi

echo ""
echo "✓ Convex backend stack is running!"
echo ""
echo "Services available at:"
echo "  - Backend API: http://localhost:3210"
echo "  - HTTP Actions: http://localhost:3211"
echo "  - Dashboard: http://localhost:6791"
echo ""

# Check if admin key is configured
if grep -q "^CONVEX_SELF_HOSTED_ADMIN_KEY=$" .env || grep -q "^CONVEX_SELF_HOSTED_ADMIN_KEY=\s*$" .env; then
    echo "⚠️  Admin key not configured!"
    echo ""
    echo "To generate an admin key, run:"
    echo "  ./generate_admin_key.sh"
    echo ""
fi

echo "To view logs: docker compose logs -f"
echo "To stop: docker compose down"