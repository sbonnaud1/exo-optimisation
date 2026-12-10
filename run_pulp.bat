@echo off
cd /d "%~dp0"

echo.
echo =======================================
echo   MIP -- PuLP + CBC (open source)
echo =======================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python introuvable dans le PATH.
    pause
    exit /b 1
)

python -c "import pulp" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installation de PuLP...
    pip install pulp
)

echo [OK] Execution de optimisation_profit.py
echo.
python optimisation_profit.py

echo.
echo Termine.
pause
