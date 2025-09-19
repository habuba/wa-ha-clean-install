FROM python:3.11-alpine

# Install required packages
RUN apk add --no-cache curl bash

# Install Python packages
RUN pip install --no-cache-dir requests

# Create app directory
WORKDIR /app

# Copy scripts
COPY scripts/ /app/scripts/
COPY config/ /app/config/

# Make scripts executable
RUN chmod +x /app/scripts/*.py

# Set up cron with PATH
RUN echo "PATH=/usr/local/bin:/usr/bin:/bin" > /etc/crontabs/root && \
    echo "*/5 * * * * cd /app && python3 /app/scripts/backup-sessions.py >> /app/logs/backup.log 2>&1" >> /etc/crontabs/root

# Create directories
RUN mkdir -p /app/logs /app/backups

# Entry point script
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

CMD ["/app/entrypoint.sh"]