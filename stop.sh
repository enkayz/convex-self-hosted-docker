#!/bin/bash

# Convex Backend Stop Script
# ==========================

echo "Stopping Convex Backend Stack..."
echo "================================"
echo ""

# Stop and remove containers
docker compose down

echo ""
echo "✓ Convex backend stack stopped"
echo ""
echo "Note: Data is preserved in Docker volumes"
echo "To remove all data, run: docker compose down -v"