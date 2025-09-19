# WAHA (WhatsApp HTTP API) Server with Automated Session Management

A complete Docker-based WAHA server setup with automated session backup, restore, and configuration management.

## 🚀 Features

- **Automated Session Management**: Sessions are automatically created, configured, and restored on startup
- **Persistent Session Backup**: Automatic backups every 5 minutes to preserve session state across restarts
- **Configuration Templates**: Customizable session configurations with webhook support
- **Docker Compose Setup**: Simple one-command deployment
- **Manual Backup/Restore**: Scripts for manual session backup and restore operations
- **Lock Mechanism**: Prevents backup conflicts during restore operations

## 📁 Project Structure

```
waha-server/
├── docker-compose.yml           # Main orchestration file
├── .env                        # Environment configuration
├── .env.example                # Environment template
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
├── start.sh                    # Linux/Mac quick start script
├── start.bat                   # Windows quick start script
├── CONFIGURATION.md            # Detailed configuration guide
├── waha-data/                  # Persistent data (created automatically)
│   ├── sessions/              # WAHA session files
│   ├── backups/               # Session backup files
│   └── logs/                  # Setup and backup logs
└── waha-manager/              # Session management container
    ├── Dockerfile
    ├── entrypoint.sh
    ├── scripts/
    │   ├── setup-sessions.py      # Session setup/restore on startup
    │   ├── backup-sessions.py     # Automated backup script
    │   └── restore-session.py     # Manual restore script
    └── config/
        └── session-configs/
            └── default.json       # Session configuration with webhooks
```

**Note:** The `waha-data/` directory and its subdirectories are created automatically when you first run the setup. They are excluded from git as they contain runtime data and sensitive session information.

## 🔧 Quick Start

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd waha-server
```

### 2. Environment Configuration

Copy the environment template and customize:

```bash
cp .env.example .env
# Edit .env with your settings
```

### 3. Session Configuration

Edit `waha-manager/config/session-configs/default.json` to customize your session:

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
        "url": "https://your-webhook-url.com/webhook",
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

### 4. Start the Server

```bash
docker-compose up -d
# Or use the quick start scripts:
# ./start.sh        (Linux/Mac)
# start.bat         (Windows)
```

### 5. Access WAHA Dashboard

Open http://localhost:3000 in your browser.

The default API key is: `waha-2024-secure-api-key-12345`

## ⚙️ Configuration

### Environment Variables

Edit `.env` file to customize:

```env
WAHA_API_KEY=your-secure-api-key-here
```

### Session Configuration Priority

The system uses the following priority order for session configuration:

1. **Existing Backup** (`waha-data/backups/default.json`) - Restored from previous sessions
2. **Custom Session Config** (`waha-manager/config/session-configs/default.json`) - Your custom configuration
3. **Default Template** (`waha-manager/config/templates/default-session.json`) - Basic fallback template

### Webhook Configuration

Configure webhooks in `waha-manager/config/session-configs/default.json`:

```json
"webhooks": [
  {
    "url": "https://your-webhook-endpoint.com/webhook",
    "events": [
      "session.status",
      "message",
      "message.reaction",
      "chat.archive"
    ],
    "hmac": {
      "key": "your-hmac-secret"
    },
    "retries": {
      "delaySeconds": 2,
      "attempts": 15,
      "policy": "exponential"
    }
  }
]
```

## 🔄 Backup & Restore System

### Automatic Backup

- **Frequency**: Every 5 minutes
- **Location**: `waha-data/backups/default.json`
- **Content**: Exact API response from WAHA with current session state
- **Protection**: Automatic backups are paused during restore operations

### Manual Operations

#### Connect to Container
```bash
# Connect to the manager container shell
docker exec -it waha-manager sh

# Or connect to WAHA server container
docker exec -it waha-server sh
```

#### Manual Backup & Restore
```bash
# Manual backup (saves current session state)
docker exec waha-manager python3 scripts/backup-sessions.py

# Manual restore (restores from backup and restarts session)
docker exec waha-manager python3 scripts/restore-session.py

# Restore with container shell access
docker exec -it waha-manager sh
cd /app
python3 scripts/backup-sessions.py
python3 scripts/restore-session.py
exit
```

#### View and Monitor Logs
```bash
# Setup logs (session creation/restoration)
docker exec waha-manager tail -f /app/logs/setup.log

# Backup logs (automated backup activity)
docker exec waha-manager tail -f /app/logs/backup.log

# View logs from host (data persisted on host)
tail -f ./waha-data/logs/setup.log
tail -f ./waha-data/logs/backup.log

# Docker container logs
docker-compose logs -f waha-manager
docker-compose logs -f waha-server
```

#### Backup File Management
```bash
# View current backup
cat ./waha-data/backups/default.json

# Manually edit backup (advanced users)
nano ./waha-data/backups/default.json

# Copy backup to another location
cp ./waha-data/backups/default.json ./my-backup-$(date +%Y%m%d).json

# Restore from a specific backup file
cp ./my-backup-20240101.json ./waha-data/backups/default.json
docker exec waha-manager python3 scripts/restore-session.py
```

## 🐳 Docker Services

### waha-server
- **Image**: `devlikeapro/waha:latest`
- **Port**: 3000
- **Purpose**: Main WAHA API server
- **Volumes**: Session data persistence

### waha-manager
- **Build**: Custom Alpine Python container
- **Purpose**: Session management, backup, and restoration
- **Cron Jobs**: Automated backup every 5 minutes
- **Volumes**: Backup and log persistence

## 🔍 Troubleshooting

### Check Container Status
```bash
docker-compose ps
```

### View Real-time Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f waha-manager
docker-compose logs -f waha-server
```

### Session Not Starting
1. Check if session exists: Visit http://localhost:3000
2. Check setup logs: `docker exec waha-manager tail -20 /app/logs/setup.log`
3. Manually restore: `docker exec waha-manager python3 scripts/restore-session.py`
4. Connect to container: `docker exec -it waha-manager sh` and run scripts manually

### Webhook Not Working
1. Verify webhook URL in session config
2. Check if session is active and configured
3. Test webhook endpoint independently
4. Review WAHA logs for webhook delivery attempts
5. Connect to container and check config: `docker exec -it waha-manager cat /app/config/session-configs/default.json`

### Backup Issues
1. Check backup logs: `docker exec waha-manager tail -20 /app/logs/backup.log`
2. Verify backup file exists: `ls -la waha-data/backups/`
3. Check file permissions on host directories
4. Manual backup test: `docker exec -it waha-manager python3 scripts/backup-sessions.py`

### Container Issues
```bash
# Restart specific container
docker-compose restart waha-manager
docker-compose restart waha-server

# Rebuild container (after code changes)
docker-compose build waha-manager
docker-compose up -d waha-manager

# View container status
docker-compose ps

# Check container health
docker exec waha-manager ps aux
docker exec waha-server ps aux

# Container resource usage
docker stats waha-manager waha-server
```

### Configuration Issues
```bash
# Verify environment variables in container
docker exec waha-manager env | grep WAHA

# Check if session config exists
docker exec waha-manager ls -la /app/config/session-configs/

# Verify API connectivity
docker exec waha-manager curl -H "X-API-Key: $WAHA_API_KEY" http://waha-server:3000/api/sessions
```

## 🔐 Security Considerations

1. **Change API Key**: Update `WAHA_API_KEY` in `.env` for production
2. **Webhook Security**: Use HMAC keys for webhook validation
3. **Network Security**: Configure firewall rules for port 3000
4. **Backup Security**: Backup files contain session tokens - secure appropriately

## 📊 Monitoring

### Health Checks

**WAHA API Health:**
```bash
curl -H "X-API-Key: waha-2024-secure-api-key-12345" http://localhost:3000/api/sessions
```

**Session Status:**
```bash
curl -H "X-API-Key: waha-2024-secure-api-key-12345" http://localhost:3000/api/sessions/default
```

### Log Monitoring

Monitor the system through log files:
- `waha-data/logs/setup.log` - Session setup and restoration
- `waha-data/logs/backup.log` - Backup operations

## 🔄 Updates and Maintenance

### Update WAHA Server
```bash
docker-compose pull waha-server
docker-compose up -d waha-server
```

### Rebuild Manager Container
```bash
docker-compose build waha-manager
docker-compose up -d waha-manager
```

### Clean Restart
```bash
docker-compose down
docker-compose up -d
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with `docker-compose up -d`
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review container logs for error messages
3. Check WAHA documentation: https://waha.devlike.pro/
4. Open an issue in this repository

---

**Note**: This setup is designed for development and small-scale production use. For large-scale production deployments, consider additional security hardening, monitoring, and backup strategies.



● Perfect! Now the README includes comprehensive instructions for:

  📋 Container Access & Manual Operations

  Container Shell Access

  - docker exec -it waha-manager sh - Access manager container
  - docker exec -it waha-server sh - Access WAHA server container

  Manual Scripts

  - Quick backup: docker exec waha-manager python3
  scripts/backup-sessions.py
  - Quick restore: docker exec waha-manager python3
  scripts/restore-session.py
  - Interactive mode: Connect to container and run scripts manually

  Log Monitoring

  - Container logs: docker exec waha-manager tail -f /app/logs/setup.log
  - Host logs: tail -f ./waha-data/logs/setup.log
  - Docker logs: docker-compose logs -f waha-manager

  Backup Management

  - View backup: cat ./waha-data/backups/default.json
  - Copy backup: cp ./waha-data/backups/default.json ./my-backup-$(date
  +%Y%m%d).json
  - Restore from file: Copy backup to default.json and run restore script

  Troubleshooting

  - Container health: docker-compose ps and docker stats
  - Environment check: docker exec waha-manager env | grep WAHA
  - API connectivity: docker exec waha-manager curl -H "X-API-Key:
  $WAHA_API_KEY" http://waha-server:3000/api/sessions
  - Container restart: docker-compose restart waha-manager

  This gives users complete control over their WAHA setup with easy
  container access and manual backup/restore capabilities! 🚀