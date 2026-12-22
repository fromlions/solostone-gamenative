@echo off
rem Runs tools\gamenative.py on Windows. Double-click it to check your setup, or type: gamenative <command>
setlocal
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
%PY% "%~dp0tools\gamenative.py" %*
set "CODE=%ERRORLEVEL%"
if "%~1"=="" pause
exit /b %CODE%
