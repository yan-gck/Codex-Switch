@echo off
setlocal
cd /d "%~dp0"

rem Prefer pyw (installed with python.org), then pythonw, then python.
where pyw >nul 2>nul
if %errorlevel%==0 (
  start "Codex API Switcher" pyw -3 "%~dp0app.py"
  exit /b 0
)

where pythonw >nul 2>nul
if %errorlevel%==0 (
  start "Codex API Switcher" pythonw "%~dp0app.py"
  exit /b 0
)

where python >nul 2>nul
if %errorlevel%==0 (
  python "%~dp0app.py"
  exit /b 0
)

echo Python 3.10+ not found. Please install Python from https://www.python.org/downloads/
pause
exit /b 1
