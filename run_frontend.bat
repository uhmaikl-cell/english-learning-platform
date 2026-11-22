@echo off
chcp 65001 >nul
echo ====================================================
echo   Запуск фронтенда Vite (EduTrack Vue 3)
echo   Локальный адрес: http://localhost:5173
echo ====================================================
cd /d "%~dp0frontend"
npm run dev
pause
