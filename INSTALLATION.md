# WAHA Server Installation Guide

Complete step-by-step guide for installing and configuring the WAHA (WhatsApp HTTP API) server with automated session management.

## 📋 Table of Contents

1. [Quick Installation](#-quick-installation)
2. [Manual Installation](#-manual-installation)
3. [Configuration](#-configuration)
4. [Manual Backup & Restore](#-manual-backup--restore)
5. [Fresh Installation Setup](#-fresh-installation-setup)
6. [Troubleshooting](#-troubleshooting)
7. [Advanced Configuration](#-advanced-configuration)

---

## 🚀 Quick Installation

### Prerequisites
- Docker and Docker Compose installed
- Git (for cloning the repository)
- 2GB RAM minimum
- 5GB free disk space

### One-Command Setup

**Linux/Mac:**
```bash
git clone <your-repo-url> waha-server
cd waha-server
./setup.sh
```

**Windows:**
```cmd
git clone <your-repo-url> waha-server
cd waha-server
setup.bat
```

That's it! The system will:
- ✅ Create all required directories
- ✅ Set up environment configuration
- ✅ Build and start Docker containers
- ✅ Configure session automatically
- ✅ Start backup scheduling (every 5 minutes)

---

## 🔧 Manual Installation

### Step 1: Clone Repository
```bash
git clone <your-repo-url> waha-server
cd waha-server
```

### Step 2: Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Edit environment variables
nano .env  # or your preferred editor
```

**Required environment variables:**
```env
# WAHA Server Configuration
WAHA_API_KEY=your-secure-api-key-here
WAHA_HOST=waha-server
WAHA_PORT=3000

# Optional: Dashboard credentials
WAHA_DASHBOARD_USERNAME=admin
WAHA_DASHBOARD_PASSWORD=your-secure-password
```

### Step 3: Session Configuration
Edit the session configuration file:
```bash
nano waha-manager/config/session-configs/default.json
```

**Example configuration with webhooks:**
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
        "url": "https://your-webhook-endpoint.com/webhook",
        "events": [
          "session.status",
          "message",
          "message.any"
        ],
        "hmac": {
          "key": "your-webhook-secret"
        },
        "retries": {
          "delaySeconds": 2,
          "attempts": 15,
          "policy": "exponential"
        }
      }
    ],
    "metadata": {}
  },
  "me": null,
  "engine": {
    "engine": "NOWEB"
  }
}
```

### Step 4: Create Data Directories
```bash
# Create all required directories
mkdir -p waha-data/sessions
mkdir -p waha-data/backups
mkdir -p waha-data/logs
mkdir -p waha-data/media

# Set proper permissions (Linux/Mac)
chmod 755 waha-data waha-data/*
```

### Step 5: Start Services
```bash
# Build and start containers
docker-compose build
docker-compose up -d

# Monitor startup
docker-compose logs -f waha-manager
```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `WAHA_API_KEY` | `waha-2024-secure-api-key-12345` | API key for WAHA access |
| `WAHA_HOST` | `waha-server` | Internal hostname for WAHA server |
| `WAHA_PORT` | `3000` | Internal port for WAHA server |
| `WAHA_DASHBOARD_USERNAME` | `admin` | Dashboard login username |
| `WAHA_DASHBOARD_PASSWORD` | `admin_replace_me!` | Dashboard login password |

### Session Configuration Options

**Webhook Events:**
```json
"events": [
  "session.status",        // Connection status changes
  "message",              // All message types
  "message.any",          // Any message (alias for message)
  "message.text",         // Text messages only
  "message.image",        // Image messages only
  "message.voice",        // Voice messages only
  "message.video",        // Video messages only
  "message.document",     // Document messages only
  "message.reaction",     // Message reactions
  "message.revoked",      // Deleted messages
  "chat.archive",         // Chat archived/unarchived
  "chat.update",          // Chat information updates
  "contact.update",       // Contact information changes
  "group.update",         // Group information changes
  "group.participant.update" // Group participant changes
]
```

**Storage Options:**
```json
"store": {
  "enabled": true,         // Enable message storage
  "fullSync": true        // Sync all messages on startup
}
```

**Media Options:**
```json
"media": {
  "enabled": true,         // Enable media download
  "lifetime": 604800      // Media lifetime in seconds (7 days)
}
```

---

## 💾 Manual Backup & Restore

### Automatic Backup System

The system automatically backs up session configuration every 5 minutes to:
```
waha-data/backups/default.json
```

**Backup Features:**
- ✅ Exact API response preservation
- ✅ Lock mechanism prevents conflicts during restore
- ✅ Automatic scheduling via cron
- ✅ Host-accessible backup files

### Manual Backup Operations

#### Create Manual Backup
```bash
# Quick backup
docker exec waha-manager python3 scripts/backup-sessions.py

# Backup with timestamp
cp waha-data/backups/default.json "backup-$(date +%Y%m%d-%H%M%S).json"

# Interactive container access
docker exec -it waha-manager sh
cd /app
python3 scripts/backup-sessions.py
exit
```

#### View Current Backup
```bash
# View backup content
cat waha-data/backups/default.json

# Pretty print JSON
cat waha-data/backups/default.json | python3 -m json.tool
```

### Manual Restore Operations

#### Quick Restore
```bash
# Restore from current backup
docker exec waha-manager python3 scripts/restore-session.py

# Restore with container access
docker exec -it waha-manager sh
cd /app
python3 scripts/restore-session.py
exit
```

#### Restore from Specific Backup
```bash
# Copy your backup to the active location
cp your-backup-file.json waha-data/backups/default.json

# Run restore
docker exec waha-manager python3 scripts/restore-session.py
```

#### What Restore Does
1. **Loads configuration** from `waha-data/backups/default.json`
2. **Applies configuration** to WAHA session via API
3. **Restarts session** to ensure proper loading
4. **Verifies status** and reports success/failure

---

## 🆕 Fresh Installation Setup

### Option 1: Use Session Configuration Template

For a completely fresh installation without any existing backup:

1. **Customize session config** before first startup:
```bash
nano waha-manager/config/session-configs/default.json
```

2. **Run setup** - system will copy your config as initial backup:
```bash
./setup.sh  # or setup.bat on Windows
```

### Option 2: Provide Fresh Default Backup

If you have a known-good configuration backup:

1. **Place your backup file**:
```bash
# Copy your fresh config to the backup location
cp your-fresh-config.json waha-data/backups/default.json
```

2. **Start the system**:
```bash
docker-compose up -d
```

The system will automatically use your provided backup.

### Option 3: Fresh Installation Locations

You can place a fresh default configuration in any of these locations (in priority order):

1. **Backup location** (highest priority):
   ```
   waha-data/backups/default.json
   ```

2. **Session config** (medium priority):
   ```
   waha-manager/config/session-configs/default.json
   ```

3. **Template location** (lowest priority):
   ```
   waha-manager/config/templates/default-session.json
   ```

### Fresh Config Template

Create a fresh `default.json` with minimal configuration:
```json
{
  "name": "default",
  "status": "STOPPED",
  "config": {
    "noweb": {
      "markOnline": true,
      "store": {
        "enabled": true,
        "fullSync": true
      }
    },
    "webhooks": [],
    "metadata": {}
  },
  "me": null,
  "engine": {
    "engine": "NOWEB"
  }
}
```

---

## 🔍 Troubleshooting

### Check System Status
```bash
# Container status
docker-compose ps

# View logs
docker-compose logs -f waha-manager
docker-compose logs -f waha-server

# Check setup logs
docker exec waha-manager tail -20 /app/logs/setup.log

# Check backup logs
docker exec waha-manager tail -20 /app/logs/backup.log
```

### Common Issues

#### Session Not Starting
```bash
# Check session status
curl -H "X-API-Key: your-api-key" http://localhost:3000/api/sessions

# Manual restore
docker exec waha-manager python3 scripts/restore-session.py

# Check configuration
docker exec waha-manager cat /app/config/session-configs/default.json
```

#### Backup Not Working
```bash
# Test manual backup
docker exec waha-manager python3 scripts/backup-sessions.py

# Check cron status
docker exec waha-manager ps aux | grep cron

# Verify backup directory
ls -la waha-data/backups/
```

#### Webhook Issues
```bash
# Test webhook endpoint
curl -X POST https://your-webhook-endpoint.com/webhook \
  -H "Content-Type: application/json" \
  -d '{"test": "message"}'

# Check WAHA webhook logs
docker-compose logs waha-server | grep webhook
```

#### Directory Permission Issues
```bash
# Fix permissions (Linux/Mac)
sudo chown -R $USER:$USER waha-data/
chmod -R 755 waha-data/

# Windows: Run as Administrator if needed
```

### Reset Everything
```bash
# Complete reset (WARNING: Deletes all data)
docker-compose down
docker system prune -f
rm -rf waha-data/
./setup.sh  # Start fresh
```

---

## 🔧 Advanced Configuration

### Custom Backup Frequency

Edit `waha-manager/Dockerfile` to change backup frequency:
```dockerfile
# Every 10 minutes instead of 5
RUN echo "*/10 * * * * cd /app && python3 /app/scripts/backup-sessions.py >> /app/logs/backup.log 2>&1" >> /etc/crontabs/root

# Every hour
RUN echo "0 * * * * cd /app && python3 /app/scripts/backup-sessions.py >> /app/logs/backup.log 2>&1" >> /etc/crontabs/root
```

### External Backup Storage

Sync backups to external storage:
```bash
# AWS S3
aws s3 sync ./waha-data/backups/ s3://your-bucket/waha-backups/

# Remote server
rsync -av ./waha-data/backups/ user@server:/backups/waha/

# Google Drive (with rclone)
rclone sync ./waha-data/backups/ gdrive:waha-backups/
```

### Multiple Sessions

Add more sessions by:
1. **Creating session configs**:
   ```
   waha-manager/config/session-configs/business.json
   waha-manager/config/session-configs/personal.json
   ```

2. **Updating setup script** to handle multiple sessions

3. **Creating separate backup scripts** for each session

### Production Hardening

1. **Change default API key**:
   ```bash
   # Generate secure key
   openssl rand -hex 32
   ```

2. **Enable HTTPS** with reverse proxy (Nginx/Traefik)

3. **Set up monitoring** (Prometheus/Grafana)

4. **Configure log rotation**

5. **Implement backup verification**

---

## 📞 Support

### Log Locations

| Component | Location | Purpose |
|-----------|----------|---------|
| Setup logs | `waha-data/logs/setup.log` | Session creation/restoration |
| Backup logs | `waha-data/logs/backup.log` | Automated backup activity |
| WAHA logs | `docker-compose logs waha-server` | WAHA server activity |
| Manager logs | `docker-compose logs waha-manager` | Container management |

### Health Checks

```bash
# API health
curl -H "X-API-Key: your-api-key" http://localhost:3000/api/sessions

# Container health
docker-compose ps
docker stats waha-server waha-manager

# Disk usage
du -sh waha-data/*
```

### Getting Help

1. **Check logs** first (see locations above)
2. **Review configuration** files
3. **Test manual operations** (backup/restore)
4. **Check GitHub issues** for similar problems
5. **WAHA documentation**: https://waha.devlike.pro/

---

**🎉 You're all set!** Your WAHA server with automated session management is ready to use.

Access your dashboard at: **http://localhost:3000**