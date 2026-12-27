@echo off
setlocal
pushd "%~dp0"
title Ferry Propeller Designer
if exist ".venv\Scripts\python.exe" goto launch
echo First use: the numerical tools need a local Python environment.
choice /M "Set it up using Python 3.11 now"
if errorlevel 2 goto finish
py -3.11 -m venv .venv
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install -r requirements-refine.txt
if errorlevel 1 goto failed
:launch
".venv\Scripts\python.exe" -c "import rich, numpy, matplotlib" >nul 2>&1
if not errorlevel 1 goto guide
choice /M "Install the project's numerical dependencies now"
if errorlevel 2 goto finish
".venv\Scripts\python.exe" -m pip install -r requirements-refine.txt
if errorlevel 1 goto failed
:guide
".venv\Scripts\python.exe" -m src.guide
if not errorlevel 1 goto finish
:failed
echo Setup or launch failed. See the message above.
pause
:finish
popd
endlocal
