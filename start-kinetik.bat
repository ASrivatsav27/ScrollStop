@echo off
title ScrollStop Studio - local site + Cloudflare tunnel
cd /d "%~dp0"
echo.
echo  SCROLLSTOP STUDIO  ^|  starting local site on http://localhost:3000
echo.
where node >nul 2>nul
if %errorlevel%==0 (
  start "Kinetik site (localhost:3000)" cmd /k "npx --yes serve out -l 3000"
) else (
  start "Kinetik site (localhost:3000)" cmd /k "cd out && python -m http.server 3000"
)
if not exist "%~dp0cloudflared.exe" (
  echo Downloading cloudflared...
  curl.exe -L -o "%~dp0cloudflared.exe" https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe
)
timeout /t 6 /nobreak >nul
start "" http://localhost:3000
echo.
echo  Starting Cloudflare quick tunnel. Your public link appears below (https://....trycloudflare.com)
echo  Close this window to stop sharing.
echo.
"%~dp0cloudflared.exe" tunnel --no-autoupdate --url http://localhost:3000
pause
