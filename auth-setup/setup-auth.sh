#!/bin/bash

# Convex Auth Setup Script for Self-Hosted Instance
# ==================================================

echo "Setting up Convex Auth for self-hosted instance..."
echo "=================================================="
echo ""

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "Error: Node.js is not installed. Please install Node.js first."
    exit 1
fi

# Install dependencies
echo "Installing dependencies..."
npm install

# Generate JWT keys
echo ""
echo "Generating JWT keys in PKCS8 format..."
echo ""
node generateKeys.mjs

echo ""
echo "=================================================="
echo "✅ Auth setup complete!"
echo ""
echo "To use Convex Auth in your application:"
echo "1. Copy the JWT_PRIVATE_KEY and JWKS values to your .env file"
echo "2. Configure your Convex application with auth.config.ts"
echo "3. Set SITE_URL environment variable for your application"
echo "4. Restart Docker containers to apply changes"