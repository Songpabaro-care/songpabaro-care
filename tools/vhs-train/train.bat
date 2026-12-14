@echo off
chcp 65001 >nul
rem 📏 VHS 척추 경계 학습 실행 파일 (노트북 GPU용). 사용법: train.bat D:\vhs   (D:\vhs = 서버 PC에서 복사해 온 vhs 폴더)
rem 처음 한 번은 파이썬 환경을 만들고 GPU용 torch를 내려받느라 몇 분 걸려요.
cd /d "%~dp0"
if "%~1"=="" (
  echo 사용법: train.bat 자료폴더 [--save]
  echo 예: train.bat D:\vhs
  exit /b 1
)
where py >nul 2>nul || (echo 파이썬이 없어요. https://www.python.org 에서 설치할 때 "Add python to PATH"를 켜 주세요. & exit /b 1)
if not exist venv (
  py -3 -m venv venv || exit /b 1
  venv\Scripts\python -m pip install --upgrade pip
  rem RTX 40 시리즈용(CUDA 12.x). 인터넷이 필요해요.
  venv\Scripts\pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124 || exit /b 1
  venv\Scripts\pip install numpy pillow || exit /b 1
)
venv\Scripts\python train.py %*
pause
