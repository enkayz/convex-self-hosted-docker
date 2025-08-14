#!/bin/bash

# Script to generate Convex admin key after initial startup
# This script should be run after the backend container is running

echo "Generating Convex Admin Key..."
echo "================================"
echo ""

# Check if Docker Compose is running
if ! docker ps --format "table {{.Names}}" | grep -q "convex-backend"; then
    echo "Error: Convex backend container is not running."
    echo "Please start the containers first with: docker compose up -d"
    exit 1
fi

# Generate the admin key
echo "Running admin key generation..."
ADMIN_KEY=$(docker compose exec -T backend bash -c 'source ./read_credentials.sh && ./generate_key "$INSTANCE_NAME" "$INSTANCE_SECRET"' 2>/dev/null | grep "convex-self-hosted" | head -1)

if [ $? -eq 0 ] && [ ! -z "$ADMIN_KEY" ]; then
    echo "Admin key generated successfully!"
    echo ""
    echo "Your admin key is:"
    echo "==================="
    echo "$ADMIN_KEY"
    echo "==================="
    echo ""
    echo "Next steps:"
    echo "1. Copy the admin key above"
    echo "2. Update the CONVEX_SELF_HOSTED_ADMIN_KEY value in your .env file"
    echo "3. Restart the containers: docker compose restart"
    echo ""
    echo "For your application's .env.local file, add:"
    echo "CONVEX_SELF_HOSTED_URL='http://127.0.0.1:3210'"
    echo "CONVEX_SELF_HOSTED_ADMIN_KEY='$ADMIN_KEY'"
else
    echo "Error: Failed to generate admin key."
    echo "Please check that the backend container is healthy and try again."
    exit 1
fi