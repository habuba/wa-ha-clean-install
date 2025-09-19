# Configuration Guide

## 🔧 Initial Setup

### 1. API Key Configuration

**Security First**: Change the default API key in `.env`:

```env
WAHA_API_KEY=your-secure-random-api-key-here
```

**Generate a secure key:**
```bash
# Linux/Mac
openssl rand -hex 32

# Or use online generator
# https://www.uuidgenerator.net/api/guid
```

### 2. Session Configuration

Edit `waha-manager/config/session-configs/default.json` to customize your WhatsApp session:

#### Basic Configuration
```json
{
  "name": "default",
  "config": {
    "noweb": {
      "markOnline": true,
      "store": {
        "enabled": true,
        "fullSync": true
      }
    }
  }
}
```

#### With Webhooks
```json
{
  "name": "default",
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
          "message.reaction",
          "chat.archive",
          "chat.update"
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
    ]
  }
}
```

### 3. Multiple Sessions

To configure multiple WhatsApp sessions, edit `waha-manager/config/waha-config.json`:

```json
{
  "server": {
    "host": "waha-server",
    "port": 3000,
    "api_key": "your-api-key"
  },
  "sessions": [
    {
      "name": "business",
      "engine": "NOWEB",
      "config": {
        "noweb": {
          "store": {
            "enabled": true,
            "fullSync": true
          }
        }
      }
    },
    {
      "name": "personal",
      "engine": "NOWEB",
      "config": {
        "noweb": {
          "store": {
            "enabled": true,
            "fullSync": true
          }
        }
      }
    }
  ]
}
```

Then create corresponding config files:
- `waha-manager/config/session-configs/business.json`
- `waha-manager/config/session-configs/personal.json`

## 🔗 Webhook Configuration

### Webhook Events

Available events you can subscribe to:

```json
"events": [
  "session.status",        // Session connection status
  "message",              // New messages
  "message.reaction",     // Message reactions
  "message.revoked",      // Deleted messages
  "chat.archive",         // Chat archived/unarchived
  "chat.update",          // Chat updates
  "contact.update",       // Contact information changes
  "group.update",         // Group information changes
  "group.participant.update" // Group participant changes
]
```

### Webhook Security

**HMAC Validation**: Secure your webhooks with HMAC:

```json
"hmac": {
  "key": "your-secret-key"
}
```

**Custom Headers**: Add authentication headers:

```json
"customHeaders": {
  "Authorization": "Bearer your-token",
  "X-Custom-Header": "custom-value"
}
```

### Retry Configuration

Configure retry behavior for failed webhook deliveries:

```json
"retries": {
  "delaySeconds": 2,      // Initial delay
  "attempts": 15,         // Max retry attempts
  "policy": "exponential" // exponential or linear
}
```

## 🗄️ Database Configuration

### Store Configuration

Enable message and media storage:

```json
"store": {
  "enabled": true,         // Enable message storage
  "fullSync": true        // Sync all messages on startup
}
```

### Media Configuration

Configure media handling:

```json
"media": {
  "enabled": true,         // Enable media download
  "lifetime": 604800      // Media lifetime in seconds (7 days)
}
```

## 🔐 Advanced Security

### Production API Key

Generate a strong API key for production:

```bash
# 256-bit key
openssl rand -base64 32

# Or UUID format
uuidgen
```

### Webhook Endpoint Security

**HTTPS Only**: Always use HTTPS for webhook endpoints in production.

**IP Whitelisting**: Configure your webhook server to only accept requests from your WAHA server IP.

**Rate Limiting**: Implement rate limiting on your webhook endpoints.

### Environment Isolation

Use different configurations for different environments:

```bash
# Development
cp .env .env.development

# Production
cp .env .env.production
```

## 🔄 Backup Configuration

### Automatic Backup Settings

Modify backup frequency in `waha-manager/Dockerfile`:

```dockerfile
# Every 5 minutes (default)
RUN echo "*/5 * * * * cd /app && python3 /app/scripts/backup-sessions.py >> /app/logs/backup.log 2>&1" >> /etc/crontabs/root

# Every hour
RUN echo "0 * * * * cd /app && python3 /app/scripts/backup-sessions.py >> /app/logs/backup.log 2>&1" >> /etc/crontabs/root

# Every 30 minutes
RUN echo "*/30 * * * * cd /app && python3 /app/scripts/backup-sessions.py >> /app/logs/backup.log 2>&1" >> /etc/crontabs/root
```

### External Backup Storage

For production, consider backing up to external storage:

```bash
# Sync to S3
aws s3 sync ./waha-data/backups/ s3://your-backup-bucket/waha-backups/

# Sync to remote server
rsync -av ./waha-data/backups/ user@backup-server:/backups/waha/
```

## 🌐 Network Configuration

### Custom Ports

Change the exposed port in `docker-compose.yml`:

```yaml
services:
  waha-server:
    ports:
      - "8080:3000"  # Access on port 8080 instead of 3000
```

### Reverse Proxy

Example Nginx configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}
```

## 📊 Monitoring Configuration

### Health Check Endpoints

Add health checks to `docker-compose.yml`:

```yaml
services:
  waha-server:
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000/api/sessions"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### Log Configuration

Configure log levels in WAHA:

```env
WAHA_LOG_LEVEL=debug  # debug, info, warn, error
```

## 🔧 Troubleshooting Configuration

### Debug Mode

Enable debug logging:

```json
{
  "server": {
    "debug": true,
    "logLevel": "debug"
  }
}
```

### Container Resource Limits

Add resource limits in `docker-compose.yml`:

```yaml
services:
  waha-server:
    deploy:
      resources:
        limits:
          memory: 1G
          cpus: '0.5'
        reservations:
          memory: 512M
          cpus: '0.25'
```