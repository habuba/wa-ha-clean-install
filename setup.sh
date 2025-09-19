#!/bin/bash

echo "🚀 Setting up WAHA Server with Session Management..."
echo ""

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if docker-compose is available
if ! command -v docker compose >/dev/null 2>&1; then
    echo "❌ docker docker pscompose is not installed. Please install docker-compose first."
    exit 1
fi

echo "✅ Docker is running"
echo "✅ docker-compose is available"
echo ""

# Create environment file if it doesn't exist
if [ ! -f .env ]; then
    echo "📄 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created - please edit it if needed"
else
    echo "✅ .env file already exists"
fi
echo ""

# Create all necessary directories
echo "📁 Creating required data directories..."
mkdir -p waha-data/sessions
mkdir -p waha-data/backups
mkdir -p waha-data/logs
mkdir -p waha-data/media

# Set proper permissions
chmod 755 waha-data
chmod 755 waha-data/sessions
chmod 755 waha-data/backups
chmod 755 waha-data/logs
chmod 755 waha-data/media

echo "✅ Created directories:"
echo "   - waha-data/sessions  (WAHA session files)"
echo "   - waha-data/backups   (Session backup files)"
echo "   - waha-data/logs      (Setup and backup logs)"
echo "   - waha-data/media     (Downloaded media files)"
echo ""

# Verify session config exists
if [ ! -f waha-manager/config/session-configs/default.json ]; then
    echo "❌ Session configuration not found at waha-manager/config/session-configs/default.json"
    echo "   Please create the session configuration file."
    exit 1
else
    echo "✅ Session configuration found"
fi
echo ""

# Build and start the services
echo "🐳 Building and starting Docker containers..."
docker compose down 2>/dev/null || true
docker compose build
docker compose up -d

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 WAHA Server started successfully!"
    echo ""
    echo "📊 Access the WAHA dashboard at: http://localhost:3000"
    echo "🔑 API Key: $(grep WAHA_API_KEY .env | cut -d'=' -f2)"
    echo ""
    echo "📋 Useful commands:"
    echo "  View logs:           docker-compose logs -f"
    echo "  Stop server:         docker-compose down"
    echo "  Restart server:      docker-compose restart"
    echo "  Manual backup:       docker exec waha-manager python3 scripts/backup-sessions.py"
    echo "  Manual restore:      docker exec waha-manager python3 scripts/restore-session.py"
    echo "  Check status:        docker-compose ps"
    echo ""
    echo "📂 Data directories created:"
    echo "  Sessions: $(pwd)/waha-data/sessions"
    echo "  Backups:  $(pwd)/waha-data/backups"
    echo "  Logs:     $(pwd)/waha-data/logs"
    echo "  Media:    $(pwd)/waha-data/media"
    echo ""
    echo "📝 Check README.md for detailed configuration and troubleshooting."
    echo ""
    echo "⏱️  Automatic session setup will complete in ~30 seconds."
    echo "    Monitor with: docker-compose logs -f waha-manager"
else
    echo "❌ Failed to start containers. Check the logs with: docker-compose logs"
    exit 1
fi