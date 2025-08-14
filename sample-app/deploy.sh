#!/bin/bash

# Load environment variables
export CONVEX_SELF_HOSTED_URL='http://127.0.0.1:3210'
export CONVEX_SELF_HOSTED_ADMIN_KEY='convex-self-hosted|01a72e02e72d93f097e9bc1fee0ef4612276f9a9b019178c8bedaa3ed8ac83dc6b2e1da45f'

echo "Deploying Convex app to self-hosted backend..."
echo "URL: $CONVEX_SELF_HOSTED_URL"
echo ""

# Deploy with explicit parameters
npx convex deploy \
  --url "$CONVEX_SELF_HOSTED_URL" \
  --admin-key "$CONVEX_SELF_HOSTED_ADMIN_KEY" \
  --yes

echo ""
echo "Deployment complete! Check the dashboard at http://localhost:6791"