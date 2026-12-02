@echo off
chcp 65001 >nul
echo =========================================================
echo   Production-запуск EngTruck на одном порту (:8000 PWA)
echo =========================================================

cd /d "%~dp0backend"
python -c "import fastapi, uvicorn, sqlalchemy, jose, bcrypt" 2>nul
if errorlevel 1 (
  echo [1/3] Установка Python-зависимостей из requirements.txt...
  python -m pip install -r requirements.txt
) else (
  echo [1/3] Python-зависимости уже установлены.
)

cd /d "%~dp0frontend"
if not exist "dist\index.html" (
  echo [2/3] Сборка фронтенда Vite PWA...
  call npm install
  call npm run build
) else (
  echo [2/3] Готовая сборка frontend\dist найдена.
)

echo [3/3] Запуск единого сервера FastAPI + SPA (http://127.0.0.1:8000)...
start "EngTruck Production (:8000)" cmd /k "cd /d "%~dp0backend" && python -m uvicorn main:app --host 0.0.0.0 --port 8000"

timeout /t 2 >nul

echo Открытие приложения в браузере...
start http://127.0.0.1:8000

echo.
echo Сервер запущен по единому адресу: http://127.0.0.1:8000
echo Swagger API: http://127.0.0.1:8000/docs
echo.
pause
