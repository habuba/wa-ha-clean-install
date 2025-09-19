#!/usr/bin/env python3

import json
import os
import requests
import sys
from datetime import datetime
from pathlib import Path

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")

def get_config():
    """Get configuration from environment variables"""
    config = {
        "server": {
            "host": os.getenv("WAHA_HOST", "waha-server"),
            "port": int(os.getenv("WAHA_PORT", "3000")),
            "api_key": os.getenv("WAHA_API_KEY", "waha-2024-secure-api-key-12345")
        }
    }

    return config

def get_session_data(base_url, api_key, session_name):
    """Get detailed session data from API"""
    headers = {'X-API-Key': api_key}

    try:
        response = requests.get(f"{base_url}/api/sessions/{session_name}", headers=headers, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            log(f"Failed to get session {session_name}: {response.status_code}")
            return None
    except Exception as e:
        log(f"Error getting session {session_name}: {e}")
        return None

def get_all_sessions(base_url, api_key):
    """Get list of all sessions"""
    headers = {'X-API-Key': api_key}

    try:
        response = requests.get(f"{base_url}/api/sessions", headers=headers, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            log(f"Failed to get sessions list: {response.status_code}")
            return []
    except Exception as e:
        log(f"Error getting sessions list: {e}")
        return []

def create_backup_directory():
    """Create backup directory structure"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = Path(f"/app/backups/sessions_{timestamp}")
    backup_dir.mkdir(parents=True, exist_ok=True)

    # Also create a 'latest' symlink
    latest_dir = Path("/app/backups/latest")
    if latest_dir.exists():
        if latest_dir.is_symlink():
            latest_dir.unlink()
        elif latest_dir.is_dir():
            import shutil
            shutil.rmtree(latest_dir)

    return backup_dir, latest_dir

def backup_sessions():
    """Simple backup function - saves exact API response as default.json"""
    log("Starting simple session backup...")

    # Check if restore is in progress
    restore_lock = Path("/app/backups/.restore_in_progress")
    if restore_lock.exists():
        log("Restore in progress, skipping backup to avoid overwrite")
        return 0

    # Get configuration
    config = get_config()
    server_config = config["server"]
    host = server_config["host"]
    port = server_config["port"]
    api_key = server_config["api_key"]

    if not api_key:
        log("ERROR: API key not found")
        return 1

    base_url = f"http://{host}:{port}"

    # Simple backup - get exact session data from API
    try:
        detailed_data = get_session_data(base_url, api_key, "default")
        if detailed_data:
            # Save exact API response as default.json
            backup_file = Path("/app/backups/default.json")
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(detailed_data, f, indent=2, ensure_ascii=False)

            log(f"Session 'default' backed up successfully to {backup_file}")
            log("Saved exact API response without modifications")
            return 0
        else:
            log("Failed to get default session data")
            return 1

    except Exception as e:
        log(f"Error backing up session: {e}")
        return 1

def cleanup_old_backups(keep_count=50):
    """Clean up old backup directories, keeping only the most recent ones"""
    backups_dir = Path("/app/backups")
    if not backups_dir.exists():
        return

    # Get all session backup directories
    backup_dirs = [d for d in backups_dir.iterdir()
                  if d.is_dir() and d.name.startswith('sessions_') and d.name != 'latest']

    # Sort by creation time (newest first)
    backup_dirs.sort(key=lambda x: x.stat().st_mtime, reverse=True)

    # Remove old backups
    for old_backup in backup_dirs[keep_count:]:
        try:
            import shutil
            shutil.rmtree(old_backup)
            log(f"Removed old backup: {old_backup.name}")
        except Exception as e:
            log(f"Warning: Could not remove old backup {old_backup.name}: {e}")

if __name__ == "__main__":
    sys.exit(backup_sessions())