#!/bin/bash
set -e

echo "=========================================="
echo "Globex Secure Application - Starting"
echo "=========================================="

# Generate keys if not provided
if [ -z "$SECRET_KEY" ] || [ "$SECRET_KEY" = "change-this-secret-key-in-production" ]; then
    echo "⚠️  WARNING: Using auto-generated SECRET_KEY"
    echo "   For production, set SECRET_KEY environment variable"
    export SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
fi

if [ -z "$ENCRYPTION_KEY" ] || [ "$ENCRYPTION_KEY" = "change-this-encryption-key-in-production" ]; then
    echo "⚠️  WARNING: Using auto-generated ENCRYPTION_KEY"
    echo "   For production, set ENCRYPTION_KEY environment variable"
    export ENCRYPTION_KEY=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
fi

echo ""
echo "✓ Environment configured"
echo "✓ Starting Flask application..."
echo ""
echo "Application will be available at: http://localhost:5000"
echo ""

# Execute the main command
exec "$@"
