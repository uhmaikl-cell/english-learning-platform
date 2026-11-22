@echo off
chcp 65001 >nul
echo ====================================================
echo   Запуск бэкенда FastAPI (EduTrack API)
echo   API Docs: http://127.0.0.1:8000/docs
echo   Офлайн веб-приложение: http://127.0.0.1:8000/app
echo ====================================================
cd /d "%~dp0backend"
python main.py
pause
