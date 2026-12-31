@echo off
cd /d "%~dp0"
if not exist .venv py -3 -m venv .venv || goto :error
.venv\Scripts\python -m pip install -q -r requirements-dev.txt || goto :error
.venv\Scripts\python -m pytest -q || goto :error
.venv\Scripts\python -m PyInstaller --noconfirm --clean --onefile --windowed --name MacroRecorder run.py || goto :error
echo Executable : dist\MacroRecorder.exe
pause
exit /b 0
:error
echo La compilation a echoue.
pause
exit /b 1
