@echo off
cd /d C:\devotional
set "PATH=C:\devotional\.venv\Scripts;%PATH%"
set PYTHONIOENCODING=utf-8
set PYTHONUNBUFFERED=1
echo ===== %date% %time% ===== >> log.txt
C:\devotional\.venv\Scripts\python.exe daily.py >> log.txt 2>&1
if errorlevel 1 start notepad C:\devotional\log.txt