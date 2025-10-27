#!/bin/bash

# Quick Setup Script for Kong Configuration
# This script adds Kong environment variables to your .env file

ENV_FILE=".env"
BACKUP_FILE=".env.backup.$(date +%Y%m%d_%H%M%S)"

echo "=================================================="
echo "Kong Configuration Setup"
echo "=================================================="
echo ""

# Check if .env exists
if [ ! -f "$ENV_FILE" ]; then
    echo "❌ .env file not found!"
    echo "Creating new .env file..."
    touch "$ENV_FILE"
fi

# Backup existing .env
echo "📦 Creating backup: $BACKUP_FILE"
cp "$ENV_FILE" "$BACKUP_FILE"

# Check if Kong variables already exist
if grep -q "KONG_API_URL" "$ENV_FILE"; then
    echo "⚠️  Kong variables already exist in .env"
    echo ""
    echo "Current Kong configuration:"
    grep "KONG_" "$ENV_FILE" || echo "None found"
    echo ""
    read -p "Do you want to update them? (y/n): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Setup cancelled"
        exit 1
    fi
    
    # Remove existing Kong variables
    echo "🔧 Removing old Kong variables..."
    sed -i.tmp '/KONG_/d' "$ENV_FILE"
    rm -f "$ENV_FILE.tmp"
fi

# Add Kong variables
echo ""
echo "✏️  Adding Kong configuration to .env..."
cat >> "$ENV_FILE" << 'EOF'

# ================================================
# Kong API Gateway Configuration for LangWatch
# ================================================
KONG_API_URL=http://9.234.9.196:8000
KONG_API_KEY=RyrGiV5aySno/2h8bqmhvPOm0fo3Xw2imreb3UTqXhA=
KONG_API_SECRET=
KONG_API_TIMEOUT=30
KONG_CREDENTIALS_PATH=config/kong_credentials.json
EOF

echo "✅ Kong configuration added to .env"
echo ""

# Verify credentials file exists
CRED_FILE="config/kong_credentials.json"
if [ -f "$CRED_FILE" ]; then
    echo "✅ Credentials file exists: $CRED_FILE"
else
    echo "⚠️  Credentials file not found: $CRED_FILE"
    echo "   Please ensure config/kong_credentials.json exists"
fi

echo ""
echo "=================================================="
echo "✅ Configuration Complete!"
echo "=================================================="
echo ""
echo "📝 Summary:"
echo "   - Backup created: $BACKUP_FILE"
echo "   - Kong variables added to: $ENV_FILE"
echo "   - Credentials file: $CRED_FILE"
echo ""
echo "🔒 Security Check:"
echo "   - Set file permissions: chmod 600 $CRED_FILE"
chmod 600 "$CRED_FILE" 2>/dev/null && echo "   ✅ Permissions set" || echo "   ⚠️  Could not set permissions"
echo ""
echo "🧪 Testing Configuration:"
echo "   Run: python3 -c 'from api.features.langwatch.kong_client import get_kong_client; c=get_kong_client(); print(\"✅ OK\" if c.credentials else \"❌ Failed\")'"
echo ""
echo "🚀 Next Steps:"
echo "   1. Restart your server: python3 main.py"
echo "   2. Test health: curl http://localhost:8000/api/v1/langwatch/health"
echo "   3. View docs: http://localhost:8000/docs"
echo ""

