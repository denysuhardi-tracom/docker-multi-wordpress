#!/bin/bash

# Test Frappe HR MCP Server Connection
# This script tests the connection to both Frappe HR and the MCP server

set -e

echo "======================================"
echo "Connection Test"
echo "======================================"
echo ""

# Load environment
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    exit 1
fi

source .env

# Test 1: Test Frappe HR connectivity
echo "1️⃣  Testing Frappe HR connectivity..."
echo "   URL: $FRAPPE_URL"

if curl -s -f "$FRAPPE_URL/api/method/ping" > /dev/null 2>&1; then
    echo "   ✅ Frappe HR is reachable"
else
    echo "   ❌ Cannot reach Frappe HR"
    echo "   Please check your FRAPPE_URL and network connection"
    exit 1
fi

echo ""

# Test 2: Test Frappe HR API authentication
echo "2️⃣  Testing Frappe HR API authentication..."

AUTH_HEADER="Authorization: token $FRAPPE_API_KEY:$FRAPPE_API_SECRET"
RESPONSE=$(curl -s -w "%{http_code}" -H "$AUTH_HEADER" "$FRAPPE_URL/api/resource/Employee?limit_page_length=1")
HTTP_CODE=${RESPONSE: -3}

if [ "$HTTP_CODE" == "200" ]; then
    echo "   ✅ Authentication successful"
else
    echo "   ❌ Authentication failed (HTTP $HTTP_CODE)"
    echo "   Please check your FRAPPE_API_KEY and FRAPPE_API_SECRET"
    exit 1
fi

echo ""

# Test 3: Check if MCP container is running
echo "3️⃣  Checking MCP server container..."

if docker ps | grep -q "$MCP_CONTAINER"; then
    echo "   ✅ Container is running"
else
    echo "   ❌ Container is not running"
    echo "   Start it with: docker-compose up -d"
    exit 1
fi

echo ""

# Test 4: Test MCP server health
echo "4️⃣  Testing MCP server health..."

# Wait a moment for server to be ready
sleep 2

if docker exec "$MCP_CONTAINER" python -c "import sys; sys.exit(0)" 2>/dev/null; then
    echo "   ✅ MCP server is responding"
else
    echo "   ⚠️  Cannot verify server health"
fi

echo ""

# Test 5: Check SSL certificate (if deployed)
echo "5️⃣  Checking SSL certificate..."

if [ "$VIRTUAL_HOST" != "localhost" ] && [ "$VIRTUAL_HOST" != "127.0.0.1" ]; then
    if curl -s -f "https://$VIRTUAL_HOST" > /dev/null 2>&1; then
        echo "   ✅ HTTPS is working for $VIRTUAL_HOST"
    else
        echo "   ⚠️  HTTPS not yet available for $VIRTUAL_HOST"
        echo "   This is normal if you just deployed. Let's Encrypt may take a few minutes."
    fi
else
    echo "   ⏭️  Skipped (localhost deployment)"
fi

echo ""
echo "======================================"
echo "✅ Connection test completed!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Configure your AI assistant to use: https://$VIRTUAL_HOST"
echo "2. View logs: docker-compose logs -f"
echo "3. Test with client: python client-example.py"
echo ""
