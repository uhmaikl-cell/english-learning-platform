# EngTruck — Интерактивная платформа для изучения английского языка (A1–C2)

Кроссплатформенное веб-приложение (PWA + SPA) в эстетике **Dark Fantasy / Hearthstone Tavern** для интерактивного освоения английского языка на всех шести уровнях CEFR: **A1, A2, B1, B2, C1, C2**.

---

## Архитектура и технологический стек

| Слой | Технологии |
| :--- | :--- |
| **Backend API** | Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic (`render_as_batch=True`), SQLite (`english_platform.db`), Pydantic v2 |
| **Безопасность** | JWT (HS256, `python-jose`), хэширование паролей `bcrypt`, ролевой доступ **RBAC** (`student`, `teacher`, `admin`) |
| **Аудио и NLP** | `edge-tts` (US/UK нейросетевые голоса), Web Speech API fallback, нормализация сокращений, адаптивный процентный алгоритм Левенштейна |
| **Frontend SPA / PWA** | Vue 3 (Composition API), Vite 5, Pinia, Vue Router 4, Tailwind CSS v4, Service Worker (`sw.js`), `manifest.webmanifest` |
| **Тестирование** | `pytest`, FastAPI `TestClient`, нагрузочный бенчмарк (`benchmark_api.py`, целевой SLA p95 < 100 мс) |

### Основные возможности
1. **Единый источник истины (Single Source of Truth)**: курсы, теория, вопросы и прогресс хранятся в SQLite и отдаются через REST API.
2. **Уровни CEFR A1–C2 (24+ уроков, комиксы, босс-файты)**: прогрессирующая сложность (`difficulty 1–5`), 6 механик вопросов (`choice`, `builder` с дистракторами, `translation`, `qa`, `match`, `listening`), комбо-множитель XP и интерактивный гоблин-наставник Гримток.
3. **Полномасштабное аудирование**: 48+ реальных MP3-озвучек (US/UK) через `edge-tts`, плеер 1.0× / 0.75×, диктант и понимание на слух, прощение мелких опечаток (≥ 85% схожести).
4. **Студия преподавателя (RBAC)**: ручной редактор курсов A1–C2, генератор TTS в 1 клик, загрузка MP3, предпросмотр «Глазами ученика», аналитика проблемных вопросов, управление учениками, баннер дня, импорт/экспорт JSON.
5. **Геймификация и PWA**: 5 жизней, покупка жизни за 50 XP, мини-игра «Крестики-нолики», анти-фарминг 0.5× при повторе, личный словарь, достижения и офлайн-оболочка PWA.

---

## Быстрый запуск на Windows (диск `D:`)

### Вариант 1: Единый Production-сервер PWA (порт `:8000`)
Рекомендуется для демонстрации в учебном классе — бэкенд FastAPI и собранный фронтенд (`frontend/dist`) работают на одном порту:

```bat
D:
cd D:\english-learning-platform-main
start_prod.bat
```
После запуска откройте: **http://localhost:8000** (Swagger API: **http://localhost:8000/docs**).

### Вариант 2: Режим разработки (FastAPI `:8000` + Vite HMR `:5173`)
```bat
D:
cd D:\english-learning-platform-main
START_ALL.bat
```

### Вариант 3: Ручная установка и запуск (Windows / Linux)

**1. Бэкенд, миграции, сидинг и генерация аудио:**
```bash
cd D:\english-learning-platform-main\backend
pip install -r requirements.txt
python -m alembic upgrade head
python seed.py
python scripts/generate_audio.py
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**2. Фронтенд (dev / production-сборка PWA):**
```bash
cd D:\english-learning-platform-main\frontend
npm install
npm run build     # сборка PWA в frontend/dist
npm run dev       # или режим разработки на :5173
```

---

## Тестовые аккаунты

| Роль | Email | Пароль | Доступ |
| :--- | :--- | :--- | :--- |
| **Студент** | `student@mkp.by` | `student123` | Прохождение A1–C2, словарь, достижения, мини-игры |
| **Преподаватель** | `teacher@mkp.by` | `teacher123` | + Меню наставника, редактор курсов, TTS, аналитика, студенты |
| **Администратор** | `admin@mkp.by` | `admin123` | Полный RBAC-доступ ко всем разделам платформы |

---

## Автотесты и бенчмарк производительности

```bash
cd D:\english-learning-platform-main\backend
python -m pytest -v tests/test_api.py
python tests/benchmark_api.py
```

Дополнительная эксплуатационная документация:
- [Руководство пользователя (студента)](./docs/USER_GUIDE.md)
- [Руководство преподавателя (RBAC-студия)](./docs/TEACHER_GUIDE.md)
