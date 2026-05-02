@echo off
:: Launches Chrome with remote debugging on port 9222.
:: Run this ONCE, log in to QAD, then run main.py as many times as needed.

set PORT=9222
set PROFILE=%USERPROFILE%\.qad-cdp-profile

:: Try Chrome first, then Edge
set CHROME="C:\Program Files\Google\Chrome\Application\chrome.exe"
set EDGE="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
set EDGE2="C:\Program Files\Microsoft\Edge\Application\msedge.exe"

if exist %CHROME% (
    echo Launching Chrome on port %PORT% ...
    start "" %CHROME% --remote-debugging-port=%PORT% --user-data-dir="%PROFILE%"
    goto done
)
if exist %EDGE2% (
    echo Launching Edge on port %PORT% ...
    start "" %EDGE2% --remote-debugging-port=%PORT% --user-data-dir="%PROFILE%"
    goto done
)
if exist %EDGE% (
    echo Launching Edge on port %PORT% ...
    start "" %EDGE% --remote-debugging-port=%PORT% --user-data-dir="%PROFILE%"
    goto done
)

echo ERROR: Could not find Chrome or Edge. Edit this file and set the correct path.
pause
exit /b 1

:done
echo.
echo Browser started at http://localhost:%PORT%
echo Log in to QAD, then run:  python main.py
echo Keep this browser open between automation runs.
