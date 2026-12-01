@echo off
rem One-step launcher for Windows. On first run it creates .venv next to this file
rem and installs eink-planner into it; afterwards it just runs it.
rem
rem   run.bat ui                      open the graphical interface in your browser
rem   run.bat --year 2027 --lang pt   build from the command line
rem   run.bat --help                  every option
setlocal
set "DIR=%~dp0"
set "VENV=%DIR%.venv"
if exist "%VENV%\Scripts\eink-planner.exe" goto run
echo Setting up %VENV% - first run only...
where py >nul 2>nul && (py -3 -m venv "%VENV%") || (python -m venv "%VENV%")
if errorlevel 1 goto nopython
"%VENV%\Scripts\python.exe" -m pip install --quiet --upgrade pip
"%VENV%\Scripts\python.exe" -m pip install --quiet -e "%DIR%."
if errorlevel 1 goto end
:run
if /I "%~1"=="ui" goto ui
"%VENV%\Scripts\eink-planner.exe" %*
goto end
:ui
"%VENV%\Scripts\eink-planner-ui.exe"
goto end
:nopython
echo eink-planner needs Python 3.10 or newer: https://www.python.org/downloads/
:end
endlocal
