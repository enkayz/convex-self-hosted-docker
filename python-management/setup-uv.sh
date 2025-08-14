#!/bin/bash

# Setup Python environment using uv for Convex management scripts
# ================================================================

echo "Setting up Python environment with uv for Convex management..."
echo "============================================================="
echo ""

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "Installing uv..."
    # Install uv using the official installer
    curl -LsSf https://astral.sh/uv/install.sh | sh
    
    # Add to PATH for current session
    export PATH="$HOME/.cargo/bin:$PATH"
    
    echo "✅ uv installed successfully"
    echo ""
fi

# Create virtual environment with uv
echo "Creating virtual environment with uv..."
uv venv

# Install dependencies
echo "Installing dependencies..."
uv pip install -r requirements.txt

# Install the package in editable mode
uv pip install -e .

echo ""
echo "✅ Setup complete!"
echo ""
echo "The Python scripts will automatically use the admin key from ../. env"
echo ""
echo "To use the management scripts:"
echo "1. Activate the virtual environment: source .venv/bin/activate"
echo "2. Run examples: python examples.py"
echo "3. Or use the installed command: convex-examples"
echo ""
echo "Alternative (using uv run):"
echo "  uv run python examples.py"
echo "  uv run python convex_manager.py"