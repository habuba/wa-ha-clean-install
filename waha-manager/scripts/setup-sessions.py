#!/usr/bin/env python3

import json
import time
import requests
import sys
import os
from pathlib import Path

def log(message):
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]  # Include milliseconds
    formatted_message = f"[{timestamp}] [SETUP] {message}"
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
        },
        "sessions": [
            {
                "name": "default",
                "engine": "NOWEB",
                "config": {
                    "noweb": {
                        "store": {
                            "enabled": True,
                            "fullSync": True
                        }
                    }
                }
            }
        ]
    }

    return config

def wait_for_waha(base_url, api_key, max_attempts=30):
    """Wait for WAHA API to be ready"""
    headers = {'X-API-Key': api_key}
    start_wait = time.time()

    log(f"Waiting for WAHA API at {base_url}... (max {max_attempts} attempts)")

    for attempt in range(max_attempts):
        try:
            response = requests.get(f"{base_url}/api/sessions", headers=headers, timeout=5)
            if response.status_code == 200:
                wait_time = time.time() - start_wait
                log(f"WAHA API is ready! (took {wait_time:.2f} seconds)")
                return True
            else:
                log(f"API responded with status {response.status_code}, retrying...")
        except requests.exceptions.ConnectionError:
            if attempt % 5 == 0:
                log(f"Connection refused, waiting... attempt {attempt + 1}/{max_attempts}")
        except requests.exceptions.Timeout:
            if attempt % 5 == 0:
                log(f"Request timeout, waiting... attempt {attempt + 1}/{max_attempts}")
        except Exception as e:
            if attempt % 5 == 0:
                log(f"API check failed: {e}, attempt {attempt + 1}/{max_attempts}")
        time.sleep(2)

    total_wait_time = time.time() - start_wait
    log(f"ERROR: WAHA API failed to respond after {total_wait_time:.2f} seconds!")
    return False

def get_existing_sessions(base_url, api_key):
    """Get existing sessions"""
    headers = {'X-API-Key': api_key}

    try:
        response = requests.get(f"{base_url}/api/sessions", headers=headers, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            log(f"Failed to get sessions: {response.status_code}")
            return []
    except Exception as e:
        log(f"Error getting sessions: {e}")
        return []

def load_backup_data(session_name):
    """Load session data from simple backup (always default.json)"""
    backup_file = Path("/app/backups/default.json")
    if backup_file.exists():
        try:
            with open(backup_file, 'r', encoding='utf-8') as f:
                log(f"Loading backup data for session '{session_name}' from default.json")
                return json.load(f)
        except Exception as e:
            log(f"Error reading backup default.json: {e}")
    else:
        log("No backup file found at /app/backups/default.json")
    return None


def load_fallback_config(session_name):
    """Load session configuration from config folder"""
    config_file = Path(f"/app/config/session-configs/{session_name}.json")
    if config_file.exists():
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                log(f"Loading fallback config for session '{session_name}'")
                return json.load(f)
        except Exception as e:
            log(f"Error reading fallback config for {session_name}: {e}")
    else:
        log(f"No fallback config found for session '{session_name}' at {config_file}")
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

def create_session(base_url, api_key, session_config):
    """Create session using POST /api/sessions"""
    headers = {
        'Content-Type': 'application/json',
        'X-API-Key': api_key
    }

    session_name = session_config.get('name')

    try:
        create_payload = {
            "name": session_name,
            "config": session_config.get('config', {})
        }

        log(f"Creating session '{session_name}'...")
        response = requests.post(
            f"{base_url}/api/sessions",
            headers=headers,
            json=create_payload,
            timeout=10
        )

        if response.status_code in [200, 201]:
            log(f"Session '{session_name}' created successfully")
            return True
        elif response.status_code == 422 and "already exists" in response.text:
            log(f"Session '{session_name}' already exists, will try to update it")
            return True  # Continue with the flow to update/restore it
        else:
            log(f"Failed to create session '{session_name}': {response.status_code} - {response.text}")
            return False

    except Exception as e:
        log(f"Error creating session '{session_name}': {e}")
        return False

def start_session(base_url, api_key, session_name):
    """Start session using POST /api/sessions/{session}/start"""
    headers = {
        'Content-Type': 'application/json',
        'X-API-Key': api_key
    }

    try:
        log(f"Starting session '{session_name}'...")
        response = requests.post(
            f"{base_url}/api/sessions/{session_name}/start",
            headers=headers,
            timeout=10
        )

        if response.status_code in [200, 201]:
            result = response.json()
            status = result.get('status', 'unknown')
            log(f"Session '{session_name}' started successfully (Status: {status})")
            return True
        else:
            log(f"Failed to start session '{session_name}': {response.status_code} - {response.text}")
            return False

    except Exception as e:
        log(f"Error starting session '{session_name}': {e}")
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

def setup_session(base_url, api_key, session_config, existing_names):
    """Setup a session: restore from backup, fallback config, or create new, then start"""
    session_name = session_config.get('name')

    # Create restore lock to prevent backup during restore
    restore_lock = Path("/app/backups/.restore_in_progress")
    try:
        restore_lock.touch()
        log(f"Created restore lock for session '{session_name}'")
    except Exception as e:
        log(f"Warning: Could not create restore lock: {e}")

    try:
        # Check if session exists
        if session_name in existing_names:
            log(f"Session '{session_name}' already exists")

            # Try to restore from backup first
            backup_data = load_backup_data(session_name)
            if backup_data:
                log(f"Restoring session '{session_name}' from backup")
                restore_session(base_url, api_key, session_name, backup_data)
            else:
                # Try fallback config
                fallback_data = load_fallback_config(session_name)
                if fallback_data:
                    log(f"Restoring session '{session_name}' from fallback config")
                    restore_session(base_url, api_key, session_name, fallback_data)
                else:
                    log(f"No backup or fallback config found for session '{session_name}', keeping existing configuration")

            # Restart the session to ensure it's running with proper config
            if restart_session(base_url, api_key, session_name):
                log(f"Session '{session_name}' setup completed successfully")
                return True
            else:
                log(f"Failed to restart session '{session_name}'")
                return False
        else:
            log(f"Session '{session_name}' does not exist, creating...")

            # Priority: 1. Backup, 2. Fallback config, 3. Default config
            config_data = None
            config_source = "default"

            # Try backup first
            backup_data = load_backup_data(session_name)
            if backup_data:
                config_data = backup_data
                config_source = "backup"
                log(f"Will use backup configuration for session '{session_name}'")
            else:
                # Try fallback config
                fallback_data = load_fallback_config(session_name)
                if fallback_data:
                    config_data = fallback_data
                    config_source = "fallback"
                    log(f"Will use fallback configuration for session '{session_name}'")
                else:
                    log(f"No configuration source found, will use default for session '{session_name}'")

            # Create session
            if create_session(base_url, api_key, session_config):
                # If we have backup or fallback data, restore it
                if config_data and config_source in ["backup", "fallback"]:
                    log(f"Applying {config_source} configuration to session '{session_name}'")
                    if restore_session(base_url, api_key, session_name, config_data):
                        return start_session(base_url, api_key, session_name)
                    else:
                        # Restore failed, but session created - try to start anyway
                        log(f"Configuration restore failed for '{session_name}', starting with default config")
                        return start_session(base_url, api_key, session_name)
                else:
                    # No special config, start with default
                    log(f"Starting session '{session_name}' with default configuration")
                    return start_session(base_url, api_key, session_name)
            else:
                log(f"Failed to create session '{session_name}'")
                return False

        return False

    finally:
        # Always remove the restore lock
        try:
            if restore_lock.exists():
                restore_lock.unlink()
                log(f"Removed restore lock for session '{session_name}'")
        except Exception as e:
            log(f"Warning: Could not remove restore lock: {e}")

def main():
    from datetime import datetime
    start_time = datetime.now()
    log(f"Starting WAHA session setup... (PID: {os.getpid()})")

    # Load configuration
    log("Loading configuration from environment variables...")
    config = get_config()
    server_config = config["server"]
    host = server_config["host"]
    port = server_config["port"]
    api_key = server_config["api_key"]
    log(f"Configuration loaded: host={host}, port={port}, api_key={'***' + api_key[-4:] if api_key else 'None'}")

    if not api_key:
        log("ERROR: API key not found in configuration")
        return 1

    base_url = f"http://{host}:{port}"
    log(f"WAHA API endpoint: {base_url}")

    # Wait for WAHA to be ready
    log("Checking WAHA server availability...")
    if not wait_for_waha(base_url, api_key):
        log("ERROR: Failed to connect to WAHA server")
        return 1

    # Get existing sessions
    existing_sessions = get_existing_sessions(base_url, api_key)
    existing_names = [s.get('name') for s in existing_sessions]

    log(f"Found {len(existing_sessions)} existing sessions: {existing_names}")

    # Create configured sessions
    sessions_config = config.get('sessions', [])

    if not sessions_config:
        log("No sessions configured")
        return 0

    log(f"Setting up {len(sessions_config)} session(s)...")

    success_count = 0
    for session_config in sessions_config:
        session_name = session_config.get('name')
        log(f"Processing session '{session_name}' with config: {session_config}")

        if setup_session(base_url, api_key, session_config, existing_names):
            success_count += 1
            log(f"Successfully set up session '{session_name}'")
        else:
            log(f"Failed to set up session '{session_name}'")

        time.sleep(2)  # Small delay between sessions

    # Final verification
    log("Verifying setup...")
    final_sessions = get_existing_sessions(base_url, api_key)

    # Calculate execution time
    end_time = datetime.now()
    execution_time = (end_time - start_time).total_seconds()

    log(f"Setup complete! {success_count}/{len(sessions_config)} sessions created successfully")
    log(f"Total sessions: {len(final_sessions)}")
    log(f"Execution time: {execution_time:.2f} seconds")

    for session in final_sessions:
        name = session.get('name', 'unknown')
        status = session.get('status', 'unknown')
        engine = session.get('engine', {}).get('engine', 'unknown')
        log(f"  - {name}: {status} (engine: {engine})")

    if success_count == len(sessions_config) and len(final_sessions) > 0:
        log("✅ All sessions configured successfully!")
    else:
        log("⚠️  Some sessions may need attention")

    return 0

if __name__ == "__main__":
    # Ensure log directory exists
    os.makedirs("/app/logs", exist_ok=True)
    sys.exit(main())