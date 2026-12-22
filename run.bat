@echo off
rem RiceTrust AI - double-click to start the web app.
cd /d "%~dp0"
title RiceTrust AI

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3.10+ from python.org and tick "Add to PATH".
    pause
    exit /b 1
)

rem Install packages only the first time (when streamlit is missing).
python -c "import streamlit, xgboost, cv2, shap" >nul 2>nul
if errorlevel 1 (
    echo Installing required packages, this can take a few minutes the first time...
    python -m pip install -r requirements.txt
    python -m pip install opencv-python-headless
    if errorlevel 1 (
        echo Package install failed. Check your internet connection.
        pause
        exit /b 1
    )
)

echo Starting RiceTrust AI at http://localhost:8501  (close this window to stop)
rem headless skips the first-run email prompt; we open the browser ourselves after a short delay.
start "" /b cmd /c "timeout /t 6 /nobreak >nul & start http://localhost:8501"
python -m streamlit run app/app.py --server.headless true --server.port 8501 --browser.gatherUsageStats false
pause
