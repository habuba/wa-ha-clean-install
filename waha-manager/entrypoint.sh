#!/bin/bash

# Function to log with timestamp
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S.%3N')] [ENTRYPOINT] $1"
}

log "Starting WAHA Manager container..."
log "Environment: WAHA_API_KEY=${WAHA_API_KEY:0:10}***, WAHA_HOST=${WAHA_HOST}, WAHA_PORT=${WAHA_PORT}"

# Wait for WAHA to be ready
log "Waiting for WAHA server to be ready at http://${WAHA_HOST}:${WAHA_PORT}..."
start_time=$(date +%s)
while ! curl -s -H "X-API-Key: ${WAHA_API_KEY}" "http://${WAHA_HOST}:${WAHA_PORT}/api/sessions" > /dev/null; do
    current_time=$(date +%s)
    elapsed=$((current_time - start_time))
    log "Waiting for WAHA... (${elapsed}s elapsed)"
    sleep 5
done

wait_time=$(($(date +%s) - start_time))
log "WAHA server is ready! (took ${wait_time}s)"

# Ensure required directories exist with proper permissions
log "Creating required directories..."
mkdir -p /app/backups /app/logs
chmod 755 /app/backups /app/logs
log "Required directories created with proper permissions"

# Verify directories exist
if [ ! -d "/app/backups" ] || [ ! -d "/app/logs" ]; then
    log "ERROR: Failed to create required directories"
    exit 1
fi

# Copy session config to backups if no backup exists (fresh installation)
if [ ! -f /app/backups/default.json ]; then
    log "No backup found, checking for session config..."
    if [ -f /app/config/session-configs/default.json ]; then
        log "Found session config, copying to backup..."
        cp /app/config/session-configs/default.json /app/backups/default.json 2>/dev/null || true
        log "Session config copied to /app/backups/default.json"
        log "Will apply session config during setup..."
    else
        log "ERROR: No session config found at /app/config/session-configs/default.json"
        log "Please create a session configuration file before starting."
        exit 1
    fi
else
    log "Backup file already exists at /app/backups/default.json"
fi

# Run initial session setup
log "Starting session setup process..."
python3 /app/scripts/setup-sessions.py
setup_exit_code=$?

if [ $setup_exit_code -eq 0 ]; then
    log "Session setup completed successfully"
else
    log "Session setup failed with exit code $setup_exit_code"
fi

# Start cron daemon
log "Starting backup scheduler (cron daemon)..."
crond -f -d 8 &
cron_pid=$!
log "Backup scheduler started with PID $cron_pid"

# Keep container running
log "WAHA Manager started successfully. Monitoring logs..."
log "Container will now monitor backup and setup logs"
tail -f /app/logs/backup.log /app/logs/setup.log 2>/dev/null || sleep infinity