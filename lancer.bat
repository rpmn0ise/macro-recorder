@echo off
cd /d "%~dp0"
if not exist .venv py -3 -m venv .venv || goto :error
.venv\Scripts\python -m pip install -q -r requirements.txt || goto :error
.venv\Scripts\python run.py || goto :error
exit /b 0
:error
echo Echec : verifie que Python 3.11 ou plus recent est installe.
pause
exit /b 1
