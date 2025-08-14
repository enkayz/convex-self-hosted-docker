#!/bin/bash

# Redirect to uv setup script
# ============================

echo "Redirecting to uv-based setup..."
echo ""

# Check if setup-uv.sh exists and run it
if [ -f "setup-uv.sh" ]; then
    ./setup-uv.sh
else
    echo "Error: setup-uv.sh not found"
    echo "Using fallback Python venv setup..."
    
    # Fallback to traditional venv if uv setup not available
    if [ ! -d "venv" ]; then
        python3 -m venv venv
    fi
    source venv/bin/activate
    pip install -q --upgrade pip
    pip install -q requests python-dotenv "python-jose[cryptography]"
    
    echo "✅ Fallback setup complete"
    echo "Activate with: source venv/bin/activate"
fi