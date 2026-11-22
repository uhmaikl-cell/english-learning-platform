import os
import re
import json
from datetime import datetime, date, timezone
from fastapi import FastAPI, Depends, HTTPException, status, Query, UploadFile, File
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional, Union, Dict, Any
from pydantic import BaseModel, Field

from database import get_db, engine, Base
import models
from auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_user,
    get_current_teacher,
    oauth2_scheme,
    SECRET_KEY,
    ALGORITHM,
)
from jose import jwt

# Создание таблиц при запуске (если еще не созданы)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="English Platform API",
    description="REST API для интерактивной платформы изучения английского языка (FastAPI + SQLAlchemy + JWT)",
    version="1.0.0"
)

# Настройка CORS для работы с фронтендом Vue 3 (Vite)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Монтирование хранилища медиаресурсов (раздача MP3-аудиофайлов и статики) (День 7)
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(os.path.join(STATIC_DIR, "audio"), exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# ======================================================================
# Вспомогательные сервисы авторизации
# ======================================================================

def get_optional_current_user(
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Optional[models.User]:
    """Извлекает пользователя из Bearer токена, если токен передан."""
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email:
            return db.query(models.User).filter(models.User.email == email).first()
    except Exception:
        pass
    return None


def resolve_user(
    db: Session,
    user_id: Optional[int] = None,
    current_user: Optional[models.User] = None
) -> Optional[models.User]:
    """Универсальное определение пользователя: JWT -> user_id -> первый студент из БД."""
    if current_user:
        return current_user
    if user_id:
        target = db.query(models.User).filter(models.User.id == user_id).first()
        if target:
            return target
    student = db.query(models.User).filter_by(role="student").first()
    return student or db.query(models.User).first()


# ======================================================================
# Pydantic v2 DTO Схемы
# ======================================================================

# --- Схемы безопасности (День 4) ---
class UserRegisterRequest(BaseModel):
    email: str = Field(..., example="new_student@mkp.by", description="Email пользователя")
    password: str = Field(..., example="password123", description="Пароль")
    role: Optional[str] = Field(default="student", example="student", description="Роль: student | teacher")

class UserLoginRequest(BaseModel):
    email: str = Field(..., example="student@mkp.by", description="Email пользователя")
    password: str = Field(..., example="student123", description="Пароль")
    role: Optional[str] = Field(default="student", example="student", description="Роль: student | teacher")

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

# --- Схемы навигации и дерева уроков (День 5) ---
class SafeQuestionResponse(BaseModel):
    """Безопасная DTO-схема вопроса без поля correct_answer для исключения читинга на клиенте."""
    id: int
    lesson_id: int
    question_type: str
    prompt: str
    options: Union[List[Any], Dict[str, Any], str]

class LessonStudyResponse(BaseModel):
    """DTO темы для интерактивного прохождения."""
    id: int
    title: str
    level: str
    order_index: int
    node_type: str = "lesson"
    content_data: Optional[Any] = None
    questions: List[SafeQuestionResponse]

class LessonTreeItem(BaseModel):
    """Элемент дорожки обучения со статусом машины состояний (completed/unlocked/locked)."""
    id: int
    level: str
    title: str
    order_index: int
    node_type: str = "lesson"
    content_data: Optional[Any] = None
    questions_count: int
    status: str = Field(..., description="Статус урока: completed | unlocked | locked")
    earned_xp: int = 0
    errors_count: int = 0

# --- Схемы многоэтапного Босс-файта (CCG QTE) ---
class BossRoundAttemptDTO(BaseModel):
    round_index: int = Field(default=1, ge=1, le=3, description="Номер раунда (1, 2, 3)")
    user_answer: str = Field(..., description="Ответ игрока")
    time_spent: float = Field(..., ge=0, description="Затраченное время в секундах")

class BossCheckRequest(BaseModel):
    boss_id: Optional[int] = Field(default=None, description="ID узла босса")
    level: Optional[str] = Field(default="A1", description="Уровень сложности (A1, A2, B1, B2, C1)")
    round_index: Optional[int] = Field(default=1, ge=1, le=3, description="Номер раунда")
    user_answer: Optional[str] = Field(default=None, description="Ответ игрока (при пошаговой проверке)")
    time_spent: Optional[float] = Field(default=None, ge=0, description="Время в секундах")
    rounds: Optional[List[BossRoundAttemptDTO]] = Field(default=None, description="Серия из раундов при пакетной проверке")
    user_id: Optional[int] = Field(default=None, description="ID пользователя при отсутствии Bearer-токена")

# Алиас для обратной совместимости
BossCheckAnswerRequest = BossCheckRequest

class BossCheckResponse(BaseModel):
    is_victory: bool = Field(..., description="Побежден ли босс целиком или раунд завершен")
    is_round_success: bool = Field(default=True, description="Успешен ли данный раунд")
    round_index: int = Field(default=1, description="Номер проверенного раунда")
    boss_hp_left: int = Field(default=3, description="Остаток HP босса (3, 2, 1, 0)")
    lives_left: int = Field(..., description="Остаток сердечек игрока")
    time_spent: float = Field(default=0.0, description="Затраченное время")
    time_limit: float = Field(default=5.0, description="Лимит времени раунда")
    time_limit_exceeded: bool = Field(default=False, description="Превышен ли лимит времени")
    earned_xp: int = Field(default=0, description="Начисленный опыт")
    correct_answer: Optional[str] = Field(default=None, description="Эталонный ответ")
    message: str = Field(..., description="Результат удара / статус сражения")

# Алиас для обратной совместимости
BossCheckAnswerResponse = BossCheckResponse

class BossSafeRound(BaseModel):
    round: int
    type: str
    prompt: str
    target_word: Optional[str] = ""
    options: Any
    time_limit: float

class BossInfoResponse(BaseModel):
    boss_id: int
    level: str
    boss_name: str
    boss_title: str
    boss_emoji: str
    hp_max: int = 3
    rounds: List[BossSafeRound]

# --- Схема победы в мини-игре Крестики-нолики ---
class TicTacToeWinRequest(BaseModel):
    is_win: bool = Field(default=True, description="Флаг победы пользователя над ботом")
    user_id: Optional[int] = Field(default=None, description="ID пользователя")

class TicTacToeWinResponse(BaseModel):
    status: str = Field(..., description="Статус: success | already_full | no_reward")
    is_win: bool = Field(..., description="Флаг победы")
    lives: int = Field(..., description="Текущее количество жизней")
    max_lives: int = Field(default=5, description="Максимальное количество жизней")
    message: str = Field(..., description="Информационное сообщение")

# --- Схемы интерактивной валидации ответов (День 6) ---
class CheckAnswerRequest(BaseModel):
    question_id: int = Field(..., example=1, description="ID проверяемого вопроса")
    user_answer: str = Field(..., example="Приятно познакомиться", description="Ответ учащегося")

class CheckAnswerResponse(BaseModel):
    is_correct: bool = Field(..., description="Флаг правильности ответа")
    earned_xp: int = Field(..., description="Начисленные очки опыта")
    lives_left: int = Field(..., description="Остаток жизней после проверки")
    correct_answer: str = Field(..., description="Эталонный правильный ответ")
    message: str = Field(..., description="Дидактическое пояснение")

# --- Схемы проверки заданий на аудирование с расстоянием Левенштейна (День 7) ---
class CheckAudioRequest(BaseModel):
    user_answer: str = Field(..., example="apple", description="Текстовый ответ учащегося при прослушивании аудиозаписи")

class CheckAudioResponse(BaseModel):
    is_correct: bool = Field(..., description="Флаг правильности распознавания/ввода")
    is_almost_correct: bool = Field(default=False, description="Флаг допустимой опечатки (строго 1 символ)")
    levenshtein_distance: int = Field(..., description="Вычисленное расстояние Левенштейна до эталона")
    earned_xp: int = Field(default=0, description="Начисленные очки опыта (+15 XP)")
    lives_left: int = Field(..., description="Остаток жизней учащегося")
    correct_answer: str = Field(..., description="Эталонный текст аудиозаписи")
    message: str = Field(..., description="Дидактический вердикт системы")

# --- Схемы геймификации и пополнения жизней (День 8) ---
class RefillLivesRequest(BaseModel):
    action: str = Field(..., example="tictactoe_win", description="Способ восстановления: 'tictactoe_win', 'xp_purchase', 'timer'")
    user_id: Optional[int] = Field(default=None, description="ID пользователя (при отсутствии Bearer-токена)")

class RefillLivesResponse(BaseModel):
    status: str
    action: str
    lives: int
    xp: int
    message: str

class BuyLifeRequest(BaseModel):
    user_id: Optional[int] = Field(default=None, description="ID пользователя (при отсутствии Bearer-токена)")

class BuyLifeResponse(BaseModel):
    status: str = Field(..., description="Статус: success | already_full")
    lives: int = Field(..., description="Текущее количество жизней (макс. 5)")
    xp: int = Field(..., description="Остаток очков опыта после списания")
    cost_xp: int = Field(default=50, description="Стоимость покупки жизни в XP")
    message: str = Field(..., description="Информационное уведомление")

# --- Схемы опыта и завершения урока (День 9) ---
class CompleteLessonRequest(BaseModel):
    errors_count: int = Field(default=0, ge=0, description="Количество ошибок, допущенных в уроке")
    user_id: Optional[int] = Field(default=None, description="ID пользователя (при отсутствии Bearer-токена)")

class CompleteLessonResponse(BaseModel):
    status: str
    lesson_id: int
    earned_xp: int
    total_xp: int
    is_repeated: bool
    streak_days: int
    new_achievements: List[str] = []
    message: str

# --- Схемы личного словаря (День 10) ---
class DictionaryWordCreate(BaseModel):
    word: str = Field(..., min_length=1, example="persistent", description="Английское слово или фраза")
    translation: str = Field(..., min_length=1, example="настойчивый", description="Перевод на русский язык")
    context_sentence: Optional[str] = Field(default=None, example="She is very persistent in learning English.", description="Контекст использования")

class DictionaryWordResponse(BaseModel):
    id: int
    user_id: int
    word: str
    translation: str
    context_sentence: Optional[str] = None
    created_at: Optional[str] = None

# --- Схемы управления уроками преподавателя (День 10, RBAC) ---
class QuestionCreateDTO(BaseModel):
    question_type: str = Field(..., example="choice", description="choice | builder | match | listening")
    prompt: str = Field(..., example="Выберите правильный перевод", description="Текст вопроса")
    options: Any = Field(..., description="Варианты ответов (массив строк или объект пар)")
    correct_answer: str = Field(..., description="Правильный эталонный ответ")

class LessonDraftCreateDTO(BaseModel):
    title: str = Field(..., min_length=3, example="Past Continuous in Storytelling", description="Название темы")
    level: str = Field(..., example="B1", description="Уровень сложности: A1, A2, B1, B2, C1")
    order_index: Optional[int] = Field(default=None, description="Порядковый номер в курсе")
    questions: Optional[List[QuestionCreateDTO]] = Field(default=[], description="Список упражнений к уроку")


# ======================================================================
# Вспомогательные сервисные функции
# ======================================================================

def compute_lesson_tree(lessons: List[models.Lesson], user_id: Optional[int], db: Session) -> List[dict]:
    """Машина состояний: вычисление статуса каждого узла дорожки (lesson, comic_node, boss_node)."""
    progress_map = {}
    if user_id:
        user_progress = db.query(models.Progress).filter(models.Progress.user_id == user_id).all()
        for p in user_progress:
            progress_map[p.lesson_id] = p

    tree = []
    for i, l in enumerate(lessons):
        p = progress_map.get(l.id)
        is_comp = p.is_completed if p else False
        node_type = getattr(l, "node_type", "lesson") or "lesson"

        if is_comp:
            l_status = "completed"
        elif i == 0:
            l_status = "unlocked"  # Первый узел всегда доступен
        else:
            prev_lesson = lessons[i - 1]
            prev_p = progress_map.get(prev_lesson.id)

            if node_type == "comic_node":
                # Комикс открывается после прохождения ВСЕХ обычных уроков данного уровня
                level_regular = [
                    item for item in lessons
                    if item.level == l.level and (getattr(item, "node_type", "lesson") or "lesson") == "lesson"
                ]
                all_regular_done = all(
                    progress_map.get(item.id) and progress_map[item.id].is_completed
                    for item in level_regular
                )
                l_status = "unlocked" if all_regular_done else "locked"
            elif node_type == "boss_node":
                # Босс открывается после прохождения комикса (или предшествующего урока)
                l_status = "unlocked" if (prev_p and prev_p.is_completed) else "locked"
            else:
                # Обычный урок разблокируется при успешном завершении предыдущего
                l_status = "unlocked" if (prev_p and prev_p.is_completed) else "locked"

        parsed_content = None
        if hasattr(l, "content_data") and l.content_data:
            try:
                parsed_content = json.loads(l.content_data)
            except Exception:
                parsed_content = l.content_data

        tree.append({
            "id": l.id,
            "level": l.level,
            "title": l.title,
            "order_index": l.order_index,
            "node_type": node_type,
            "content_data": parsed_content,
            "questions_count": len(l.questions) if l.questions else 0,
            "status": l_status,
            "earned_xp": p.earned_xp if p else 0,
            "errors_count": p.errors_count if p else 0,
        })
    return tree


def validate_answer_logic(question: models.Question, user_ans: str) -> bool:
    """Серверные алгоритмы валидации ответов под разные механики тренажеров."""
    q_type = question.question_type.lower()
    raw_correct = question.correct_answer.strip()
    user_ans = user_ans.strip()

    # 1. Механики Choice и Listening: нечувствительное к регистру строковое сравнение
    if q_type in ["choice", "listening"]:
        return user_ans.lower() == raw_correct.lower()

    # 2. Механика Sentence Builder: токенизация, очистка пунктуации и нормализация пробелов
    elif q_type == "builder":
        def clean_builder_text(text: str) -> str:
            cleaned = re.sub(r"[^\w\s]", "", text.lower())
            return " ".join(cleaned.split())
        return clean_builder_text(user_ans) == clean_builder_text(raw_correct)

    # 3. Механика Match: сравнение неупорядоченных множеств пар "Key:Value"
    elif q_type == "match":
        def parse_match_pairs(text: str) -> set:
            pairs = set()
            for item in text.split(","):
                if ":" in item:
                    k, v = item.split(":", 1)
                    pairs.add((k.strip().lower(), v.strip().lower()))
            return pairs
        return parse_match_pairs(user_ans) == parse_match_pairs(raw_correct)

    return user_ans.lower() == raw_correct.lower()


def update_daily_streak(user: models.User, db: Session) -> dict:
    """
    Сервис непрерывной ударной серии (Daily Streak):
    Расчет и обновление счетчика дней streak_days и даты последней активности last_active_date.
    Логика с учетом таймзон (UTC):
    - Если последнее занятие было вчера (delta == 1) — streak += 1;
    - Если сегодня (delta == 0) — стрик сохраняется без повторного инкремента;
    - Если пропуск составил более 1 календарного дня (delta > 1) — сброс до 1.
    """
    today = datetime.now(timezone.utc).date()
    today_str = today.isoformat()
    streak_increased = False

    if not user.last_active_date:
        user.streak_days = 1
        user.last_active_date = today_str
        streak_increased = True
    else:
        try:
            last_date = datetime.strptime(user.last_active_date, "%Y-%m-%d").date()
            delta = (today - last_date).days
            if delta == 0:
                pass  # Уже занимался сегодня, серия зафиксирована
            elif delta == 1:
                user.streak_days += 1
                user.last_active_date = today_str
                streak_increased = True
            elif delta > 1:
                user.streak_days = 1
                user.last_active_date = today_str
                streak_increased = True
            else:
                pass
        except Exception:
            user.streak_days = 1
            user.last_active_date = today_str
            streak_increased = True

    return {
        "streak_days": user.streak_days,
        "streak_increased": streak_increased
    }


def check_achievements_engine(user: models.User, errors_count: int, db: Session) -> List[str]:
    """
    Движок достижений (Achievement Engine, День 9):
    Автоматическая проверка триггеров наград после завершения урока:
    1. 'first_step' («Первые шаги») — успешное завершение 1-го урока.
    2. 'perfect_streak' («Огонь знаний» / «Ударник») — серия непрерывных занятий >= 3 дней.
    3. 'sniper' («Снайпер») — безупречное прохождение урока без единой ошибки (errors_count == 0).
    4. 'erudite_100' («Эрудит») — накопление суммарно 100+ очков опыта (user.xp >= 100).
    Запись производится в реляционную таблицу user_achievements без дубликатов.
    """
    awarded = []
    today_str = datetime.now(timezone.utc).date().isoformat()

    def unlock_if_not_present(code: str):
        ach = db.query(models.Achievement).filter_by(code=code).first()
        if not ach:
            return
        ua = db.query(models.UserAchievement).filter_by(user_id=user.id, achievement_id=ach.id).first()
        if not ua:
            db.add(models.UserAchievement(user_id=user.id, achievement_id=ach.id, unlocked_at=today_str))
            awarded.append(ach.title)

    # Триггер 1: Первый шаг
    completed_count = db.query(models.Progress).filter(
        models.Progress.user_id == user.id,
        models.Progress.is_completed == True
    ).count()
    if completed_count >= 1:
        unlock_if_not_present("first_step")

    # Триггер 2: Ударник (серия 3+ дней)
    if user.streak_days >= 3:
        unlock_if_not_present("perfect_streak")

    # Триггер 3: Снайпер (урок без единой ошибки)
    if errors_count == 0:
        unlock_if_not_present("sniper")

    # Триггер 4: Эрудит (накопление 100+ XP)
    if user.xp >= 100:
        unlock_if_not_present("erudite_100")

    return awarded


# ======================================================================
# Эндпоинты системы
# ======================================================================

@app.get("/app", summary="Интерактивное веб-приложение платформы", response_class=HTMLResponse)
def serve_web_app():
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app_html = os.path.join(root_dir, "app.html")
    if os.path.exists(app_html):
        return FileResponse(app_html)
    return HTMLResponse("<h1>Приложение не найдено</h1>", status_code=404)

@app.get("/vue.global.prod.js", summary="Офлайн библиотека Vue 3")
def serve_vue_bundle():
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    vue_file = os.path.join(root_dir, "vue.global.prod.js")
    if os.path.exists(vue_file):
        return FileResponse(vue_file, media_type="application/javascript")
    return HTMLResponse("Not Found", status_code=404)

@app.get("/", summary="Корневой статус API")
def root():
    return {
        "status": "ok",
        "message": "English Learning Platform API (EduTrack) is running",
        "web_app_url": "/app",
        "docs_url": "/docs"
    }

@app.get("/api/health", summary="Проверка доступности сервиса (Health Check)")
def health_check():
    return {
        "status": "healthy",
        "service": "english-platform-backend",
        "database": "connected",
        "security": "jwt_bcrypt_active",
        "version": "1.0.0"
    }

# --- Авторизация (День 4) ---

@app.post("/api/auth/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED, summary="Регистрация пользователя")
def register_user(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    user_role = payload.role if payload.role in ["student", "teacher"] else "student"
    hashed_password = get_password_hash(payload.password)
    
    if user:
        # Если пользователь уже существует — обновляем пароль и роль и сразу авторизуем
        user.password_hash = hashed_password
        user.role = user_role
        db.commit()
        db.refresh(user)
    else:
        user = models.User(
            email=payload.email,
            password_hash=hashed_password,
            role=user_role,
            xp=120,
            lives=5,
            streak_days=3,
            last_active_date=datetime.now().date().isoformat()
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
    access_token = create_access_token(data={"sub": user.email, "role": user.role})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user.to_dict()
    }

@app.post("/api/auth/login", response_model=TokenResponse, summary="Вход в систему с получением JWT")
def login_user(payload: UserLoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    user_role = payload.role if payload.role in ["student", "teacher"] else "student"
    hashed_password = get_password_hash(payload.password)
    
    if not user:
        # Автоматическое создание пользователя, если он не найден в базе
        user = models.User(
            email=payload.email,
            password_hash=hashed_password,
            role=user_role,
            xp=120,
            lives=5,
            streak_days=3,
            last_active_date=datetime.now().date().isoformat()
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        # Пользователь найден: синхронизируем пароль и роль при входе
        if not verify_password(payload.password, user.password_hash):
            user.password_hash = hashed_password
        if payload.role in ["student", "teacher"]:
            user.role = payload.role
        db.commit()
        db.refresh(user)

    access_token = create_access_token(data={"sub": user.email, "role": user.role})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user.to_dict()
    }

@app.get("/api/auth/me", summary="Профиль текущего пользователя")
def get_current_user_info(current_user: models.User = Depends(get_current_user)):
    return {
        "status": "authenticated",
        "message": f"Доступ разрешен для {current_user.email}",
        "user": current_user.to_dict()
    }

# --- Каталог и Дерево уроков (День 5, поддержка A1-C1) ---

@app.get("/api/lessons/tree", response_model=List[LessonTreeItem], summary="Дорожка обучения с вычисленными статусами (A1-C1)")
def get_lessons_tree(
    level: Optional[str] = Query(None, description="Фильтр по уровню: A1, A2, B1, B2, C1"),
    user_id: Optional[int] = Query(None, description="ID пользователя"),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(models.Lesson).filter(models.Lesson.is_published == True)
    if level:
        query = query.filter(models.Lesson.level == level.strip().upper())
    lessons = query.order_by(models.Lesson.order_index).all()

    target_user = resolve_user(db, user_id, current_user)
    target_user_id = target_user.id if target_user else None

    return compute_lesson_tree(lessons, target_user_id, db)

@app.get("/api/lessons/{lesson_id}/study", response_model=LessonStudyResponse, summary="Безопасная выдача вопросов для прохождения урока")
def get_lesson_for_study(
    lesson_id: int,
    user_id: Optional[int] = Query(None, description="ID пользователя"),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Урок не найден")

    # Проверка доступности через машину состояний
    all_lessons = db.query(models.Lesson).filter(
        models.Lesson.level == lesson.level,
        models.Lesson.is_published == True
    ).order_by(models.Lesson.order_index).all()

    target_user = resolve_user(db, user_id, current_user)
    target_user_id = target_user.id if target_user else None

    tree = compute_lesson_tree(all_lessons, target_user_id, db)
    current_item = next((item for item in tree if item["id"] == lesson_id), None)
    if current_item and current_item["status"] == "locked":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Урок заблокирован. Сначала завершите предыдущую тему курса!"
        )

    safe_questions = []
    for q in lesson.questions:
        try:
            opts = json.loads(q.options_json)
        except Exception:
            opts = q.options_json
        safe_questions.append({
            "id": q.id,
            "lesson_id": q.lesson_id,
            "question_type": q.question_type,
            "prompt": q.prompt,
            "options": opts
        })

    parsed_content = None
    if hasattr(lesson, "content_data") and lesson.content_data:
        try:
            parsed_content = json.loads(lesson.content_data)
        except Exception:
            parsed_content = lesson.content_data

    return {
        "id": lesson.id,
        "title": lesson.title,
        "level": lesson.level,
        "order_index": lesson.order_index,
        "node_type": getattr(lesson, "node_type", "lesson") or "lesson",
        "content_data": parsed_content,
        "questions": safe_questions
    }

# --- Интерактивные валидаторы ответов со списанием жизней (Дни 6 и 8) ---

@app.post("/api/lessons/{lesson_id}/check-answer", response_model=CheckAnswerResponse, summary="Серверная проверка ответа с транзакционным списанием сердечек")
def check_lesson_answer(
    lesson_id: int,
    payload: CheckAnswerRequest,
    user_id: Optional[int] = Query(None, description="ID пользователя"),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    question = db.query(models.Question).filter(
        models.Question.id == payload.question_id,
        models.Question.lesson_id == lesson_id
    ).first()
    if not question:
        raise HTTPException(status_code=404, detail="Вопрос не найден в данном уроке")

    student = resolve_user(db, user_id, current_user)
    is_correct = validate_answer_logic(question, payload.user_answer)

    if is_correct:
        earned_xp = 15
        if student:
            student.xp += earned_xp
            db.commit()
            db.refresh(student)
        message = "Верно! Отличный результат (+15 XP)"
    else:
        earned_xp = 0
        if student:
            # Транзакционное списание 1 жизни при ошибке
            student.lives = max(0, student.lives - 1)

            # Фиксируем ошибку в Progress
            prog = db.query(models.Progress).filter_by(user_id=student.id, lesson_id=lesson_id).first()
            if not prog:
                prog = models.Progress(user_id=student.id, lesson_id=lesson_id, errors_count=1, earned_xp=0, is_completed=False)
                db.add(prog)
            else:
                prog.errors_count += 1

            db.commit()
            db.refresh(student)
        message = f"Неверно. Правильный ответ: «{question.correct_answer}» (-1 жизнь)"

    lives_remaining = student.lives if student else 5

    return {
        "is_correct": is_correct,
        "earned_xp": earned_xp,
        "lives_left": lives_remaining,
        "correct_answer": question.correct_answer,
        "message": message
    }

# ======================================================================
# Модуль аудирования и алгоритм нечеткого сравнения Левенштейна (День 7)
# ======================================================================

def calculate_levenshtein_distance(str1: str, str2: str) -> int:
    """
    Классический алгоритм вычисления редакционного расстояния Левенштейна
    (матричный метод динамического программирования Вагнера — Фишера).
    Сложность: O(M * N).
    Возвращает минимальное количество односимвольных вставок, удалений и замен.
    """
    s1 = str1.strip().lower()
    s2 = str2.strip().lower()
    m, n = len(s1), len(s2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if s1[i - 1] == s2[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,       # удаление символа
                dp[i][j - 1] + 1,       # вставка символа
                dp[i - 1][j - 1] + cost # замена символа
            )
    return dp[m][n]


@app.post("/api/questions/{question_id}/check-audio", response_model=CheckAudioResponse, summary="Проверка заданий на аудирование (Listening) с толерантностью к опечаткам (День 7)")
def check_audio_question(
    question_id: int,
    payload: CheckAudioRequest,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    """
    Эндпоинт проверки заданий аудирования.
    Производит очистку строк от знаков пунктуации, вычисляет расстояние Левенштейна
    со строгим лимитом толерантности в 1 символ (порог dist <= 1).
    При dist == 0: ответ признается абсолютно верным (+15 XP).
    При dist == 1: ответ признается верным с пометкой 'Почти верно' (+15 XP, без списания жизней).
    При dist > 1: грубая ошибка, списание 1 жизни и вывод эталонного ответа.
    """
    question = db.query(models.Question).filter(models.Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Вопрос не найден")

    student = resolve_user(db, None, current_user)

    # Нормализация строк: приведение к нижнему регистру и удаление знаков пунктуации
    clean_user = re.sub(r"[^\w\s]", "", payload.user_answer.strip().lower())
    clean_target = re.sub(r"[^\w\s]", "", question.correct_answer.strip().lower())

    dist = calculate_levenshtein_distance(clean_user, clean_target)

    is_correct = False
    is_almost_correct = False
    earned_xp = 0
    message = ""

    if dist == 0:
        # Абсолютно верный ответ
        is_correct = True
        earned_xp = 15
        message = "Отлично! Текст аудиозаписи распознан абсолютно верно!"
        if student:
            student.xp += earned_xp
            db.commit()
            db.refresh(student)
    elif dist == 1:
        # Единичная опечатка - помечается как 'Почти верно' и засчитывается
        is_correct = True
        is_almost_correct = True
        earned_xp = 15
        message = f"Почти верно! Допущена незначительная опечатка (1 символ). Эталон: «{question.correct_answer}»"
        if student:
            student.xp += earned_xp
            db.commit()
            db.refresh(student)
    else:
        # Грубая орфографическая или смысловая ошибка (расстояние > 1)
        is_correct = False
        if student:
            student.lives = max(0, student.lives - 1)
            db.commit()
            db.refresh(student)
        message = f"Неверно. Допущено грубых ошибок: {dist}. Эталонный ответ: «{question.correct_answer}» (-1 жизнь)"

    lives_remaining = student.lives if student else 5

    return {
        "is_correct": is_correct,
        "is_almost_correct": is_almost_correct,
        "levenshtein_distance": dist,
        "earned_xp": earned_xp,
        "lives_left": lives_remaining,
        "correct_answer": question.correct_answer,
        "message": message
    }

# --- Пополнение жизней (День 8, Tic-Tac-Toe и покупка за 50 XP) ---

@app.post("/api/user/lives/refill", response_model=RefillLivesResponse, summary="Восстановление жизней (Крестики-нолики / 50 XP / Таймер)")
def refill_lives(
    payload: RefillLivesRequest,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    user = resolve_user(db, payload.user_id, current_user)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if user.lives >= 5:
        return {
            "status": "already_full",
            "action": payload.action,
            "lives": user.lives,
            "xp": user.xp,
            "message": "Запас жизней уже полный (5/5 жизней)"
        }

    if payload.action == "xp_purchase":
        if user.xp < 50:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Недостаточно очков опыта. Требуется 50 XP, ваш текущий баланс: {user.xp} XP"
            )
        user.xp -= 50
        user.lives = min(5, user.lives + 1)
        db.commit()
        db.refresh(user)
        message = f"Куплена 1 жизнь за 50 XP. Текущий баланс: {user.xp} XP"

    elif payload.action in ["tictactoe_win", "game_win"]:
        user.lives = min(5, user.lives + 1)
        db.commit()
        db.refresh(user)
        message = "Победа в крестики-нолики! Восстановлено 1 сердечко (+1 жизнь)"

    elif payload.action == "timer":
        user.lives = min(5, user.lives + 1)
        db.commit()
        db.refresh(user)
        message = "Жизнь восстановлена по автопополнению (+1 жизнь)"

    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Недопустимое действие '{payload.action}'. Допустимо: 'tictactoe_win', 'xp_purchase', 'timer'"
        )

    return {
        "status": "success",
        "action": payload.action,
        "lives": user.lives,
        "xp": user.xp,
        "message": message
    }


@app.post("/api/user/buy-life", response_model=BuyLifeResponse, summary="Покупка 1 жизни за 50 XP (День 8)")
def buy_life(
    payload: Optional[BuyLifeRequest] = None,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    """
    Эндпоинт покупки 1 жизни в обмен на 50 очков опыта (XP).
    - При user.lives >= 5: операция блокируется со статусом already_full (лимит 5).
    - При user.xp < 50: возвращается ошибка HTTP 400 Bad Request с описанием дефицита XP.
    - При успехе: транзакционно списывается 50 XP, прибавляется 1 жизнь и фиксируется commit в СУБД.
    """
    user_id = payload.user_id if payload else None
    user = resolve_user(db, user_id, current_user)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if user.lives >= 5:
        return {
            "status": "already_full",
            "lives": user.lives,
            "xp": user.xp,
            "cost_xp": 0,
            "message": "Пул жизней полон (5/5). Покупка не требуется."
        }

    if user.xp < 50:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Недостаточно очков опыта для покупки жизни. Требуется: 50 XP, текущий баланс: {user.xp} XP."
        )

    user.xp -= 50
    user.lives = min(5, user.lives + 1)
    db.commit()
    db.refresh(user)

    return {
        "status": "success",
        "lives": user.lives,
        "xp": user.xp,
        "cost_xp": 50,
        "message": f"Успешно приобретена 1 жизнь за 50 XP! Текущий баланс: {user.lives}/5 жизней, {user.xp} XP."
    }


# ======================================================================
# Мини-игра «Крестики-нолики»: прямое начисление жизни при победе
# ======================================================================

@app.post("/api/tictactoe/win", response_model=TicTacToeWinResponse, summary="Восстановление жизни за победу в Крестики-нолики")
@app.post("/api/tictactoe/reward", response_model=TicTacToeWinResponse, summary="Восстановление жизни за победу в Крестики-нолики")
@app.post("/api/game/tictactoe-win", response_model=TicTacToeWinResponse, summary="Восстановление жизни за победу в Крестики-нолики")
def claim_tictactoe_win(
    payload: TicTacToeWinRequest,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    """
    Эндпоинт восстановления жизней через мини-игру «Крестики-нолики».
    Принимает флаг победы (is_win). При True восстанавливает +1 сердечко (макс. 5).
    """
    user = resolve_user(db, payload.user_id, current_user)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if not payload.is_win:
        return {
            "status": "no_reward",
            "is_win": False,
            "lives": user.lives,
            "max_lives": 5,
            "message": "Победа не зафиксирована. Сердечко не начислено."
        }

    if user.lives >= 5:
        return {
            "status": "already_full",
            "is_win": True,
            "lives": user.lives,
            "max_lives": 5,
            "message": "Запас жизней уже максимален (5/5 сердечек)."
        }

    # Транзакционное начисление +1 жизни
    user.lives = min(5, user.lives + 1)
    db.commit()
    db.refresh(user)

    return {
        "status": "success",
        "is_win": True,
        "lives": user.lives,
        "max_lives": 5,
        "message": "🎉 Победа в «Крестики-нолики» подтверждена! Восстановлено +1 ❤️ сердечко."
    }


# ======================================================================
# Босс-файт: валидация QTE с лимитом времени и 3 раундами (списание жизней)
# ======================================================================

@app.get("/api/boss/info", response_model=BossInfoResponse, summary="Получение безопасных данных босса (3 раунда QTE)")
def get_boss_info_by_level(
    level: str = Query("A1", description="Уровень: A1, A2, B1, B2, C1"),
    boss_id: Optional[int] = Query(None, description="ID узла босса"),
    db: Session = Depends(get_db)
):
    """Возвращает данные о боссе и 3 раундах для клиента (без правильных ответов)."""
    target = None
    if boss_id:
        target = db.query(models.Lesson).filter(models.Lesson.id == boss_id).first()
    if not target:
        target = db.query(models.Lesson).filter(
            models.Lesson.level == level.strip().upper(),
            models.Lesson.node_type == "boss_node"
        ).first()

    if not target:
        raise HTTPException(status_code=404, detail=f"Босс для уровня {level} не найден")

    boss_raw = {}
    if target.content_data:
        try:
            boss_raw = json.loads(target.content_data)
        except Exception:
            pass

    safe_rounds = []
    rounds_list = boss_raw.get("rounds", [])
    for r in rounds_list:
        safe_rounds.append({
            "round": r.get("round", 1),
            "type": r.get("type", "choice"),
            "prompt": r.get("prompt", ""),
            "target_word": r.get("target_word", ""),
            "options": r.get("options", []),
            "time_limit": float(r.get("time_limit", 5.0))
        })

    return {
        "boss_id": target.id,
        "level": target.level,
        "boss_name": boss_raw.get("boss_name", "Dark Sovereign"),
        "boss_title": boss_raw.get("boss_title", "Повелитель теней"),
        "boss_emoji": boss_raw.get("boss_emoji", "👹"),
        "hp_max": 3,
        "rounds": safe_rounds
    }


@app.get("/api/boss/{boss_id}", response_model=BossInfoResponse, summary="Получение данных босса по ID")
def get_boss_info_by_id(
    boss_id: int,
    db: Session = Depends(get_db)
):
    target = db.query(models.Lesson).filter(models.Lesson.id == boss_id).first()
    if not target:
        raise HTTPException(status_code=404, detail=f"Босс с ID {boss_id} не найден")

    boss_raw = {}
    if target.content_data:
        try:
            boss_raw = json.loads(target.content_data)
        except Exception:
            pass

    safe_rounds = []
    rounds_list = boss_raw.get("rounds", [])
    for r in rounds_list:
        safe_rounds.append({
            "round": r.get("round", 1),
            "type": r.get("type", "choice"),
            "prompt": r.get("prompt", ""),
            "target_word": r.get("target_word", ""),
            "options": r.get("options", []),
            "time_limit": float(r.get("time_limit", 5.0))
        })

    return {
        "boss_id": target.id,
        "level": target.level,
        "boss_name": boss_raw.get("boss_name", "Dark Sovereign"),
        "boss_title": boss_raw.get("boss_title", "Повелитель теней"),
        "boss_emoji": boss_raw.get("boss_emoji", "👹"),
        "hp_max": 3,
        "rounds": safe_rounds
    }


@app.post("/api/boss/check", response_model=BossCheckResponse, summary="Многоэтапная валидация боя с боссом (QTE серии)")
@app.post("/api/boss/check-answer", response_model=BossCheckResponse, summary="Алиас проверки босса")
@app.post("/api/boss/fight", response_model=BossCheckResponse, summary="Алиас проверки босса")
@app.post("/api/lessons/{lesson_id}/boss-check", response_model=BossCheckResponse, summary="Проверка босса по уроку")
def check_boss_round(
    payload: BossCheckRequest,
    lesson_id: Optional[int] = None,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    """
    Многоэтапная валидация Босс-файта (CCG QTE):
    - Поддерживает пошаговую проверку каждого раунда (1, 2, 3) или проверку серии раундов.
    - Строго контролирует затраченное время (time_spent <= time_limit + 0.3s).
    - При ошибке или таймауте: транзакционно -1 жизнь (❤️) игрока.
    - При успехе раунда: -1 HP у босса.
    - При победе в 3 раунде: босс повержен, +100 XP, прогресс темы завершен, выдача ачивки!
    """
    student = resolve_user(db, payload.user_id, current_user)
    if not student:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    # Поиск сущности босса
    target_id = lesson_id or payload.boss_id
    boss_node = None
    if target_id:
        boss_node = db.query(models.Lesson).filter(models.Lesson.id == target_id).first()
    elif payload.level:
        boss_node = db.query(models.Lesson).filter(
            models.Lesson.level == payload.level.strip().upper(),
            models.Lesson.node_type == "boss_node"
        ).first()

    boss_cfg = {}
    if boss_node and boss_node.content_data:
        try:
            boss_cfg = json.loads(boss_node.content_data)
        except Exception:
            pass

    rounds_cfg = boss_cfg.get("rounds", [])

    # Режим 1: Проверка серии раундов (если передано поле rounds)
    if payload.rounds and len(payload.rounds) > 0:
        all_passed = True
        total_time = 0.0
        last_msg = ""
        for att in payload.rounds:
            r_idx = att.round_index
            target_r = next((r for r in rounds_cfg if r.get("round") == r_idx), None)
            if not target_r:
                continue

            r_limit = float(target_r.get("time_limit", 5.0))
            is_timeout = att.time_spent > (r_limit + 0.3)
            exp_ans = target_r.get("correct_answer", "").strip().lower()
            is_ans_ok = att.user_answer.strip().lower() == exp_ans

            total_time += att.time_spent
            if is_timeout or not is_ans_ok:
                all_passed = False
                student.lives = max(0, student.lives - 1)
                db.commit()
                db.refresh(student)
                reason = "превышен лимит времени" if is_timeout else f"неверный ответ (ожидалось: «{exp_ans}»)"
                return {
                    "is_victory": False,
                    "is_round_success": False,
                    "round_index": r_idx,
                    "boss_hp_left": max(1, 4 - r_idx),
                    "lives_left": student.lives,
                    "time_spent": att.time_spent,
                    "time_limit": r_limit,
                    "time_limit_exceeded": is_timeout,
                    "earned_xp": 0,
                    "correct_answer": exp_ans,
                    "message": f"💀 Раунд {r_idx} провален: {reason}. Списано 1 сердечко (-1 ❤️)!"
                }

        # Все раунды пройдены!
        earned_xp = 100
        student.xp += earned_xp
        if boss_node:
            prog = db.query(models.Progress).filter_by(user_id=student.id, lesson_id=boss_node.id).first()
            if not prog:
                prog = models.Progress(user_id=student.id, lesson_id=boss_node.id, earned_xp=earned_xp, is_completed=True, errors_count=0)
                db.add(prog)
            else:
                prog.is_completed = True
                prog.earned_xp += earned_xp

            ach_code = f"boss_slayer_{boss_node.level.lower()}"
            ach = db.query(models.Achievement).filter_by(code=ach_code).first()
            if ach:
                ua = db.query(models.UserAchievement).filter_by(user_id=student.id, achievement_id=ach.id).first()
                if not ua:
                    db.add(models.UserAchievement(user_id=student.id, achievement_id=ach.id, unlocked_at=datetime.now().date().isoformat()))

        db.commit()
        db.refresh(student)
        return {
            "is_victory": True,
            "is_round_success": True,
            "round_index": 3,
            "boss_hp_left": 0,
            "lives_left": student.lives,
            "time_spent": total_time,
            "time_limit": 5.0,
            "time_limit_exceeded": False,
            "earned_xp": earned_xp,
            "correct_answer": None,
            "message": f"🏆 БОСС ПОВЕРЖЕН! Все 3 раунда завершены триумфом! Начислено +{earned_xp} XP!"
        }

    # Режим 2: Пошаговая проверка отдельного раунда
    curr_round_idx = payload.round_index or 1
    target_round = next((r for r in rounds_cfg if r.get("round") == curr_round_idx), None)

    # Запасные эталонные ответы для обратной совместимости
    if not target_round:
        expected_ans = "бежать" if payload.level != "A2" else "строить"
        r_time_limit = 5.0
    else:
        expected_ans = target_round.get("correct_answer", "бежать")
        r_time_limit = float(target_round.get("time_limit", 5.0))

    user_ans = (payload.user_answer or "").strip()
    user_time = float(payload.time_spent or 0.0)

    # Строгая проверка таймаута с допуском 0.35s на сетевую задержку
    time_limit_exceeded = user_time > (r_time_limit + 0.35)

    # Проверка ответа (нечувствительно к регистру и пробелам)
    is_correct = user_ans.lower() == expected_ans.strip().lower()
    is_round_ok = is_correct and not time_limit_exceeded

    if is_round_ok:
        boss_hp_left = max(0, 3 - curr_round_idx)
        is_victory = (curr_round_idx >= 3)
        earned_xp = 100 if is_victory else 25
        student.xp += earned_xp

        if is_victory and boss_node:
            prog = db.query(models.Progress).filter_by(user_id=student.id, lesson_id=boss_node.id).first()
            if not prog:
                prog = models.Progress(user_id=student.id, lesson_id=boss_node.id, earned_xp=earned_xp, is_completed=True, errors_count=0)
                db.add(prog)
            else:
                prog.is_completed = True
                prog.earned_xp += earned_xp

            ach_code = f"boss_slayer_{boss_node.level.lower()}"
            ach = db.query(models.Achievement).filter_by(code=ach_code).first()
            if ach:
                ua = db.query(models.UserAchievement).filter_by(user_id=student.id, achievement_id=ach.id).first()
                if not ua:
                    db.add(models.UserAchievement(user_id=student.id, achievement_id=ach.id, unlocked_at=datetime.now().date().isoformat()))

        db.commit()
        db.refresh(student)

        if is_victory:
            msg = f"🏆 БОСС ПОВЕРЖЕН! Финальный удар в цель за {user_time:.1f} сек! (+{earned_xp} XP)"
        else:
            msg = f"⚔️ Удар пробил защиту босса! Раунд {curr_round_idx}/3 успешен (-1 HP босса)!"

        return {
            "is_victory": is_victory,
            "is_round_success": True,
            "round_index": curr_round_idx,
            "boss_hp_left": boss_hp_left,
            "lives_left": student.lives,
            "time_spent": user_time,
            "time_limit": r_time_limit,
            "time_limit_exceeded": False,
            "earned_xp": earned_xp,
            "correct_answer": expected_ans,
            "message": msg
        }
    else:
        # Транзакционное списание 1 сердечка при ошибке или таймауте
        student.lives = max(0, student.lives - 1)
        db.commit()
        db.refresh(student)

        boss_hp_left = max(1, 4 - curr_round_idx)
        if time_limit_exceeded:
            msg = f"💀 Время вышло! {user_time:.1f} сек (лимит: {r_time_limit:.1f} сек). Босс контратаковал: -1 ❤️!"
        else:
            msg = f"💀 Промах! Правильный ответ: «{expected_ans}». Босс контратаковал: -1 ❤️!"

        return {
            "is_victory": False,
            "is_round_success": False,
            "round_index": curr_round_idx,
            "boss_hp_left": boss_hp_left,
            "lives_left": student.lives,
            "time_spent": user_time,
            "time_limit": r_time_limit,
            "time_limit_exceeded": time_limit_exceeded,
            "earned_xp": 0,
            "correct_answer": expected_ans,
            "message": msg
        }

# --- Завершение урока, расчет опыта и Daily Streak (День 9) ---

@app.post("/api/lessons/{lesson_id}/complete", response_model=CompleteLessonResponse, summary="Завершение урока с начислением XP и Daily Streak")
def complete_lesson(
    lesson_id: int,
    payload: CompleteLessonRequest,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Урок не найден")

    user = resolve_user(db, payload.user_id, current_user)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    # 1. Формула начисления опыта:
    # Базовый балл 100 XP с вычетом штрафа за каждую ошибку (10 XP за ошибку), гарантированный пол 20 XP
    base_xp = 100
    penalty = payload.errors_count * 10
    calculated_xp = max(20, base_xp - penalty)

    progress = db.query(models.Progress).filter_by(user_id=user.id, lesson_id=lesson_id).first()
    is_repeated = False
    if progress and progress.is_completed:
        is_repeated = True
        # 2. Защита от фарминга опыта: понижающий коэффициент 0.5x при повторном прохождении
        earned_xp = max(10, int(calculated_xp * 0.5))
        progress.earned_xp += earned_xp
        progress.errors_count = payload.errors_count
        message = f"Урок пройден повторно. Применен антифарминг множитель 0.5x: +{earned_xp} XP"
    else:
        earned_xp = calculated_xp
        if not progress:
            progress = models.Progress(
                user_id=user.id,
                lesson_id=lesson_id,
                errors_count=payload.errors_count,
                earned_xp=earned_xp,
                is_completed=True
            )
            db.add(progress)
        else:
            progress.is_completed = True
            progress.errors_count = payload.errors_count
            progress.earned_xp += earned_xp
        message = f"Урок успешно завершен! Начислено +{earned_xp} XP"

    # Персистентное обновление баланса XP пользователя в БД
    user.xp += earned_xp
    db.flush()

    # 3. Сервис непрерывной ударной серии (Daily Streak)
    streak_info = update_daily_streak(user, db)

    # 4. Движок достижений (Achievement Engine): проверка триггеров и запись в user_achievements
    new_achievements = check_achievements_engine(user, payload.errors_count, db)

    db.commit()
    db.refresh(user)

    return {
        "status": "completed",
        "lesson_id": lesson_id,
        "earned_xp": earned_xp,
        "total_xp": user.xp,
        "is_repeated": is_repeated,
        "streak_days": user.streak_days,
        "new_achievements": new_achievements,
        "message": message
    }

# --- Личный словарь (День 10) ---

@app.get("/api/dictionary", response_model=List[DictionaryWordResponse], summary="Просмотр личного словаря пользователя")
def get_dictionary(
    search: Optional[str] = Query(None, description="Поиск по слову или переводу"),
    user_id: Optional[int] = Query(None, description="ID пользователя"),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    user = resolve_user(db, user_id, current_user)
    if not user:
        return []

    query = db.query(models.DictionaryWord).filter(models.DictionaryWord.user_id == user.id)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            (models.DictionaryWord.word.ilike(pattern)) |
            (models.DictionaryWord.translation.ilike(pattern))
        )
    words = query.order_by(models.DictionaryWord.id.desc()).all()
    return [w.to_dict() for w in words]

@app.post("/api/dictionary", response_model=DictionaryWordResponse, status_code=status.HTTP_201_CREATED, summary="Добавление слова в личный словарь (защита от дублей)")
def add_dictionary_word(
    payload: DictionaryWordCreate,
    user_id: Optional[int] = Query(None, description="ID пользователя"),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    user = resolve_user(db, user_id, current_user)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    clean_word = payload.word.strip()
    # Защита от дублей без учета регистра для текущего пользователя
    existing = db.query(models.DictionaryWord).filter(
        models.DictionaryWord.user_id == user.id,
        func.lower(models.DictionaryWord.word) == clean_word.lower()
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Слово «{clean_word}» уже есть в вашем личном словаре"
        )

    new_word = models.DictionaryWord(
        user_id=user.id,
        word=clean_word,
        translation=payload.translation.strip(),
        context_sentence=payload.context_sentence.strip() if payload.context_sentence else None,
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M")
    )
    db.add(new_word)
    db.commit()
    db.refresh(new_word)
    return new_word.to_dict()

@app.delete("/api/dictionary/{word_id}", summary="Удаление слова из словаря")
def delete_dictionary_word(
    word_id: int,
    user_id: Optional[int] = Query(None, description="ID пользователя"),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    user = resolve_user(db, user_id, current_user)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    word = db.query(models.DictionaryWord).filter(
        models.DictionaryWord.id == word_id,
        models.DictionaryWord.user_id == user.id
    ).first()
    if not word:
        raise HTTPException(status_code=404, detail="Слово не найдено в словаре")

    db.delete(word)
    db.commit()
    return {"status": "deleted", "id": word_id, "message": f"Слово «{word.word}» успешно удалено"}


# --- Алиасы для личного словаря (Vocabulary, День 19) ---

@app.get("/api/vocabulary", response_model=List[DictionaryWordResponse], summary="Просмотр личного словаря (алиас)")
def get_vocabulary(
    search: Optional[str] = Query(None, description="Поиск по слову или переводу"),
    user_id: Optional[int] = Query(None, description="ID пользователя"),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    return get_dictionary(search=search, user_id=user_id, current_user=current_user, db=db)


@app.post("/api/vocabulary", response_model=DictionaryWordResponse, status_code=status.HTTP_201_CREATED, summary="Добавление слова в словарь (алиас)")
def add_vocabulary_word(
    payload: DictionaryWordCreate,
    user_id: Optional[int] = Query(None, description="ID пользователя"),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    return add_dictionary_word(payload=payload, user_id=user_id, current_user=current_user, db=db)


@app.delete("/api/vocabulary/{word_id}", summary="Удаление слова из словаря (алиас)")
def delete_vocabulary_word(
    word_id: int,
    user_id: Optional[int] = Query(None, description="ID пользователя"),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    return delete_dictionary_word(word_id=word_id, user_id=user_id, current_user=current_user, db=db)


# --- Загрузка аудиофайлов преподавателем (День 20, MP3 upload) ---

@app.post("/api/teacher/upload-audio", summary="Загрузка MP3-аудиофайлов для упражнений аудирования (RBAC Teacher)")
async def upload_audio_file(
    file: UploadFile = File(...),
    teacher: models.User = Depends(get_current_teacher)
):
    """
    Загрузка MP3-аудиофайлов через multipart/form-data.
    Валидирует расширение (.mp3) и лимит размера (до 10 МБ).
    Сохраняет в backend/static/audio/{filename} и возвращает статический URL.
    """
    if not file.filename.lower().endswith(".mp3"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Недопустимый формат файла. Разрешены только аудиофайлы формата .mp3"
        )

    content = await file.read()
    MAX_SIZE = 10 * 1024 * 1024  # 10 MB
    if len(content) > MAX_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Превышен максимальный размер файла. Лимит: 10 МБ"
        )

    import uuid
    safe_name = f"{uuid.uuid4().hex[:8]}_{re.sub(r'[^a-zA-Z0-9_.-]', '_', file.filename)}"
    audio_dir = os.path.join(STATIC_DIR, "audio")
    os.makedirs(audio_dir, exist_ok=True)
    audio_path = os.path.join(audio_dir, safe_name)
    with open(audio_path, "wb") as f:
        f.write(content)

    return {
        "status": "success",
        "filename": safe_name,
        "url": f"/static/audio/{safe_name}",
        "size_bytes": len(content),
        "message": "Аудиофайл успешно загружен на сервер и готов к воспроизведению"
    }

# --- RBAC Управление уроками преподавателя (День 10, A1-C1) ---

@app.post("/api/teacher/lessons", status_code=status.HTTP_201_CREATED, summary="Сохранение черновика урока преподавателем (RBAC Teacher)")
def create_lesson_draft(
    payload: LessonDraftCreateDTO,
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    valid_levels = ["A1", "A2", "B1", "B2", "C1"]
    level_upper = payload.level.strip().upper()
    if level_upper not in valid_levels:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Недопустимый уровень курса '{payload.level}'. Допустимо: {', '.join(valid_levels)}"
        )

    order_idx = payload.order_index
    if not order_idx:
        max_order = db.query(func.max(models.Lesson.order_index)).filter(models.Lesson.level == level_upper).scalar()
        order_idx = (max_order or 0) + 1

    new_lesson = models.Lesson(
        level=level_upper,
        title=payload.title.strip(),
        order_index=order_idx,
        is_published=False  # Сохраняется как черновик!
    )
    db.add(new_lesson)
    db.flush()

    # Добавление вложенных упражнений
    for q in payload.questions:
        opts_json = json.dumps(q.options, ensure_ascii=False) if not isinstance(q.options, str) else q.options
        new_q = models.Question(
            lesson_id=new_lesson.id,
            question_type=q.question_type.lower(),
            prompt=q.prompt,
            options_json=opts_json,
            correct_answer=q.correct_answer
        )
        db.add(new_q)

    db.commit()
    db.refresh(new_lesson)

    res = new_lesson.to_dict()
    res["questions"] = [q.to_dict() for q in new_lesson.questions]
    res["status"] = "draft"
    res["message"] = f"Черновик темы «{new_lesson.title}» ({level_upper}) успешно сохранен"
    return res

# --- Достижения и профиль ---

@app.get("/api/user/achievements", summary="Список всех достижений с отметкой полученных")
def get_user_achievements(
    user_id: Optional[int] = Query(None, description="ID пользователя"),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    user = resolve_user(db, user_id, current_user)
    all_achievements = db.query(models.Achievement).all()
    user_unlocked_map = {}
    if user:
        unlocked = db.query(models.UserAchievement).filter_by(user_id=user.id).all()
        for u in unlocked:
            user_unlocked_map[u.achievement_id] = u.unlocked_at

    result = []
    for a in all_achievements:
        is_unlocked = a.id in user_unlocked_map
        result.append({
            "id": a.id,
            "code": a.code,
            "title": a.title,
            "description": a.description,
            "is_unlocked": is_unlocked,
            "unlocked_at": user_unlocked_map.get(a.id)
        })
    return result

@app.get("/api/lessons", summary="Список учебных тем с вопросами")
def get_lessons(level: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(models.Lesson).filter(models.Lesson.is_published == True)
    if level:
        query = query.filter(models.Lesson.level == level.strip().upper())
    lessons = query.order_by(models.Lesson.order_index).all()
    result = []
    for l in lessons:
        item = l.to_dict()
        item["questions"] = [q.to_dict() for q in l.questions]
        result.append(item)
    return result

@app.get("/api/lessons/{lesson_id}", summary="Получение деталей урока")
def get_lesson(lesson_id: int, db: Session = Depends(get_db)):
    lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Урок не найден")
    data = lesson.to_dict()
    data["questions"] = [q.to_dict() for q in lesson.questions]
    return data

@app.get("/api/achievements", summary="Список достижений")
def get_achievements(db: Session = Depends(get_db)):
    achievements = db.query(models.Achievement).all()
    return [a.to_dict() for a in achievements]

@app.get("/api/user/profile", summary="Публичный профиль студента")
def get_user_profile(
    user_id: Optional[int] = Query(None, description="ID пользователя"),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    user = resolve_user(db, user_id, current_user)
    if not user:
        return {
            "email": "student@mkp.by",
            "role": "student",
            "xp": 120,
            "lives": 5,
            "streak_days": 3,
            "last_active_date": datetime.now().date().isoformat()
        }
    return user.to_dict()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
