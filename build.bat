@echo off
cd /d "%~dp0"
if not exist .venv py -3.12 -m venv .venv || goto :error
.venv\Scripts\python -m pip install -q -r requirements-dev.txt || goto :error
.venv\Scripts\python -m pytest -q || goto :error
.venv\Scripts\python -m PyInstaller --noconfirm --clean --onefile --windowed --name MacroRecorder run.py || goto :error
powershell -NoProfile -Command "(Get-FileHash dist\MacroRecorder.exe -Algorithm SHA256).Hash.ToLower() + '  MacroRecorder.exe' | Set-Content -Encoding ascii dist\MacroRecorder.exe.sha256" || goto :error
echo Executable : dist\MacroRecorder.exe
echo SHA-256    : dist\MacroRecorder.exe.sha256
pause
exit /b 0
:error
echo La compilation a echoue. / Build failed.
pause
exit /b 1
