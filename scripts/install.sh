#!/bin/bash

# Orchestrator Agent Platform Installation Script

echo "🚀 Installing Orchestrator Agent Platform..."

# Check Python version
python_version=$(python3 --version 2>&1 | grep -oE '[0-9]+\.[0-9]+' | head -1)
echo "📋 Python version: $python_version"

# Upgrade pip and install build tools
echo "📦 Upgrading pip and installing build tools..."
python3 -m pip install --upgrade pip setuptools wheel

# Install Rust (required for some packages)
if ! command -v rustc &> /dev/null; then
    echo "🦀 Installing Rust (required for pydantic-core)..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source ~/.cargo/env
fi

# Install system dependencies (if on Ubuntu/Debian)
if command -v apt-get &> /dev/null; then
    echo "📦 Installing system dependencies..."
    sudo apt-get update
    sudo apt-get install -y build-essential python3-dev libffi-dev libssl-dev
fi

# Install dependencies with retry
echo "📦 Installing Python dependencies..."
max_retries=3
retry_count=0

while [ $retry_count -lt $max_retries ]; do
    if python3 -m pip install -r requirements.txt; then
        echo "✅ Dependencies installed successfully!"
        break
    else
        retry_count=$((retry_count + 1))
        echo "❌ Installation failed. Retry $retry_count/$max_retries..."
        
        if [ $retry_count -eq $max_retries ]; then
            echo "💡 Trying alternative installation method..."
            
            # Try installing packages one by one
            while IFS= read -r package; do
                if [[ ! $package =~ ^#.* ]] && [[ -n $package ]]; then
                    echo "Installing $package..."
                    python3 -m pip install "$package" || echo "Failed to install $package, continuing..."
                fi
            done < requirements.txt
            
            break
        fi
        
        sleep 2
    fi
done

# Verify installation
echo "🔍 Verifying installation..."
python3 -c "
try:
    import fastapi, uvicorn, redis, structlog, prometheus_client
    print('✅ Core dependencies verified successfully!')
except ImportError as e:
    print(f'❌ Import error: {e}')
    exit(1)
"

echo "🎉 Installation completed!"
echo ""
echo "Next steps:"
echo "1. Start Redis: docker run -d --name redis -p 6379:6379 redis:latest"
echo "2. Copy env.example to .env and configure as needed"
echo "3. Run the orchestrator: python3 orchestrator.py"
echo "4. Test with: python3 example_client.py"
