@echo off
echo 🚀 Setting up WAHA Server with Session Management...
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

REM Create environment file if it doesn't exist
if not exist ".env" (
    echo 📄 Creating .env file from template...
    copy ".env.example" ".env" >nul
    echo ✅ .env file created - please edit it if needed
) else (
    echo ✅ .env file already exists
)
echo.

REM Create all necessary directories
echo 📁 Creating required data directories...
mkdir "waha-data" 2>nul
mkdir "waha-data\sessions" 2>nul
mkdir "waha-data\backups" 2>nul
mkdir "waha-data\logs" 2>nul
mkdir "waha-data\media" 2>nul

echo ✅ Created directories:
echo    - waha-data\sessions  (WAHA session files)
echo    - waha-data\backups   (Session backup files)
echo    - waha-data\logs      (Setup and backup logs)
echo    - waha-data\media     (Downloaded media files)
echo.

REM Verify session config exists
if not exist "waha-manager\config\session-configs\default.json" (
    echo ❌ Session configuration not found at waha-manager\config\session-configs\default.json
    echo    Please create the session configuration file.
    pause
    exit /b 1
) else (
    echo ✅ Session configuration found
)
echo.

REM Build and start the services
echo 🐳 Building and starting Docker containers...
docker-compose down >nul 2>&1
docker-compose build
docker-compose up -d

if %errorlevel% equ 0 (
    echo.
    echo 🎉 WAHA Server started successfully!
    echo.
    echo 📊 Access the WAHA dashboard at: http://localhost:3000
    for /f "tokens=2 delims==" %%a in ('findstr WAHA_API_KEY .env') do echo 🔑 API Key: %%a
    echo.
    echo 📋 Useful commands:
    echo   View logs:           docker-compose logs -f
    echo   Stop server:         docker-compose down
    echo   Restart server:      docker-compose restart
    echo   Manual backup:       docker exec waha-manager python3 scripts/backup-sessions.py
    echo   Manual restore:      docker exec waha-manager python3 scripts/restore-session.py
    echo   Check status:        docker-compose ps
    echo.
    echo 📂 Data directories created:
    echo   Sessions: %cd%\waha-data\sessions
    echo   Backups:  %cd%\waha-data\backups
    echo   Logs:     %cd%\waha-data\logs
    echo   Media:    %cd%\waha-data\media
    echo.
    echo 📝 Check README.md for detailed configuration and troubleshooting.
    echo.
    echo ⏱️  Automatic session setup will complete in ~30 seconds.
    echo     Monitor with: docker-compose logs -f waha-manager
    echo.
    pause
) else (
    echo ❌ Failed to start containers. Check the logs with: docker-compose logs
    pause
    exit /b 1
)