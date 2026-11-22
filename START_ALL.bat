@echo off
chcp 65001 >nul
echo ====================================================
echo   Запуск полного комплекса EduTrack (FastAPI + Vite)
echo ====================================================

echo [1/3] Запуск сервера бэкенда...
start "EduTrack Backend (FastAPI)" cmd /k "cd /d %~dp0backend && python main.py"

timeout /t 2 >nul

echo [2/3] Запуск сервера фронтенда...
start "EduTrack Frontend (Vite)" cmd /k "cd /d %~dp0frontend && npm run dev"

timeout /t 3 >nul

echo [3/3] Открытие интерактивного приложения в браузере...
start http://localhost:5173

echo.
echo Все сервисы успешно запущены!
echo Фронтенд доступен по адресу: http://localhost:5173
echo Swagger документация API:   http://127.0.0.1:8000/docs
echo Офлайн версия приложения:   http://127.0.0.1:8000/app
echo.
pause
