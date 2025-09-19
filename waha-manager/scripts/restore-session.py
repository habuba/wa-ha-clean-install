#!/usr/bin/env python3

import json
import os
import requests
import sys
from pathlib import Path

def log(message):
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]  # Include milliseconds
    formatted_message = f"[{timestamp}] [RESTORE] {message}"
    print(formatted_message)
    # Also log to file
    with open("/app/logs/setup.log", "a") as f:
        f.write(f"{formatted_message}\n")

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

def load_backup_data():
    """Load session data from backup"""
    backup_file = Path("/app/backups/default.json")
    if backup_file.exists():
        try:
            with open(backup_file, 'r', encoding='utf-8') as f:
                log("Loading backup data from default.json")
                return json.load(f)
        except Exception as e:
            log(f"Error reading backup default.json: {e}")
    else:
        log("No backup file found at /app/backups/default.json")
    return None

def restore_session(base_url, api_key, session_name, backup_data):
    """Restore session using PUT /api/sessions/{session} with backup data"""
    headers = {
        'Content-Type': 'application/json',
        'X-API-Key': api_key
    }

    try:
        log(f"Restoring session '{session_name}' from backup...")

        restore_payload = {
            "config": backup_data.get('config', {})
        }

        response = requests.put(
            f"{base_url}/api/sessions/{session_name}",
            headers=headers,
            json=restore_payload,
            timeout=10
        )

        if response.status_code in [200, 201]:
            log(f"Session '{session_name}' restored from backup successfully")
            return True
        else:
            log(f"Failed to restore session '{session_name}': {response.status_code} - {response.text}")
            return False

    except Exception as e:
        log(f"Error restoring session '{session_name}': {e}")
        return False

def restart_session(base_url, api_key, session_name):
    """Restart session using POST /api/sessions/{session}/restart"""
    headers = {
        'Content-Type': 'application/json',
        'X-API-Key': api_key
    }

    try:
        log(f"Restarting session '{session_name}'...")
        response = requests.post(
            f"{base_url}/api/sessions/{session_name}/restart",
            headers=headers,
            timeout=10
        )

        if response.status_code in [200, 201]:
            result = response.json()
            status = result.get('status', 'unknown')
            log(f"Session '{session_name}' restarted successfully (Status: {status})")
            return True
        else:
            log(f"Failed to restart session '{session_name}': {response.status_code} - {response.text}")
            return False

    except Exception as e:
        log(f"Error restarting session '{session_name}': {e}")
        return False

def main():
    session_name = "default"

    log(f"Starting restore for session '{session_name}'...")

    # Create restore lock to prevent backup during restore
    restore_lock = Path("/app/backups/.restore_in_progress")
    try:
        restore_lock.touch()
        log("Created restore lock to prevent backup interference")
    except Exception as e:
        log(f"Warning: Could not create restore lock: {e}")

    try:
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

        # Load backup data
        backup_data = load_backup_data()
        if not backup_data:
            log("ERROR: No backup data found to restore")
            return 1

        # Restore session configuration
        if restore_session(base_url, api_key, session_name, backup_data):
            # Restart the session
            if restart_session(base_url, api_key, session_name):
                log("Restore completed successfully!")
                return 0
            else:
                log("Session restored but restart failed")
                return 1
        else:
            log("Failed to restore session")
            return 1

    finally:
        # Always remove the restore lock
        try:
            if restore_lock.exists():
                restore_lock.unlink()
                log("Removed restore lock")
        except Exception as e:
            log(f"Warning: Could not remove restore lock: {e}")

if __name__ == "__main__":
    # Ensure log directory exists
    os.makedirs("/app/logs", exist_ok=True)
    sys.exit(main())