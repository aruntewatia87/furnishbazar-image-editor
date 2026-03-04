@echo off
setlocal

set "SCRIPT_DIR=%~dp0"

start "Backend" cmd /k ""%SCRIPT_DIR%start_backend.bat""
timeout /t 2 >nul
start "Frontend" cmd /k ""%SCRIPT_DIR%start_frontend.bat""

echo Started backend and frontend in separate cmd windows.
