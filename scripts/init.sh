#!/bin/bash
# init.sh - Initialize the project and run basic setup

set -e

echo "========================================"
echo "Long-Running Agent Harness - Initializer"
echo "========================================"

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $PYTHON_VERSION"

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Set up environment
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cat > .env << EOF
# Anthropic API Key (required)
ANTHROPIC_API_KEY=your_api_key_here

# Model configuration
DEFAULT_MODEL=claude-sonnet-4-20250514
MAX_TOKENS=8192
EOF
    echo "Please edit .env and add your ANTHROPIC_API_KEY"
fi

# Initialize git if not already
if [ ! -d ".git" ]; then
    echo "Initializing git repository..."
    git init
    git add .
    git commit -m "Initial project setup"
fi

# Create progress file if not exists
if [ ! -f "claude-progress.txt" ]; then
    echo "Creating progress file..."
    cat > claude-progress.txt << EOF
# Claude Agent Progress Log
# Created: $(date -Iseconds)

[$(date -Iseconds)] Project initialized
  - Created virtual environment
  - Installed dependencies
  - Initialized git repository
EOF
fi

echo ""
echo "========================================"
echo "Setup complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your ANTHROPIC_API_KEY"
echo "2. Run initializer: python scripts/run_initializer.py 'Your project description'"
echo "3. Run coding agent: python scripts/run_coding_agent.py"
echo ""
