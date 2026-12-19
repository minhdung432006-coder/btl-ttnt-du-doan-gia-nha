@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    echo Hay chay cai_dat.bat truoc.
    pause
    exit /b 1
)
.venv\Scripts\python.exe "ma_nguon\tien_xu_ly.py"
if errorlevel 1 goto :failed
.venv\Scripts\python.exe "ma_nguon\01_khao_sat_du_lieu.py"
if errorlevel 1 goto :failed
.venv\Scripts\python.exe "ma_nguon\so_sanh_mo_hinh.py" --jobs 2
if errorlevel 1 goto :failed
.venv\Scripts\python.exe "kiem_thu\kiem_tra.py"
if errorlevel 1 goto :failed
echo Hoan tat huan luyen va kiem tra.
pause
exit /b 0
:failed
echo Co loi. Xem thong bao ben tren truoc khi chay tiep.
pause
exit /b 1
