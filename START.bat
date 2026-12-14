@echo off
cd /d "%~dp0"
where node >nul 2>nul || (echo Node.js is required. & pause & exit /b 1)
start "TourCraft HTTP" cmd /k node dev-server.cjs
timeout /t 2 /nobreak >nul
start "" http://localhost:8080
