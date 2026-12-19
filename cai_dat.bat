@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
set "TTNT_PYTHON_EXE="

if exist ".venv\Scripts\python.exe" goto :install_packages

where py >nul 2>&1
if errorlevel 1 goto :try_known_locations
py -3.12 -c "import sys; sys.exit(sys.version_info[:2] != (3, 12))" >nul 2>&1
if errorlevel 1 goto :try_known_locations
py -3.12 -m venv ".venv"
if errorlevel 1 goto :venv_failed
goto :install_packages

:try_known_locations
call :probe_python "%LocalAppData%\Programs\Python\Python312\python.exe"
call :probe_python "%ProgramFiles%\Python312\python.exe"
call :probe_python "%ProgramFiles%\Python 3.12\python.exe"
if defined TTNT_PYTHON_EXE goto :create_from_path

python -c "import sys; sys.exit(sys.version_info[:2] != (3, 12))" >nul 2>&1
if errorlevel 1 goto :python_missing
python -m venv ".venv"
if errorlevel 1 goto :venv_failed
goto :install_packages

:create_from_path
"%TTNT_PYTHON_EXE%" -m venv ".venv"
if errorlevel 1 goto :venv_failed

:install_packages
".venv\Scripts\python.exe" -c "import sys; sys.exit(sys.version_info[:2] != (3, 12))" >nul 2>&1
if errorlevel 1 goto :wrong_environment
".venv\Scripts\python.exe" -m pip install -r "requirements.txt"
if errorlevel 1 goto :packages_failed
echo.
echo Cai dat thanh cong. Mo chay_ung_dung.bat de chay giao dien.
pause
exit /b 0

:python_missing
echo.
echo Chua tim thay Python 3.12 tren may.
echo 1. Mo trang: https://www.python.org/downloads/release/python-31210/
echo 2. Chon Windows installer 64-bit va mo tep cai dat.
echo 3. Tich Add python.exe to PATH, sau do chon Install Now.
echo 4. Dong cua so nay va mo lai cai_dat.bat.
pause
exit /b 1

:wrong_environment
echo.
echo Thu muc .venv hien tai khong dung Python 3.12 hoac da bi hong.
echo Doi ten thu muc .venv thanh .venv_cu, sau do mo lai cai_dat.bat.
pause
exit /b 1

:venv_failed
echo.
echo Da tim thay Python nhung chua tao duoc moi truong .venv.
echo Kiem tra thong bao loi ben tren va quyen ghi thu muc du an.
pause
exit /b 1

:packages_failed
echo.
echo Da co Python 3.12 nhung cai thu vien chua thanh cong.
echo Kiem tra ket noi Internet va thong bao pip ben tren.
pause
exit /b 1

:probe_python
if defined TTNT_PYTHON_EXE exit /b 0
if not exist "%~1" exit /b 0
"%~1" -c "import sys; sys.exit(sys.version_info[:2] != (3, 12))" >nul 2>&1
if errorlevel 1 exit /b 0
set "TTNT_PYTHON_EXE=%~1"
exit /b 0
