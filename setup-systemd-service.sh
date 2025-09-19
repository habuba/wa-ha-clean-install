#!/bin/bash

# Setup systemd service for combined services auto-restart
# Run this script as root or with sudo

SERVICE_NAME="combined-services"
SERVICE_USER="$SUDO_USER"
if [ -z "$SERVICE_USER" ]; then
    SERVICE_USER="$USER"
fi

SERVICES_DIR="/home/$SERVICE_USER/services"

echo "🔧 Setting up systemd service for combined services..."
echo "Service name: $SERVICE_NAME"
echo "Service user: $SERVICE_USER"
echo "Services directory: $SERVICES_DIR"
echo ""

# Verify services directory exists
if [ ! -d "$SERVICES_DIR" ]; then
    echo "❌ Services directory not found: $SERVICES_DIR"
    echo "Please run the migration first to create the directory structure."
    exit 1
fi

# Verify docker-compose.yml exists
if [ ! -f "$SERVICES_DIR/docker-compose.yml" ]; then
    echo "❌ docker-compose.yml not found in: $SERVICES_DIR"
    echo "Please copy the combined docker-compose.yml to this location."
    exit 1
fi

# Create systemd service file
cat > /etc/systemd/system/$SERVICE_NAME.service << EOF
[Unit]
Description=Combined Services (n8n + Enhanced WAHA + GreenAPI + PostgreSQL)
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=true
User=$SERVICE_USER
Group=docker
WorkingDirectory=$SERVICES_DIR
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
ExecReload=/usr/local/bin/docker-compose restart
TimeoutStartSec=300
TimeoutStopSec=120

[Install]
WantedBy=multi-user.target
EOF

echo "✅ Created systemd service file: /etc/systemd/system/$SERVICE_NAME.service"

# Reload systemd daemon
systemctl daemon-reload
echo "✅ Reloaded systemd daemon"

# Enable service to start on boot
systemctl enable $SERVICE_NAME
echo "✅ Enabled $SERVICE_NAME service for auto-start on boot"

# Check if service is already running
if systemctl is-active --quiet $SERVICE_NAME; then
    echo "⚠️  Service is already running. Restarting to apply new configuration..."
    systemctl restart $SERVICE_NAME
else
    echo "🚀 Starting $SERVICE_NAME service..."
    systemctl start $SERVICE_NAME
fi

# Wait a moment for startup
sleep 10

# Check service status
echo ""
echo "📊 Service Status:"
systemctl status $SERVICE_NAME --no-pager

echo ""
echo "🐳 Container Status:"
cd $SERVICES_DIR
sudo -u $SERVICE_USER docker-compose ps

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Service management commands:"
echo "  Start:    sudo systemctl start $SERVICE_NAME"
echo "  Stop:     sudo systemctl stop $SERVICE_NAME"
echo "  Restart:  sudo systemctl restart $SERVICE_NAME"
echo "  Status:   sudo systemctl status $SERVICE_NAME"
echo "  Logs:     sudo journalctl -u $SERVICE_NAME -f"
echo ""
echo "🐳 Docker commands (run as $SERVICE_USER):"
echo "  Status:   cd $SERVICES_DIR && docker-compose ps"
echo "  Logs:     cd $SERVICES_DIR && docker-compose logs -f"
echo "  Restart:  cd $SERVICES_DIR && docker-compose restart"
echo ""
echo "🔄 The service will automatically start after server reboot."