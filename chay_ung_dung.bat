@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    echo Hay chay cai_dat.bat truoc.
    pause
    exit /b 1
)
.venv\Scripts\python.exe -m streamlit run "ma_nguon\app.py"
if errorlevel 1 pause
