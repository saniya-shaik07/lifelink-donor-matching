@echo off
cd /d "%~dp0"
set PY=python
where py >nul 2>nul && set PY=py
if not exist .venv\Scripts\python.exe %PY% -m venv .venv
if not exist .venv\Scripts\python.exe goto nopython
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
start "" /b cmd /c "timeout /t 8 >nul & start http://127.0.0.1:5000"
.venv\Scripts\python.exe app.py
pause
exit /b
:nopython
echo Python was not found. Install it from python.org and tick "Add to PATH".
pause
exit /b 1
:failed
echo Install failed. Check your internet connection and the messages above.
pause
exit /b 1
