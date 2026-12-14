@echo off
cd /d "%~dp0"
py -3 -m pip install Pillow
if errorlevel 1 goto end
py -3 scripts\prepare_photos.py
if errorlevel 1 goto end
call npm test
:end
pause
