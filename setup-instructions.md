# Setup Instructions for Enhanced WAHA in Existing n8n Directory

## What You Need to Do

### 1. Clone the WAHA server files into your n8n directory

```bash
cd ~/n8n
git clone https://github.com/habuba/wa-ha-clean-install waha-server
```

### 2. Update your .env file

Add these variables to your existing `~/n8n/.env` file:

```bash
# Add these lines to your .env file
WAHA_API_KEY=your_secure_api_key_here
WAHA_HOST=waha-server
WAHA_PORT=3000
WAHA_DASHBOARD_USERNAME=admin
WAHA_DASHBOARD_PASSWORD=your_dashboard_password
```

### 3. Replace your docker-compose.yml

```bash
cd ~/n8n
# Backup your current file
cp docker-compose.yml docker-compose.yml.backup

# Copy the new combined version (you'll need to create this file manually or copy from the repository)
# Replace the content of docker-compose.yml with the updated version
```

### 4. Create the WAHA data directory structure

```bash
cd ~/n8n
mkdir -p waha-data/sessions
mkdir -p waha-data/backups
mkdir -p waha-data/logs
mkdir -p waha-data/media
chmod 755 waha-data waha-data/*
```

### 5. Configure WAHA session

```bash
# Edit the session configuration
nano waha-server/waha-manager/config/session-configs/default.json
```

Update the webhook URL to point to your n8n instance:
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
        "url": "https://n8n.37.27.89.162.nip.io/webhook/waha",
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

### 6. Stop and restart your services

```bash
cd ~/n8n
docker-compose down
docker-compose up -d
```

### 7. Verify everything is working

```bash
# Check all containers are running
docker-compose ps

# Check logs
docker-compose logs -f

# Test the enhanced WAHA API
curl -H "X-API-Key: your_api_key" http://localhost:9278/api/sessions
```

## What Changes

- **Replaces** your basic `waha` service with enhanced `waha-server` + `waha-manager`
- **Adds** automatic session backup every 5 minutes
- **Adds** session restore on container restart
- **Keeps** all your existing services (n8n, greenapi, postgres) unchanged
- **Uses** the same directory structure (`~/n8n/`)
- **Compatible** with your existing systemd service

## Directory Structure After Setup

```
~/n8n/
├── docker-compose.yml              # Updated with enhanced WAHA
├── .env                           # Updated with WAHA variables
├── data/                          # n8n data (unchanged)
├── ssl/                           # SSL certificates (unchanged)
├── greenapi-router/               # GreenAPI config (unchanged)
├── scripts/                       # Database scripts (unchanged)
├── waha-server/                   # New: Enhanced WAHA files
│   ├── waha-manager/              # Session management
│   └── ...                        # Other WAHA files
└── waha-data/                     # New: WAHA data
    ├── sessions/                  # Session files
    ├── backups/                   # Automatic backups
    ├── logs/                      # Manager logs
    └── media/                     # Downloaded media
```

## Enhanced Features You Get

1. **Automatic session backup** every 5 minutes to `waha-data/backups/`
2. **Session restore** when containers restart
3. **Better logging** in `waha-data/logs/`
4. **Manual backup/restore** commands available
5. **Session configuration templates**

## Manual Management Commands

```bash
# Manual backup
docker exec waha-manager python3 scripts/backup-sessions.py

# Manual restore
docker exec waha-manager python3 scripts/restore-session.py

# View logs
docker exec waha-manager tail -f /app/logs/setup.log
docker exec waha-manager tail -f /app/logs/backup.log
```

Your existing systemd service will continue to work without any changes!