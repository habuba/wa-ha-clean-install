#!/bin/bash

echo "🚀 Starting WAHA Server with Session Management..."
echo ""

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if docker-compose is available
if ! command -v docker-compose >/dev/null 2>&1; then
    echo "❌ docker-compose is not installed. Please install docker-compose first."
    exit 1
fi

echo "✅ Docker is running"
echo "✅ docker-compose is available"
echo ""

# Create necessary directories
echo "📁 Creating data directories..."
mkdir -p waha-data/sessions waha-data/backups waha-data/logs
echo "✅ Data directories created"
echo ""

# Start the services
echo "🐳 Starting Docker containers..."
docker-compose up -d

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 WAHA Server started successfully!"
    echo ""
    echo "📊 Access the WAHA dashboard at: http://localhost:3000"
    echo "🔑 API Key: waha-2024-secure-api-key-12345"
    echo ""
    echo "📋 Useful commands:"
    echo "  View logs:           docker-compose logs -f"
    echo "  Stop server:         docker-compose down"
    echo "  Restart server:      docker-compose restart"
    echo "  Manual backup:       docker exec waha-manager python3 scripts/backup-sessions.py"
    echo "  Manual restore:      docker exec waha-manager python3 scripts/restore-session.py"
    echo ""
    echo "📝 Check README.md for detailed configuration and troubleshooting."
else
    echo "❌ Failed to start containers. Check the logs with: docker-compose logs"
    exit 1
fi