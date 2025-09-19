# Linux Server Installation Instructions

This guide will help you deploy the WAHA (WhatsApp HTTP API) server on a Linux server by pulling the configuration from Git and installing it.

## Prerequisites

Ensure your Linux server has the following installed:

- Git
- Docker
- Docker Compose
- curl (for testing)

## Installation Steps

### 1. Install Docker and Docker Compose (if not already installed)

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add your user to docker group (avoid using sudo with docker)
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verify installations
docker --version
docker-compose --version

# Log out and back in to refresh group membership
```

### 2. Clone the Repository

```bash
# Clone your repository (replace with your actual Git URL)
git clone https://github.com/habuba/wa-ha-clean-install waha-server
cd waha-server

# Make setup script executable
chmod +x setup.sh
```

### 3. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit environment configuration
nano .env
```

**Required environment variables to customize:**
```bash
# Generate a secure API key
WAHA_API_KEY=$(openssl rand -hex 32)

# Set dashboard credentials
WAHA_DASHBOARD_USERNAME=admin
WAHA_DASHBOARD_PASSWORD=your_secure_password_here

# Server settings (keep defaults unless needed)
WAHA_HOST=waha-server
WAHA_PORT=3000
```

### 4. Configure Session Settings

Edit the session configuration to add your webhook URLs:

```bash
nano waha-manager/config/session-configs/default.json
```

Update the webhooks section with your actual endpoint:
```json
{
  "name": "default",
  "status": "SCAN_QR_CODE",
  "config": {
    "noweb": {
      "markOnline": true,
      "store": {
        "enabled": true,
        "fullSync": true
      }
    },
    "webhooks": [
      {
        "url": "https://your-server.com/webhook",
        "events": ["session.status", "message"],
        "retries": {
          "delaySeconds": 2,
          "attempts": 15,
          "policy": "exponential"
        }
      }
    ]
  }
}
```

### 5. Run the Setup Script

```bash
# Run the automated setup
./setup.sh
```

The setup script will:
- Check Docker installation
- Create necessary directories
- Set proper permissions
- Build and start the containers
- Display access information

### 6. Configure Firewall (if needed)

```bash
# Allow WAHA server port through firewall
sudo ufw allow 3000/tcp

# Check firewall status
sudo ufw status
```

### 7. Verify Installation

After setup completes, verify the installation:

```bash
# Check container status
docker-compose ps

# Check logs
docker-compose logs -f

# Test API connectivity (replace with your API key)
curl -H "X-API-Key: your-api-key-here" http://localhost:3000/api/sessions
```

### 8. Access the Dashboard

Open your browser and navigate to:
- **URL**: `http://your-server-ip:3000`
- **Username**: Value from `WAHA_DASHBOARD_USERNAME`
- **Password**: Value from `WAHA_DASHBOARD_PASSWORD`

## Post-Installation Setup

### 1. Set Up as System Service (Optional)

Create a systemd service for automatic startup:

```bash
# Create service file
sudo nano /etc/systemd/system/waha-server.service
```

Add the following content:
```ini
[Unit]
Description=WAHA Server
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=true
WorkingDirectory=/path/to/your/waha-server
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service to start on boot
sudo systemctl enable waha-server

# Start service
sudo systemctl start waha-server

# Check status
sudo systemctl status waha-server
```

### 2. Set Up SSL/HTTPS (Recommended)

If you want to access WAHA over HTTPS, set up a reverse proxy with nginx:

```bash
# Install nginx
sudo apt install nginx

# Create nginx configuration
sudo nano /etc/nginx/sites-available/waha-server
```

Add nginx configuration:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the site:
```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/waha-server /etc/nginx/sites-enabled/

# Test nginx configuration
sudo nginx -t

# Restart nginx
sudo systemctl restart nginx

# Install SSL certificate with Let's Encrypt (optional)
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## Management Commands

### Container Management
```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Restart services
docker-compose restart

# View logs
docker-compose logs -f

# Update containers
docker-compose pull
docker-compose up -d
```

### Session Management
```bash
# Manual backup
docker exec waha-manager python3 scripts/backup-sessions.py

# Manual restore
docker exec waha-manager python3 scripts/restore-session.py

# View setup logs
docker exec waha-manager tail -f /app/logs/setup.log

# View backup logs
docker exec waha-manager tail -f /app/logs/backup.log
```

### Monitoring
```bash
# Check container resources
docker stats

# Check disk usage
df -h
du -sh waha-data/

# Monitor logs in real-time
tail -f waha-data/logs/setup.log
tail -f waha-data/logs/backup.log
```

## Troubleshooting

### Container Issues
```bash
# Restart containers
docker-compose restart

# Rebuild containers
docker-compose build --no-cache
docker-compose up -d

# Check container status
docker-compose ps
```

### Permission Issues
```bash
# Fix directory permissions
chmod -R 755 waha-data/
chown -R $USER:$USER waha-data/
```

### Network Issues
```bash
# Check if port is available
netstat -tlnp | grep :3000

# Test local connectivity
curl -I http://localhost:3000
```

### API Key Issues
```bash
# Verify API key in container
docker exec waha-manager env | grep WAHA_API_KEY

# Test API with correct key
curl -H "X-API-Key: $(grep WAHA_API_KEY .env | cut -d'=' -f2)" http://localhost:3000/api/sessions
```

## Security Recommendations

1. **Change default credentials**: Update API key and dashboard password
2. **Use HTTPS**: Set up SSL certificate for production
3. **Firewall**: Restrict access to port 3000 to necessary IPs only
4. **Regular updates**: Keep Docker images and system packages updated
5. **Backup security**: Secure backup files as they contain session tokens
6. **Monitor logs**: Regularly check logs for suspicious activity

## Backup and Maintenance

### Regular Backups
```bash
# Create backup directory
mkdir -p ~/waha-backups

# Backup configuration and data
tar -czf ~/waha-backups/waha-backup-$(date +%Y%m%d).tar.gz \
  .env \
  waha-manager/config/ \
  waha-data/backups/ \
  waha-data/sessions/

# Automate with cron (daily backup at 2 AM)
echo "0 2 * * * cd /path/to/waha-server && tar -czf ~/waha-backups/waha-backup-\$(date +\%Y\%m\%d).tar.gz .env waha-manager/config/ waha-data/" | crontab -
```

### Updates
```bash
# Pull latest changes from Git
git pull origin main

# Update Docker images
docker-compose pull

# Restart services
docker-compose down
docker-compose up -d
```

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Review container logs: `docker-compose logs -f`
3. Check WAHA documentation: https://waha.devlike.pro/
4. Review the main README.md file in this repository

---

**Note**: This setup is configured for production use. Ensure you follow security best practices and keep your system updated.