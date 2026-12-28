@echo off
setlocal
pushd "%~dp0" || exit /b 1

py -3 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    py -3 "%~dp0serve.py" %*
) else (
    python "%~dp0serve.py" %*
)
set "launch_status=%ERRORLEVEL%"
popd

if not "%launch_status%"=="0" pause
exit /b %launch_status%
