@echo off
chcp 65001 >nul
echo ====================================================
echo   Запуск режима разработки EngTruck (FastAPI + Vite)
echo ====================================================

echo [1/3] Запуск сервера бэкенда (FastAPI :8000)...
start "EngTruck Backend (FastAPI)" cmd /k "cd /d %~dp0backend && python main.py"

timeout /t 2 >nul

echo [2/3] Запуск сервера фронтенда (Vite :5173)...
start "EngTruck Frontend (Vite)" cmd /k "cd /d %~dp0frontend && npm run dev"

timeout /t 3 >nul

echo [3/3] Открытие приложения в браузере...
start http://localhost:5173

echo.
echo Сервисы разработки запущены:
echo   - Frontend (Vite HMR): http://localhost:5173
echo   - Backend API / Docs:  http://127.0.0.1:8000/docs
echo.
pause
