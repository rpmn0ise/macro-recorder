@echo off
cd /d "%~dp0"
if not exist .venv py -3.12 -m venv .venv || goto :error
.venv\Scripts\python -m pip install -q -r requirements.txt || goto :error
.venv\Scripts\python run.py || goto :error
exit /b 0
:error
echo Echec : verifie que Python 3.12 est installe.
echo Failed: check that Python 3.12 is installed.
pause
exit /b 1
