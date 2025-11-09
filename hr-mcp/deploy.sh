#!/bin/bash

# Frappe HR MCP Server Deployment Script
# This script automates the deployment of the MCP server

set -e

echo "======================================"
echo "Frappe HR MCP Server Deployment"
echo "======================================"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "Please create .env from sample.env:"
    echo "  cp sample.env .env"
    echo "Then edit .env with your configuration."
    exit 1
fi

# Validate required environment variables
echo "🔍 Validating configuration..."
source .env

required_vars=("FRAPPE_URL" "FRAPPE_API_KEY" "FRAPPE_API_SECRET" "VIRTUAL_HOST" "LETSENCRYPT_EMAIL")
missing_vars=()

for var in "${required_vars[@]}"; do
    if [ -z "${!var}" ] || [ "${!var}" == "your_api_key_here" ] || [ "${!var}" == "your_api_secret_here" ] || [ "${!var}" == "your-email@example.com" ]; then
        missing_vars+=("$var")
    fi
done

if [ ${#missing_vars[@]} -ne 0 ]; then
    echo "❌ Error: The following required variables are not configured in .env:"
    for var in "${missing_vars[@]}"; do
        echo "  - $var"
    done
    echo ""
    echo "Please edit .env and set these variables."
    exit 1
fi

echo "✅ Configuration validated"
echo ""

# Check if nginx proxy network exists
echo "🔍 Checking nginx proxy network..."
if ! docker network ls | grep -q nginx_proxy; then
    echo "❌ Error: nginx_proxy network not found!"
    echo "Please start the nginx proxy first:"
    echo "  cd ../nginx"
    echo "  docker-compose up -d"
    exit 1
fi

echo "✅ Nginx proxy network found"
echo ""

# Stop existing container if running
if docker ps -a | grep -q "$MCP_CONTAINER"; then
    echo "🛑 Stopping existing container..."
    docker-compose down
fi

# Build and start the container
echo "🏗️  Building MCP server..."
docker-compose build

echo ""
echo "🚀 Starting MCP server..."
docker-compose up -d

echo ""
echo "⏳ Waiting for server to start..."
sleep 5

# Check if container is running
if docker ps | grep -q "$MCP_CONTAINER"; then
    echo "✅ Container started successfully"
else
    echo "❌ Error: Container failed to start"
    echo "Check logs with: docker-compose logs"
    exit 1
fi

# Show status
echo ""
echo "======================================"
echo "📊 Deployment Status"
echo "======================================"
echo ""
echo "Container: $MCP_CONTAINER"
echo "Status: Running ✅"
echo "URL: https://$VIRTUAL_HOST"
echo "Frappe HR: $FRAPPE_URL"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
echo ""
echo "To stop:"
echo "  docker-compose down"
echo ""
echo "To restart:"
echo "  docker-compose restart"
echo ""
echo "======================================"
echo "✅ Deployment completed successfully!"
echo "======================================"
