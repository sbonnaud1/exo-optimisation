@echo off
cd /d "%~dp0"

echo.
echo =======================================
echo   App Flask Optimisation -- port 5001
echo =======================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python introuvable dans le PATH.
    pause
    exit /b 1
)

python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installation de flask...
    pip install flask
)

python -c "import docplex" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installation de docplex...
    pip install docplex
)

echo [OK] Demarrage sur http://localhost:5001
echo      (Ctrl+C pour arreter)
echo.
python app_cplex.py
