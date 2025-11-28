#!/bin/bash
# Quick Start Script for Docker Deployment

echo "=========================================="
echo "Globex Secure Application - Docker Setup"
echo "=========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed!"
    echo "Please install Docker first: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker compose &> /dev/null; then
    echo "❌ Docker Compose is not installed!"
    echo "Please install Docker Compose first: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✓ Docker is installed"
echo "✓ Docker Compose is installed"
echo ""

# Generate keys if .env.docker doesn't exist
if [ ! -f .env.docker ]; then
    echo "Generating secure keys..."
    
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))" 2>/dev/null || openssl rand -hex 32)
    ENCRYPTION_KEY=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())" 2>/dev/null || echo "")
    
    if [ -z "$ENCRYPTION_KEY" ]; then
        echo "⚠️  Warning: Could not generate ENCRYPTION_KEY with Python"
        echo "Installing cryptography package..."
        pip3 install cryptography --quiet
        ENCRYPTION_KEY=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
    fi
    
    cat > .env.docker << EOF
# Generated secure keys - DO NOT COMMIT TO VERSION CONTROL
SECRET_KEY=$SECRET_KEY
ENCRYPTION_KEY=$ENCRYPTION_KEY
EOF
    
    echo "✓ Generated .env.docker with secure keys"
else
    echo "✓ Using existing .env.docker"
fi

echo ""
echo "=========================================="
echo "Building Docker Image"
echo "=========================================="
echo ""

# Build the Docker image
docker compose build

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Docker build failed!"
    exit 1
fi

echo ""
echo "✓ Docker image built successfully"
echo ""
echo "=========================================="
echo "Starting Application"
echo "=========================================="
echo ""

# Start the container
docker compose --env-file .env.docker up -d

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Failed to start container!"
    exit 1
fi

echo ""
echo "✓ Container started successfully"
echo ""
echo "=========================================="
echo "Application Ready!"
echo "=========================================="
echo ""
echo "🌐 Access the application at: http://localhost:5000"
echo ""
echo "Useful commands:"
echo "  - View logs:        docker compose logs -f"
echo "  - Stop container:   docker compose down"
echo "  - Restart:          docker compose restart"
echo "  - View status:      docker compose ps"
echo ""
echo "For more information, see DOCKER_GUIDE.md"
echo ""
