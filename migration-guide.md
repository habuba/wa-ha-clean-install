# Migration Guide: Combined n8n + Enhanced WAHA Setup

## Recommended Directory Structure

```
~/services/                           # Main services directory
├── docker-compose.yml                # Combined services file
├── .env                             # Environment variables
├── n8n/                             # n8n specific files (moved from ~/n8n/)
│   ├── data/                        # n8n data directory
│   ├── sqlite/                      # SQLite data (if used)
│   ├── ssl/                         # SSL certificates
│   ├── custom/                      # Custom n8n extensions
│   ├── greenapi-router/             # GreenAPI router config
│   ├── nginx_greenapi.conf          # Nginx config for GreenAPI
│   ├── greenapi.htpasswd           # Auth file for GreenAPI
│   ├── sessions.json               # Legacy WAHA sessions (optional)
│   ├── media/                      # Legacy WAHA media (optional)
│   └── scripts/                    # Database init scripts
└── waha-server/                    # Enhanced WAHA from repository
    ├── waha-manager/               # WAHA manager service
    │   ├── Dockerfile
    │   ├── entrypoint.sh
    │   ├── scripts/
    │   └── config/
    └── waha-data/                  # WAHA data directory
        ├── sessions/               # WAHA session files
        ├── backups/               # Session backups
        ├── logs/                  # Setup and backup logs
        └── media/                 # Downloaded media files
```

## Migration Steps

### 1. Create Services Directory and Move Files

```bash
# Create the new services directory structure
mkdir -p ~/services
cd ~/services

# Clone the enhanced WAHA repository
git clone https://github.com/habuba/wa-ha-clean-install waha-server

# Move n8n files to the new structure
mkdir -p n8n
mv ~/n8n/* n8n/
mv ~/n8n/.env .env  # Move .env to root level

# Copy the combined docker-compose.yml
cp waha-server/combined-docker-compose.yml docker-compose.yml

# Make sure all scripts are executable
chmod +x waha-server/setup.sh
chmod +x waha-server/waha-manager/entrypoint.sh
```

### 2. Update Environment Variables

```bash
# Edit the main .env file
nano .env
```

Ensure your .env contains all required variables:
```bash
# n8n Authentication
N8N_BASIC_AUTH_USER=your_n8n_user
N8N_BASIC_AUTH_PASSWORD=your_n8n_password

# Database Configuration
DB_NAME=your_db_name
DB_USER=your_db_user
DB_PASSWORD=your_db_password

# WAHA Configuration
WAHA_API_KEY=your_secure_api_key_here
WAHA_HOST=waha-server
WAHA_PORT=3000
WAHA_DASHBOARD_USERNAME=admin
WAHA_DASHBOARD_PASSWORD=your_dashboard_password
```

### 3. Configure WAHA Sessions

```bash
# Configure the default session for enhanced WAHA
nano waha-server/waha-manager/config/session-configs/default.json
```

Update with your webhook URLs:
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

### 4. Stop Old Services and Start New Combined Setup

```bash
# Stop the old n8n services
cd ~/n8n
docker-compose down

# Start the new combined services
cd ~/services
docker-compose up -d
```

### 5. Verify All Services Are Running

```bash
# Check all containers status
docker-compose ps

# Check logs
docker-compose logs -f

# Test services individually
# n8n
curl -k https://n8n.37.27.89.162.nip.io/

# WAHA API
curl -H "X-API-Key: your_api_key" http://localhost:9278/api/sessions

# PostgreSQL
docker exec whatsapp-sync-db pg_isready -U ${DB_USER} -d ${DB_NAME}
```

## Service Access Points

After migration, your services will be available at:

- **n8n**: https://n8n.37.27.89.162.nip.io/ (port 443)
- **Enhanced WAHA**: http://your-server-ip:9278 (port 9278)
- **GreenAPI SSL**: ports 444, 445
- **PostgreSQL**: localhost:5432

## Key Differences from Old Setup

### Enhanced WAHA Features
- **Automatic session backup** every 5 minutes
- **Session restore** on container restart
- **Better session management** with waha-manager
- **Comprehensive logging** in waha-data/logs/
- **Configuration templates** for consistent setup

### Network Improvements
- All services on **single shared network** (app-network)
- **Better inter-service communication**
- **Consistent restart policies**

### Volume Management
- **Organized directory structure**
- **Persistent data separation**
- **Easier backup and maintenance**

## Rollback Plan

If you need to rollback to the old setup:

```bash
# Stop new services
cd ~/services
docker-compose down

# Restore old n8n setup
cd ~/n8n
docker-compose up -d

# Move files back if needed
mv ~/services/n8n/* ~/n8n/
```

## Troubleshooting

### Port Conflicts
If you get port conflicts, check what's running:
```bash
netstat -tlnp | grep :443
netstat -tlnp | grep :9278
```

### Container Communication Issues
Check network connectivity:
```bash
docker exec n8n ping waha-server
docker exec waha-manager ping postgres
```

### Database Connection Issues
Verify PostgreSQL is healthy:
```bash
docker-compose logs postgres
docker exec whatsapp-sync-db psql -U ${DB_USER} -d ${DB_NAME} -c "SELECT version();"
```

### WAHA Session Issues
Check WAHA manager logs:
```bash
docker exec waha-manager tail -f /app/logs/setup.log
docker exec waha-manager tail -f /app/logs/backup.log
```