@echo off
chcp 65001 >nul
echo 🎨 퍼스널 컬러 분석 서버 시작
echo ================================================

REM Python이 설치되어 있는지 확인
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python이 설치되어 있지 않습니다.
    echo Python을 설치한 후 다시 시도하세요.
    pause
    exit /b 1
)

REM 가상환경이 있는지 확인하고 활성화
if exist "venv\Scripts\activate.bat" (
    echo 📦 가상환경을 활성화합니다...
    call venv\Scripts\activate.bat
) else (
    echo ⚠️  가상환경이 없습니다. 시스템 Python을 사용합니다.
)

REM 필요한 패키지 설치 확인
echo 📋 필요한 패키지를 확인합니다...
pip install -r requirements.txt

REM 서버 시작
echo 🚀 서버를 시작합니다...
python start_server.py

pause 