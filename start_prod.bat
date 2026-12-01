@echo off
chcp 65001 >nul
echo =========================================================
echo   Production-запуск EngTruck на одном порту (:8000 PWA)
echo =========================================================

cd /d %~dp0frontend
if not exist dist\index.html (
  echo [1/3] Сборка фронтенда Vite PWA...
  call npm run build
)

echo [2/3] Запуск единого сервера FastAPI + SPA (http://127.0.0.1:8000)...
start "EngTruck Production (:8000)" cmd /k "cd /d %~dp0backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000"

timeout /t 2 >nul

echo [3/3] Открытие приложения...
start http://localhost:8000

echo.
echo Production-сервер запущен по единому адресу: http://localhost:8000
echo Swagger API: http://localhost:8000/docs
echo.
pause
