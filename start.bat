@echo off
echo 🚀 Starting WAHA Server with Session Management...
echo.

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running. Please start Docker Desktop first.
    pause
    exit /b 1
)

REM Check if docker-compose is available
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ docker-compose is not installed. Please install Docker Desktop with docker-compose.
    pause
    exit /b 1
)

echo ✅ Docker is running
echo ✅ docker-compose is available
echo.

REM Create necessary directories
echo 📁 Creating data directories...
mkdir "waha-data" 2>nul
mkdir "waha-data\sessions" 2>nul
mkdir "waha-data\backups" 2>nul
mkdir "waha-data\logs" 2>nul
echo ✅ Data directories created
echo.

REM Start the services
echo 🐳 Starting Docker containers...
docker-compose up -d

if %errorlevel% equ 0 (
    echo.
    echo 🎉 WAHA Server started successfully!
    echo.
    echo 📊 Access the WAHA dashboard at: http://localhost:3000
    echo 🔑 API Key: waha-2024-secure-api-key-12345
    echo.
    echo 📋 Useful commands:
    echo   View logs:           docker-compose logs -f
    echo   Stop server:         docker-compose down
    echo   Restart server:      docker-compose restart
    echo   Manual backup:       docker exec waha-manager python3 scripts/backup-sessions.py
    echo   Manual restore:      docker exec waha-manager python3 scripts/restore-session.py
    echo.
    echo 📝 Check README.md for detailed configuration and troubleshooting.
    echo.
    pause
) else (
    echo ❌ Failed to start containers. Check the logs with: docker-compose logs
    pause
    exit /b 1
)