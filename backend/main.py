import os
import re
import json
import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Union, Dict, Any

from fastapi import FastAPI, Depends, HTTPException, status, Query, UploadFile, File, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel, Field
from jose import jwt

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
from nlp_utils import (
    normalize_english_text,
    calculate_levenshtein_distance,
    adaptive_levenshtein_evaluate,
)

# Создание таблиц при запуске (если еще не созданы)
Base.metadata.create_all(bind=engine)

VALID_LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]
LEVEL_XP_BONUS = {"A1": 0, "A2": 2, "B1": 4, "B2": 6, "C1": 8, "C2": 10}
ALLOWED_TTS_VOICES = [
    "en-US-GuyNeural",
    "en-US-JennyNeural",
    "en-GB-SoniaNeural",
    "en-GB-RyanNeural",
]

app = FastAPI(
    title="English Platform API (EngTruck)",
    description="REST API для интерактивной платформы изучения английского языка A1–C2 (FastAPI + SQLAlchemy + JWT + RBAC)",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
STATIC_DIR = os.path.join(BASE_DIR, "static")
AUDIO_DIR = os.path.join(STATIC_DIR, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

FRONTEND_DIST_DIR = os.path.join(ROOT_DIR, "frontend", "dist")
FRONTEND_ASSETS_DIR = os.path.join(FRONTEND_DIST_DIR, "assets")
if os.path.isdir(FRONTEND_ASSETS_DIR):
    app.mount("/assets", StaticFiles(directory=FRONTEND_ASSETS_DIR), name="frontend_assets")


# ======================================================================
# Вспомогательные сервисы авторизации
# ======================================================================

def get_optional_current_user(
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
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
    current_user: Optional[models.User] = None,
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

class UserRegisterRequest(BaseModel):
    email: str = Field(..., example="new_student@mkp.by")
    password: str = Field(..., min_length=4, example="password123")
    username: Optional[str] = Field(default=None, example="Студент")
    role: Optional[str] = Field(default="student", example="student")


class UserLoginRequest(BaseModel):
    email: str = Field(..., example="student@mkp.by")
    password: str = Field(..., example="student123")
    role: Optional[str] = Field(default=None)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


class SafeQuestionResponse(BaseModel):
    """Безопасная DTO-схема вопроса без correct_answer для исключения читинга на клиенте."""
    id: int
    lesson_id: int
    question_type: str
    prompt: str
    options: Union[List[Any], Dict[str, Any], str]
    difficulty: int = 1
    order_index: int = 1
    audio_url: Optional[str] = ""


class LessonStudyResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = ""
    theory_text: Optional[str] = ""
    level: str
    order_index: int
    node_type: str = "lesson"
    xp_reward: int = 100
    is_published: bool = True
    content_data: Optional[Any] = None
    questions: List[SafeQuestionResponse]


class LessonTreeItem(BaseModel):
    id: int
    level: str
    title: str
    description: Optional[str] = ""
    theory_text: Optional[str] = ""
    order_index: int
    node_type: str = "lesson"
    content_data: Optional[Any] = None
    xp_reward: int = 100
    xp: int = 100
    questions_count: int
    status: str
    earned_xp: int = 0
    errors_count: int = 0


# --- Босс-файт ---
class BossRoundAttemptDTO(BaseModel):
    round_index: int = Field(default=1, ge=1, le=3)
    user_answer: str
    time_spent: float = Field(..., ge=0)


class BossCheckRequest(BaseModel):
    boss_id: Optional[int] = None
    level: Optional[str] = "A1"
    round_index: Optional[int] = Field(default=1, ge=1, le=3)
    user_answer: Optional[str] = None
    time_spent: Optional[float] = Field(default=None, ge=0)
    rounds: Optional[List[BossRoundAttemptDTO]] = None
    user_id: Optional[int] = None


BossCheckAnswerRequest = BossCheckRequest


class BossCheckResponse(BaseModel):
    is_victory: bool
    is_round_success: bool = True
    round_index: int = 1
    boss_hp_left: int = 3
    lives_left: int
    time_spent: float = 0.0
    time_limit: float = 5.0
    time_limit_exceeded: bool = False
    earned_xp: int = 0
    correct_answer: Optional[str] = None
    message: str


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


# --- Крестики-нолики ---
class TicTacToeWinRequest(BaseModel):
    is_win: bool = True
    user_id: Optional[int] = None


class TicTacToeWinResponse(BaseModel):
    status: str
    is_win: bool
    lives: int
    max_lives: int = 5
    message: str


# --- Валидация ответов ---
class CheckAnswerRequest(BaseModel):
    question_id: int
    user_answer: str
    preview: bool = False


class CheckAnswerResponse(BaseModel):
    is_correct: bool
    is_almost_correct: bool = False
    similarity_percent: float = 100.0
    typo_details: List[Dict[str, str]] = []
    earned_xp: int
    lives_left: int
    correct_answer: str
    explanation: str = ""
    difficulty: int = 1
    message: str


class CheckAudioRequest(BaseModel):
    user_answer: str
    preview: bool = False


class CheckAudioResponse(BaseModel):
    is_correct: bool
    is_almost_correct: bool = False
    levenshtein_distance: int
    similarity_percent: float = 100.0
    typo_details: List[Dict[str, str]] = []
    earned_xp: int = 0
    lives_left: int
    correct_answer: str
    explanation: str = ""
    message: str


# --- Жизни и XP ---
class RefillLivesRequest(BaseModel):
    action: str
    user_id: Optional[int] = None


class RefillLivesResponse(BaseModel):
    status: str
    action: str
    lives: int
    xp: int
    message: str


class BuyLifeRequest(BaseModel):
    user_id: Optional[int] = None


class BuyLifeResponse(BaseModel):
    status: str
    lives: int
    xp: int
    cost_xp: int = 50
    message: str


class CompleteLessonRequest(BaseModel):
    errors_count: int = Field(default=0, ge=0)
    user_id: Optional[int] = None
    preview: bool = False


class CompleteLessonResponse(BaseModel):
    status: str
    lesson_id: int
    earned_xp: int
    total_xp: int
    is_repeated: bool
    streak_days: int
    new_achievements: List[str] = []
    message: str


# --- Словарь ---
class DictionaryWordCreate(BaseModel):
    word: str = Field(..., min_length=1)
    translation: str = Field(..., min_length=1)
    context_sentence: Optional[str] = None


class DictionaryWordResponse(BaseModel):
    id: int
    user_id: int
    word: str
    translation: str
    context_sentence: Optional[str] = None
    created_at: Optional[str] = None


# --- Схемы Студии Преподавателя (RBAC) ---
class QuestionUpsertDTO(BaseModel):
    id: Optional[int] = None
    question_type: str = Field(..., example="choice")
    prompt: str = Field(..., min_length=1)
    options: Any = Field(default_factory=list)
    correct_answer: str = Field(..., min_length=1)
    difficulty: int = Field(default=1, ge=1, le=5)
    order_index: Optional[int] = None
    explanation: Optional[str] = ""
    audio_url: Optional[str] = ""


class LessonDraftCreateDTO(BaseModel):
    title: str = Field(..., min_length=2)
    level: str = Field(..., example="B1")
    description: Optional[str] = ""
    theory_text: Optional[str] = ""
    theory: Optional[str] = None  # Обратная совместимость
    order_index: Optional[int] = None
    is_published: Optional[bool] = False
    xp_reward: Optional[int] = Field(default=None, ge=20, le=1000)
    questions: Optional[List[QuestionUpsertDTO]] = Field(default_factory=list)


class LessonUpdateDTO(BaseModel):
    title: Optional[str] = None
    level: Optional[str] = None
    description: Optional[str] = None
    theory_text: Optional[str] = None
    order_index: Optional[int] = None
    is_published: Optional[bool] = None
    xp_reward: Optional[int] = Field(default=None, ge=20, le=1000)
    questions: Optional[List[QuestionUpsertDTO]] = None


class GenerateTTSRequest(BaseModel):
    text: str = Field(..., min_length=2, max_length=600)
    voice: str = Field(default="en-US-GuyNeural")


class StudentRewardRequest(BaseModel):
    bonus_xp: int = Field(default=0, ge=0, le=5000)
    restore_lives: bool = Field(default=False)
    set_lives: Optional[int] = Field(default=None, ge=0, le=5)


class AnnouncementUpsertDTO(BaseModel):
    title: str = Field(default="Весть от трактирщика", min_length=1, max_length=255)
    message: str = Field(..., min_length=2)
    is_active: bool = Field(default=True)


class CourseImportDTO(BaseModel):
    level: Optional[str] = None
    lessons: Optional[List[LessonDraftCreateDTO]] = None
    lesson: Optional[LessonDraftCreateDTO] = None


# ======================================================================
# Вспомогательные сервисные функции
# ======================================================================

def compute_lesson_tree(lessons: List[models.Lesson], user_id: Optional[int], db: Session) -> List[dict]:
    """
    Машина состояний дорожки обучения по каждому уровню A1–C2.
    Первый узел каждого уровня всегда доступен; последующие открываются по завершении предыдущего.
    """
    progress_map = {}
    if user_id:
        user_progress = db.query(models.Progress).filter(models.Progress.user_id == user_id).all()
        for p in user_progress:
            progress_map[p.lesson_id] = p

    # Группируем по уровню, чтобы порядок внутри A1..C2 вычислялся независимо
    grouped: Dict[str, List[models.Lesson]] = {}
    for l in lessons:
        grouped.setdefault(l.level, []).append(l)

    tree = []
    for level_lessons in grouped.values():
        level_lessons.sort(key=lambda x: (x.order_index, x.id))
        for i, l in enumerate(level_lessons):
            p = progress_map.get(l.id)
            is_comp = p.is_completed if p else False
            node_type = getattr(l, "node_type", "lesson") or "lesson"

            if is_comp:
                l_status = "completed"
            elif i == 0:
                l_status = "unlocked"
            else:
                prev_lesson = level_lessons[i - 1]
                prev_p = progress_map.get(prev_lesson.id)

                if node_type == "comic_node":
                    level_regular = [
                        item for item in level_lessons
                        if (getattr(item, "node_type", "lesson") or "lesson") == "lesson"
                    ]
                    all_regular_done = all(
                        progress_map.get(item.id) and progress_map[item.id].is_completed
                        for item in level_regular
                    )
                    l_status = "unlocked" if all_regular_done else "locked"
                else:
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
                "description": getattr(l, "description", "") or "",
                "theory_text": getattr(l, "theory_text", "") or "",
                "order_index": l.order_index,
                "node_type": node_type,
                "content_data": parsed_content,
                "xp_reward": getattr(l, "xp_reward", 100) or 100,
                "xp": getattr(l, "xp_reward", 100) or 100,
                "questions_count": len(l.questions) if l.questions else 0,
                "status": l_status,
                "earned_xp": p.earned_xp if p else 0,
                "errors_count": p.errors_count if p else 0,
            })
    return tree


def compute_question_xp(question: models.Question, is_almost: bool = False) -> int:
    diff = max(1, min(5, getattr(question, "difficulty", 1) or 1))
    lvl = question.lesson.level if question.lesson else "A1"
    bonus = LEVEL_XP_BONUS.get(lvl, 0)
    raw = 12 + diff * 3 + bonus
    return max(10, int(raw * 0.85)) if is_almost else raw


def evaluate_question_answer(question: models.Question, user_ans: str) -> Dict[str, Any]:
    """
    Универсальная проверка ответа для всех 6 типов заданий (+ legacy алиасы):
    choice, builder, translation (spelling/writing), qa (dialogue), match, listening.
    """
    q_type = (question.question_type or "choice").strip().lower()
    raw_correct = (question.correct_answer or "").strip()
    raw_user = (user_ans or "").strip()

    try:
        opts = json.loads(question.options_json) if question.options_json else []
    except Exception:
        opts = []

    if q_type == "choice":
        ok = raw_user.lower() == raw_correct.lower()
        return {
            "is_correct": ok,
            "is_almost_correct": False,
            "similarity_percent": 100.0 if ok else 0.0,
            "typo_details": [],
        }

    if q_type == "builder":
        clean_u = normalize_english_text(raw_user)
        clean_c = normalize_english_text(raw_correct)
        ok = clean_u == clean_c
        return {
            "is_correct": ok,
            "is_almost_correct": False,
            "similarity_percent": 100.0 if ok else 0.0,
            "typo_details": [],
        }

    if q_type == "match":
        def parse_match_pairs(text: str) -> set:
            pairs = set()
            for item in text.split(","):
                if ":" in item:
                    k, v = item.split(":", 1)
                    pairs.add((k.strip().lower(), v.strip().lower()))
            return pairs
        ok = parse_match_pairs(raw_user) == parse_match_pairs(raw_correct)
        return {
            "is_correct": ok,
            "is_almost_correct": False,
            "similarity_percent": 100.0 if ok else 0.0,
            "typo_details": [],
        }

    if q_type == "listening":
        is_comprehension = isinstance(opts, dict) and (
            opts.get("mode") == "comprehension" or bool(opts.get("choices"))
        )
        if is_comprehension:
            ok = raw_user.lower() == raw_correct.lower()
            return {
                "is_correct": ok,
                "is_almost_correct": False,
                "similarity_percent": 100.0 if ok else 0.0,
                "typo_details": [],
            }
        return adaptive_levenshtein_evaluate(raw_user, raw_correct)

    if q_type in ("qa", "dialogue"):
        has_choices = (isinstance(opts, list) and len(opts) > 0) or (
            isinstance(opts, dict) and isinstance(opts.get("choices"), list) and len(opts.get("choices")) > 0
        )
        if has_choices:
            ok = raw_user.lower() == raw_correct.lower()
            return {
                "is_correct": ok,
                "is_almost_correct": False,
                "similarity_percent": 100.0 if ok else 0.0,
                "typo_details": [],
            }
        return adaptive_levenshtein_evaluate(raw_user, raw_correct)

    if q_type in ("translation", "spelling", "writing"):
        return adaptive_levenshtein_evaluate(raw_user, raw_correct)

    ok = raw_user.lower() == raw_correct.lower()
    return {
        "is_correct": ok,
        "is_almost_correct": False,
        "similarity_percent": 100.0 if ok else 0.0,
        "typo_details": [],
    }


def update_daily_streak(user: models.User, db: Session) -> dict:
    """Расчет и обновление непрерывной ударной серии (Daily Streak)."""
    today = datetime.now(timezone.utc).date()
    today_str = today.isoformat()
    streak_increased = False

    if not user.last_active_date:
        user.streak_days = max(1, user.streak_days or 1)
        user.last_active_date = today_str
        streak_increased = True
    else:
        try:
            last_date = datetime.strptime(user.last_active_date, "%Y-%m-%d").date()
            delta = (today - last_date).days
            if delta == 0:
                if user.streak_days == 0:
                    user.streak_days = 1
            elif delta == 1:
                user.streak_days += 1
                user.last_active_date = today_str
                streak_increased = True
            elif delta > 1:
                user.streak_days = 1
                user.last_active_date = today_str
                streak_increased = True
        except Exception:
            user.streak_days = 1
            user.last_active_date = today_str
            streak_increased = True

    return {"streak_days": user.streak_days, "streak_increased": streak_increased}


def check_achievements_engine(user: models.User, errors_count: int, db: Session) -> List[str]:
    """Движок достижений (Achievement Engine)."""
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

    completed_count = db.query(models.Progress).filter(
        models.Progress.user_id == user.id,
        models.Progress.is_completed == True,
    ).count()
    if completed_count >= 1:
        unlock_if_not_present("first_step")
    if user.streak_days >= 3:
        unlock_if_not_present("perfect_streak")
    if errors_count == 0:
        unlock_if_not_present("sniper")
    if user.xp >= 100:
        unlock_if_not_present("erudite_100")

    return awarded


# ======================================================================
# Системные и корневые эндпоинты + PWA статика
# ======================================================================

@app.get("/app", summary="Офлайн HTML-версия платформы", response_class=HTMLResponse)
def serve_web_app():
    app_html = os.path.join(ROOT_DIR, "app.html")
    if os.path.exists(app_html):
        return FileResponse(app_html)
    return HTMLResponse("<h1>Приложение не найдено</h1>", status_code=404)


@app.get("/vue.global.prod.js", summary="Офлайн библиотека Vue 3")
def serve_vue_bundle():
    vue_file = os.path.join(ROOT_DIR, "vue.global.prod.js")
    if os.path.exists(vue_file):
        return FileResponse(vue_file, media_type="application/javascript")
    return HTMLResponse("Not Found", status_code=404)


@app.get("/", summary="Корневой статус API или SPA")
def root(request: Request):
    accept = request.headers.get("accept", "")
    dist_index = os.path.join(FRONTEND_DIST_DIR, "index.html")
    if "text/html" in accept and os.path.exists(dist_index):
        return FileResponse(dist_index)
    return {
        "status": "ok",
        "message": "English Learning Platform API (EngTruck A1-C2) is running",
        "web_app_url": "/app",
        "docs_url": "/docs",
    }


@app.get("/api/health", summary="Проверка доступности сервиса (Health Check)")
def health_check():
    return {
        "status": "healthy",
        "service": "english-platform-backend",
        "database": "connected",
        "security": "jwt_bcrypt_active",
        "levels": VALID_LEVELS,
        "version": "2.0.0",
    }


# ======================================================================
# Авторизация и JWT
# ======================================================================

@app.post("/api/auth/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    clean_email = payload.email.strip().lower()
    existing = db.query(models.User).filter(func.lower(models.User.email) == clean_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким email уже зарегистрирован",
        )

    user_role = payload.role if payload.role in ["student", "teacher"] else "student"
    hashed_password = get_password_hash(payload.password)
    display_name = (payload.username or "").strip() or clean_email.split("@")[0]

    user = models.User(
        email=clean_email,
        username=display_name,
        password_hash=hashed_password,
        role=user_role,
        xp=0,
        lives=5,
        streak_days=0,
        last_active_date=datetime.now(timezone.utc).date().isoformat(),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(data={"sub": user.email, "role": user.role})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user.to_dict(),
    }


@app.post("/api/auth/login", response_model=TokenResponse)
def login_user(payload: UserLoginRequest, db: Session = Depends(get_db)):
    clean_email = payload.email.strip().lower()
    user = db.query(models.User).filter(func.lower(models.User.email) == clean_email).first()

    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.email, "role": user.role})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user.to_dict(),
    }


@app.get("/api/auth/me")
def get_current_user_info(current_user: models.User = Depends(get_current_user)):
    return {
        "status": "authenticated",
        "message": f"Доступ разрешен для {current_user.email}",
        "user": current_user.to_dict(),
    }


# ======================================================================
# Объявления таверны (Баннер дня)
# ======================================================================

@app.get("/api/announcements/active")
def get_active_announcement(db: Session = Depends(get_db)):
    ann = (
        db.query(models.Announcement)
        .filter(models.Announcement.is_active == True)
        .order_by(models.Announcement.id.desc())
        .first()
    )
    return ann.to_dict() if ann else None


# ======================================================================
# Каталог и Дерево уроков (A1–C2)
# ======================================================================

@app.get("/api/levels/summary", summary="Динамическая сводка уроков и прогресса по уровням A1–C2")
def get_levels_summary(
    user_id: Optional[int] = Query(None),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    published_lessons = (
        db.query(models.Lesson)
        .filter(models.Lesson.is_published == True)
        .order_by(models.Lesson.level, models.Lesson.order_index, models.Lesson.id)
        .all()
    )
    target_user = resolve_user(db, user_id, current_user)
    completed_ids = set()
    if target_user:
        completed_rows = (
            db.query(models.Progress.lesson_id)
            .filter(models.Progress.user_id == target_user.id, models.Progress.is_completed == True)
            .all()
        )
        completed_ids = {row[0] for row in completed_rows}

    summary = []
    for code in VALID_LEVELS:
        lvl_lessons = [l for l in published_lessons if (l.level or "").upper() == code]
        total_cnt = len(lvl_lessons)
        comp_cnt = sum(1 for l in lvl_lessons if l.id in completed_ids)
        pct = min(100, round((comp_cnt / total_cnt) * 100)) if total_cnt else 0
        xp_sum = sum(int(l.xp_reward or 100) for l in lvl_lessons)
        summary.append({
            "code": code,
            "total_lessons": total_cnt,
            "completed_lessons": comp_cnt,
            "progress_percent": pct,
            "total_xp": xp_sum,
        })
    return summary


@app.get("/api/lessons/tree", response_model=List[LessonTreeItem])
def get_lessons_tree(
    level: Optional[str] = Query(None, description="Фильтр по уровню: A1–C2"),
    user_id: Optional[int] = Query(None),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(models.Lesson).filter(models.Lesson.is_published == True)
    if level and level.strip().upper() in VALID_LEVELS:
        query = query.filter(models.Lesson.level == level.strip().upper())
    lessons = query.order_by(models.Lesson.level, models.Lesson.order_index, models.Lesson.id).all()

    target_user = resolve_user(db, user_id, current_user)
    target_user_id = target_user.id if target_user else None

    return compute_lesson_tree(lessons, target_user_id, db)


@app.get("/api/lessons/{lesson_id}/study", response_model=LessonStudyResponse)
def get_lesson_for_study(
    lesson_id: int,
    preview: bool = Query(False, description="Режим предпросмотра для преподавателя"),
    user_id: Optional[int] = Query(None),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Урок не найден")

    if preview:
        if not current_user or current_user.role not in ("teacher", "admin"):
            raise HTTPException(status_code=403, detail="Предпросмотр доступен только преподавателям")
    else:
        if not lesson.is_published:
            raise HTTPException(status_code=403, detail="Этот урок находится в черновике")

        all_lessons = (
            db.query(models.Lesson)
            .filter(models.Lesson.level == lesson.level, models.Lesson.is_published == True)
            .order_by(models.Lesson.order_index, models.Lesson.id)
            .all()
        )
        target_user = resolve_user(db, user_id, current_user)
        target_user_id = target_user.id if target_user else None
        tree = compute_lesson_tree(all_lessons, target_user_id, db)
        current_item = next((item for item in tree if item["id"] == lesson_id), None)
        if current_item and current_item["status"] == "locked":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Урок заблокирован. Сначала завершите предыдущую тему курса!",
            )

    ordered_questions = sorted(
        lesson.questions,
        key=lambda item: (item.order_index or 1, item.difficulty or 1, item.id),
    )

    safe_questions = []
    for q in ordered_questions:
        try:
            opts = json.loads(q.options_json)
        except Exception:
            opts = q.options_json

        # Скрываем текст транскрипции (audio_script) от клиента до проверки ответа
        if isinstance(opts, dict) and "audio_script" in opts and not preview:
            opts = {k: v for k, v in opts.items() if k != "audio_script"}

        safe_questions.append({
            "id": q.id,
            "lesson_id": q.lesson_id,
            "question_type": q.question_type,
            "prompt": q.prompt,
            "options": opts,
            "difficulty": q.difficulty or 1,
            "order_index": q.order_index or 1,
            "audio_url": q.audio_url or "",
        })

    parsed_content = None
    if lesson.content_data:
        try:
            parsed_content = json.loads(lesson.content_data)
        except Exception:
            parsed_content = lesson.content_data

    return {
        "id": lesson.id,
        "title": lesson.title,
        "description": lesson.description or "",
        "theory_text": lesson.theory_text or "",
        "level": lesson.level,
        "order_index": lesson.order_index,
        "node_type": lesson.node_type or "lesson",
        "xp_reward": lesson.xp_reward or 100,
        "is_published": lesson.is_published,
        "content_data": parsed_content,
        "questions": safe_questions,
    }


# ======================================================================
# Интерактивные валидаторы ответов + Статистика вопросов
# ======================================================================

@app.post("/api/lessons/{lesson_id}/check-answer", response_model=CheckAnswerResponse)
def check_lesson_answer(
    lesson_id: int,
    payload: CheckAnswerRequest,
    user_id: Optional[int] = Query(None),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    question = db.query(models.Question).filter(
        models.Question.id == payload.question_id,
        models.Question.lesson_id == lesson_id,
    ).first()
    if not question:
        raise HTTPException(status_code=404, detail="Вопрос не найден в данном уроке")

    is_preview = payload.preview and current_user and current_user.role in ("teacher", "admin")
    student = resolve_user(db, user_id, current_user)
    eval_res = evaluate_question_answer(question, payload.user_answer)

    is_correct = eval_res["is_correct"]
    is_almost = eval_res["is_almost_correct"]
    similarity = eval_res["similarity_percent"]
    typo_details = eval_res["typo_details"]
    explanation = question.explanation or ""

    earned_xp = compute_question_xp(question, is_almost=is_almost) if is_correct else 0

    if not is_preview:
        question.times_answered = (question.times_answered or 0) + 1
        if not is_correct:
            question.times_wrong = (question.times_wrong or 0) + 1

        if student:
            if is_correct:
                student.xp += earned_xp
            else:
                student.lives = max(0, student.lives - 1)
                prog = db.query(models.Progress).filter_by(user_id=student.id, lesson_id=lesson_id).first()
                if not prog:
                    prog = models.Progress(
                        user_id=student.id,
                        lesson_id=lesson_id,
                        errors_count=1,
                        earned_xp=0,
                        is_completed=False,
                    )
                    db.add(prog)
                else:
                    prog.errors_count += 1
        db.commit()
        if student:
            db.refresh(student)

    if is_almost:
        message = f"Почти верно ({similarity:.0f}% совпадения)! Обратите внимание на точную запись: «{question.correct_answer}» (+{earned_xp} XP)"
    elif is_correct:
        message = f"Верно! Отличный результат (+{earned_xp} XP)"
    else:
        message = f"Неверно. Правильный ответ: «{question.correct_answer}»" + (" (Предпросмотр)" if is_preview else " (-1 жизнь)")

    lives_remaining = student.lives if student else 5

    return {
        "is_correct": is_correct,
        "is_almost_correct": is_almost,
        "similarity_percent": similarity,
        "typo_details": typo_details,
        "earned_xp": earned_xp,
        "lives_left": lives_remaining,
        "correct_answer": question.correct_answer,
        "explanation": explanation,
        "difficulty": question.difficulty or 1,
        "message": message,
    }


@app.post("/api/questions/{question_id}/check-audio", response_model=CheckAudioResponse)
def check_audio_question(
    question_id: int,
    payload: CheckAudioRequest,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    """
    Умная проверка заданий аудирования (Listening):
    - Нормализация текста и раскрытие сокращений (don't = do not, i'm = i am и др.).
    - Адаптивный процент схожести Левенштейна:
      * 100% -> Верно (полный XP)
      * 85%–99.9% -> «Почти верно» (жизнь не снимается, возвращаются typo_details)
      * < 85% -> Неверно (-1 жизнь)
    - Режим comprehension (выбор варианта ответа по прослушанному) проверяется точно.
    """
    question = db.query(models.Question).filter(models.Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Вопрос не найден")

    is_preview = payload.preview and current_user and current_user.role in ("teacher", "admin")
    student = resolve_user(db, None, current_user)

    eval_res = evaluate_question_answer(question, payload.user_answer)
    is_correct = eval_res["is_correct"]
    is_almost = eval_res["is_almost_correct"]
    similarity = eval_res["similarity_percent"]
    typo_details = eval_res["typo_details"]
    dist = eval_res.get("levenshtein_distance", 0 if is_correct else 1)

    earned_xp = compute_question_xp(question, is_almost=is_almost) if is_correct else 0

    if not is_preview:
        question.times_answered = (question.times_answered or 0) + 1
        if not is_correct:
            question.times_wrong = (question.times_wrong or 0) + 1

        if student:
            if is_correct:
                student.xp += earned_xp
            else:
                student.lives = max(0, student.lives - 1)
        db.commit()
        if student:
            db.refresh(student)

    if is_almost:
        message = f"Почти верно ({similarity:.0f}% точности)! Жизнь сохранена. Эталон: «{question.correct_answer}»"
    elif is_correct:
        message = f"Идеально! Аудиозапись распознана безупречно (+{earned_xp} XP)!"
    else:
        message = (
            f"Неверно (точность {similarity:.0f}%). Эталон: «{question.correct_answer}»"
            + (" (Предпросмотр)" if is_preview else " (-1 жизнь)")
        )

    lives_remaining = student.lives if student else 5

    return {
        "is_correct": is_correct,
        "is_almost_correct": is_almost,
        "levenshtein_distance": dist,
        "similarity_percent": similarity,
        "typo_details": typo_details,
        "earned_xp": earned_xp,
        "lives_left": lives_remaining,
        "correct_answer": question.correct_answer,
        "explanation": question.explanation or "",
        "message": message,
    }


# ======================================================================
# Геймификация: Жизни, Tic-Tac-Toe, Босс-файты, Завершение урока
# ======================================================================

@app.post("/api/user/lives/refill", response_model=RefillLivesResponse)
def refill_lives(
    payload: RefillLivesRequest,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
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
            "message": "Запас жизней уже полный (5/5 жизней)",
        }

    if payload.action == "xp_purchase":
        if user.xp < 50:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Недостаточно очков опыта. Требуется 50 XP, ваш баланс: {user.xp} XP",
            )
        user.xp -= 50
        user.lives = min(5, user.lives + 1)
        db.commit()
        db.refresh(user)
        message = f"Куплена 1 жизнь за 50 XP. Баланс: {user.xp} XP"
    elif payload.action in ["tictactoe_win", "game_win"]:
        user.lives = min(5, user.lives + 1)
        db.commit()
        db.refresh(user)
        message = "Победа в крестики-нолики! Восстановлено +1 сердечко"
    elif payload.action == "timer":
        user.lives = min(5, user.lives + 1)
        db.commit()
        db.refresh(user)
        message = "Жизнь восстановлена по автопополнению (+1 жизнь)"
    else:
        raise HTTPException(status_code=400, detail=f"Недопустимое действие '{payload.action}'")

    return {
        "status": "success",
        "action": payload.action,
        "lives": user.lives,
        "xp": user.xp,
        "message": message,
    }


@app.post("/api/user/buy-life", response_model=BuyLifeResponse)
def buy_life(
    payload: Optional[BuyLifeRequest] = None,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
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
            "message": "Пул жизней полон (5/5). Покупка не требуется.",
        }

    if user.xp < 50:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Недостаточно очков опыта для покупки жизни. Требуется: 50 XP, баланс: {user.xp} XP.",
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
        "message": f"Приобретена 1 жизнь за 50 XP! Баланс: {user.lives}/5 жизней, {user.xp} XP.",
    }


@app.post("/api/tictactoe/win", response_model=TicTacToeWinResponse)
@app.post("/api/tictactoe/reward", response_model=TicTacToeWinResponse)
@app.post("/api/game/tictactoe-win", response_model=TicTacToeWinResponse)
def claim_tictactoe_win(
    payload: TicTacToeWinRequest,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    user = resolve_user(db, payload.user_id, current_user)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if not payload.is_win:
        return {
            "status": "no_reward",
            "is_win": False,
            "lives": user.lives,
            "max_lives": 5,
            "message": "Победа не зафиксирована. Сердечко не начислено.",
        }

    if user.lives >= 5:
        return {
            "status": "already_full",
            "is_win": True,
            "lives": user.lives,
            "max_lives": 5,
            "message": "Запас жизней уже максимален (5/5 сердечек).",
        }

    user.lives = min(5, user.lives + 1)
    db.commit()
    db.refresh(user)
    return {
        "status": "success",
        "is_win": True,
        "lives": user.lives,
        "max_lives": 5,
        "message": "🎉 Победа в «Крестики-нолики»! Восстановлено +1 ❤️ сердечко.",
    }


@app.get("/api/boss/info", response_model=BossInfoResponse)
def get_boss_info_by_level(
    level: str = Query("A1"),
    boss_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    target = None
    if boss_id:
        target = db.query(models.Lesson).filter(models.Lesson.id == boss_id).first()
    if not target:
        target = (
            db.query(models.Lesson)
            .filter(models.Lesson.level == level.strip().upper(), models.Lesson.node_type == "boss_node")
            .first()
        )
    if not target:
        raise HTTPException(status_code=404, detail=f"Босс для уровня {level} не найден")

    boss_raw = {}
    if target.content_data:
        try:
            boss_raw = json.loads(target.content_data)
        except Exception:
            pass

    safe_rounds = [
        {
            "round": r.get("round", 1),
            "type": r.get("type", "choice"),
            "prompt": r.get("prompt", ""),
            "target_word": r.get("target_word", ""),
            "options": r.get("options", []),
            "time_limit": float(r.get("time_limit", 5.5)),
        }
        for r in boss_raw.get("rounds", [])
    ]

    return {
        "boss_id": target.id,
        "level": target.level,
        "boss_name": boss_raw.get("boss_name", "Dark Sovereign"),
        "boss_title": boss_raw.get("boss_title", "Повелитель теней"),
        "boss_emoji": boss_raw.get("boss_emoji", "👹"),
        "hp_max": 3,
        "rounds": safe_rounds,
    }


@app.get("/api/boss/{boss_id}", response_model=BossInfoResponse)
def get_boss_info_by_id(boss_id: int, db: Session = Depends(get_db)):
    return get_boss_info_by_level(level="A1", boss_id=boss_id, db=db)


@app.post("/api/boss/check", response_model=BossCheckResponse)
@app.post("/api/boss/check-answer", response_model=BossCheckResponse)
@app.post("/api/boss/fight", response_model=BossCheckResponse)
@app.post("/api/lessons/{lesson_id}/boss-check", response_model=BossCheckResponse)
def check_boss_round(
    payload: BossCheckRequest,
    lesson_id: Optional[int] = None,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    student = resolve_user(db, payload.user_id, current_user)
    if not student:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    target_id = lesson_id or payload.boss_id
    boss_node = None
    if target_id:
        boss_node = db.query(models.Lesson).filter(models.Lesson.id == target_id).first()
    elif payload.level:
        boss_node = (
            db.query(models.Lesson)
            .filter(models.Lesson.level == payload.level.strip().upper(), models.Lesson.node_type == "boss_node")
            .first()
        )

    boss_cfg = {}
    if boss_node and boss_node.content_data:
        try:
            boss_cfg = json.loads(boss_node.content_data)
        except Exception:
            pass

    rounds_cfg = boss_cfg.get("rounds", [])

    if payload.rounds and len(payload.rounds) > 0:
        total_time = 0.0
        for att in payload.rounds:
            r_idx = att.round_index
            target_r = next((r for r in rounds_cfg if r.get("round") == r_idx), None)
            if not target_r:
                continue
            r_limit = float(target_r.get("time_limit", 5.5))
            is_timeout = att.time_spent > (r_limit + 0.35)
            exp_ans = target_r.get("correct_answer", "").strip().lower()
            is_ans_ok = att.user_answer.strip().lower() == exp_ans
            total_time += att.time_spent
            if is_timeout or not is_ans_ok:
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
                    "message": f"💀 Раунд {r_idx} провален: {reason}. -1 ❤️!",
                }

        earned_xp = boss_node.xp_reward if boss_node else 150
        student.xp += earned_xp
        if boss_node:
            prog = db.query(models.Progress).filter_by(user_id=student.id, lesson_id=boss_node.id).first()
            if not prog:
                prog = models.Progress(
                    user_id=student.id,
                    lesson_id=boss_node.id,
                    earned_xp=earned_xp,
                    is_completed=True,
                    errors_count=0,
                    completed_at=datetime.now(timezone.utc).isoformat(),
                )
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
            "time_limit": 5.5,
            "time_limit_exceeded": False,
            "earned_xp": earned_xp,
            "correct_answer": None,
            "message": f"🏆 БОСС ПОВЕРЖЕН! Начислено +{earned_xp} XP!",
        }

    curr_round_idx = payload.round_index or 1
    target_round = next((r for r in rounds_cfg if r.get("round") == curr_round_idx), None)
    if not target_round:
        expected_ans = "goes"
        r_time_limit = 6.0
    else:
        expected_ans = target_round.get("correct_answer", "")
        r_time_limit = float(target_round.get("time_limit", 6.0))

    user_ans = (payload.user_answer or "").strip()
    user_time = float(payload.time_spent or 0.0)
    time_limit_exceeded = user_time > (r_time_limit + 0.35)
    is_correct = normalize_english_text(user_ans) == normalize_english_text(expected_ans)
    is_round_ok = is_correct and not time_limit_exceeded

    if is_round_ok:
        boss_hp_left = max(0, 3 - curr_round_idx)
        is_victory = curr_round_idx >= 3
        earned_xp = (boss_node.xp_reward if boss_node else 150) if is_victory else 25
        student.xp += earned_xp

        if is_victory and boss_node:
            prog = db.query(models.Progress).filter_by(user_id=student.id, lesson_id=boss_node.id).first()
            if not prog:
                prog = models.Progress(
                    user_id=student.id,
                    lesson_id=boss_node.id,
                    earned_xp=earned_xp,
                    is_completed=True,
                    errors_count=0,
                    completed_at=datetime.now(timezone.utc).isoformat(),
                )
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
        msg = (
            f"🏆 БОСС ПОВЕРЖЕН за {user_time:.1f} сек! (+{earned_xp} XP)"
            if is_victory
            else f"⚔️ Раунд {curr_round_idx}/3 успешен! (-1 HP босса)"
        )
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
            "message": msg,
        }

    student.lives = max(0, student.lives - 1)
    db.commit()
    db.refresh(student)
    boss_hp_left = max(1, 4 - curr_round_idx)
    msg = (
        f"💀 Время вышло ({user_time:.1f}с > {r_time_limit:.1f}с)! -1 ❤️!"
        if time_limit_exceeded
        else f"💀 Промах! Правильный ответ: «{expected_ans}». -1 ❤️!"
    )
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
        "message": msg,
    }


@app.post("/api/lessons/{lesson_id}/complete", response_model=CompleteLessonResponse)
def complete_lesson(
    lesson_id: int,
    payload: CompleteLessonRequest,
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Урок не найден")

    user = resolve_user(db, payload.user_id, current_user)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    is_preview = payload.preview and current_user and current_user.role in ("teacher", "admin")
    base_xp = lesson.xp_reward or 100
    penalty = payload.errors_count * 10
    calculated_xp = max(20, base_xp - penalty)

    if is_preview:
        return {
            "status": "preview",
            "lesson_id": lesson_id,
            "earned_xp": calculated_xp,
            "total_xp": user.xp,
            "is_repeated": False,
            "streak_days": user.streak_days,
            "new_achievements": [],
            "message": f"Предпросмотр завершён: начислено было бы +{calculated_xp} XP (статистика не изменена).",
        }

    progress = db.query(models.Progress).filter_by(user_id=user.id, lesson_id=lesson_id).first()
    is_repeated = False
    now_iso = datetime.now(timezone.utc).isoformat()

    if progress and progress.is_completed:
        is_repeated = True
        earned_xp = max(10, int(calculated_xp * 0.5))
        progress.earned_xp += earned_xp
        progress.errors_count = payload.errors_count
        progress.completed_at = now_iso
        message = f"Урок пройден повторно. Антифарминг множитель 0.5x: +{earned_xp} XP"
    else:
        earned_xp = calculated_xp
        if not progress:
            progress = models.Progress(
                user_id=user.id,
                lesson_id=lesson_id,
                errors_count=payload.errors_count,
                earned_xp=earned_xp,
                is_completed=True,
                completed_at=now_iso,
            )
            db.add(progress)
        else:
            progress.is_completed = True
            progress.errors_count = payload.errors_count
            progress.earned_xp += earned_xp
            progress.completed_at = now_iso
        message = f"Урок успешно завершен! Начислено +{earned_xp} XP"

    user.xp += earned_xp
    db.flush()

    update_daily_streak(user, db)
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
        "message": message,
    }


# ======================================================================
# Личный словарь (Dictionary / Vocabulary)
# ======================================================================

@app.get("/api/dictionary", response_model=List[DictionaryWordResponse])
@app.get("/api/vocabulary", response_model=List[DictionaryWordResponse])
def get_dictionary(
    search: Optional[str] = Query(None),
    user_id: Optional[int] = Query(None),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    user = resolve_user(db, user_id, current_user)
    if not user:
        return []
    query = db.query(models.DictionaryWord).filter(models.DictionaryWord.user_id == user.id)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            (models.DictionaryWord.word.ilike(pattern))
            | (models.DictionaryWord.translation.ilike(pattern))
        )
    words = query.order_by(models.DictionaryWord.id.desc()).all()
    return [w.to_dict() for w in words]


@app.post("/api/dictionary", response_model=DictionaryWordResponse, status_code=status.HTTP_201_CREATED)
@app.post("/api/vocabulary", response_model=DictionaryWordResponse, status_code=status.HTTP_201_CREATED)
def add_dictionary_word(
    payload: DictionaryWordCreate,
    user_id: Optional[int] = Query(None),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    user = resolve_user(db, user_id, current_user)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    clean_word = payload.word.strip()
    existing = db.query(models.DictionaryWord).filter(
        models.DictionaryWord.user_id == user.id,
        func.lower(models.DictionaryWord.word) == clean_word.lower(),
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Слово «{clean_word}» уже есть в вашем личном словаре",
        )

    new_word = models.DictionaryWord(
        user_id=user.id,
        word=clean_word,
        translation=payload.translation.strip(),
        context_sentence=payload.context_sentence.strip() if payload.context_sentence else None,
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )
    db.add(new_word)
    db.commit()
    db.refresh(new_word)
    return new_word.to_dict()


@app.delete("/api/dictionary/{word_id}")
@app.delete("/api/vocabulary/{word_id}")
def delete_dictionary_word(
    word_id: int,
    user_id: Optional[int] = Query(None),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    user = resolve_user(db, user_id, current_user)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    word = db.query(models.DictionaryWord).filter(
        models.DictionaryWord.id == word_id,
        models.DictionaryWord.user_id == user.id,
    ).first()
    if not word:
        raise HTTPException(status_code=404, detail="Слово не найдено в словаре")

    db.delete(word)
    db.commit()
    return {"status": "deleted", "id": word_id, "message": f"Слово «{word.word}» удалено"}


# ======================================================================
# СТУДИЯ ПРЕПОДАВАТЕЛЯ (RBAC Teacher / Admin) — ШАГ 5
# ======================================================================

@app.get("/api/teacher/lessons", summary="Список всех уроков A1–C2 (включая черновики)")
def teacher_list_lessons(
    level: Optional[str] = Query(None),
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    query = db.query(models.Lesson)
    if level and level.strip().upper() in VALID_LEVELS:
        query = query.filter(models.Lesson.level == level.strip().upper())
    lessons = query.order_by(models.Lesson.level, models.Lesson.order_index, models.Lesson.id).all()
    res = []
    for l in lessons:
        d = l.to_dict()
        ordered_q = sorted(l.questions, key=lambda x: (x.order_index or 1, x.id))
        d["questions"] = [q.to_dict(include_answer=True) for q in ordered_q]
        res.append(d)
    return res


@app.post("/api/teacher/lessons", status_code=status.HTTP_201_CREATED, summary="Создание урока преподавателем")
def create_lesson_draft(
    payload: LessonDraftCreateDTO,
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    level_upper = payload.level.strip().upper()
    if level_upper not in VALID_LEVELS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Недопустимый уровень '{payload.level}'. Допустимо: {', '.join(VALID_LEVELS)}",
        )

    order_idx = payload.order_index
    if not order_idx:
        max_order = db.query(func.max(models.Lesson.order_index)).filter(models.Lesson.level == level_upper).scalar()
        order_idx = (max_order or 0) + 1

    theory = payload.theory_text if payload.theory_text else (payload.theory or "")
    xp_rew = payload.xp_reward or (100 + VALID_LEVELS.index(level_upper) * 30)

    new_lesson = models.Lesson(
        level=level_upper,
        title=payload.title.strip(),
        description=(payload.description or "").strip(),
        theory_text=theory,
        order_index=order_idx,
        is_published=bool(payload.is_published),
        node_type="lesson",
        xp_reward=xp_rew,
    )
    db.add(new_lesson)
    db.flush()

    for idx, q in enumerate(payload.questions or [], start=1):
        opts_val = q.options
        if isinstance(opts_val, dict) and q.audio_url and not opts_val.get("audio_url"):
            opts_val["audio_url"] = q.audio_url
        opts_json = json.dumps(opts_val, ensure_ascii=False) if not isinstance(opts_val, str) else opts_val
        new_q = models.Question(
            lesson_id=new_lesson.id,
            question_type=q.question_type.lower(),
            prompt=q.prompt,
            options_json=opts_json,
            correct_answer=q.correct_answer,
            difficulty=q.difficulty or 1,
            order_index=q.order_index or idx,
            explanation=q.explanation or "",
            audio_url=q.audio_url or (opts_val.get("audio_url", "") if isinstance(opts_val, dict) else ""),
        )
        db.add(new_q)

    db.commit()
    db.refresh(new_lesson)

    res = new_lesson.to_dict()
    res["questions"] = [q.to_dict(include_answer=True) for q in new_lesson.questions]
    res["status"] = "published" if new_lesson.is_published else "draft"
    res["message"] = f"Урок «{new_lesson.title}» ({level_upper}) успешно сохранён"
    return res


@app.put("/api/teacher/lessons/{lesson_id}", summary="Полное ручное редактирование урока и вопросов")
def update_lesson(
    lesson_id: int,
    payload: LessonUpdateDTO,
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Урок не найден")

    if payload.level is not None:
        lvl = payload.level.strip().upper()
        if lvl not in VALID_LEVELS:
            raise HTTPException(status_code=400, detail=f"Недопустимый уровень: {lvl}")
        lesson.level = lvl
    if payload.title is not None:
        lesson.title = payload.title.strip()
    if payload.description is not None:
        lesson.description = payload.description.strip()
    if payload.theory_text is not None:
        lesson.theory_text = payload.theory_text
    if payload.order_index is not None:
        lesson.order_index = payload.order_index
    if payload.is_published is not None:
        lesson.is_published = payload.is_published
    if payload.xp_reward is not None:
        lesson.xp_reward = payload.xp_reward

    if payload.questions is not None:
        existing_map = {q.id: q for q in lesson.questions}
        keep_ids = set()

        for idx, q_dto in enumerate(payload.questions, start=1):
            opts_val = q_dto.options
            if isinstance(opts_val, dict) and q_dto.audio_url and not opts_val.get("audio_url"):
                opts_val["audio_url"] = q_dto.audio_url
            opts_json = json.dumps(opts_val, ensure_ascii=False) if not isinstance(opts_val, str) else opts_val
            audio_u = q_dto.audio_url or (opts_val.get("audio_url", "") if isinstance(opts_val, dict) else "")

            if q_dto.id and q_dto.id in existing_map:
                q_obj = existing_map[q_dto.id]
                q_obj.question_type = q_dto.question_type.lower()
                q_obj.prompt = q_dto.prompt
                q_obj.options_json = opts_json
                q_obj.correct_answer = q_dto.correct_answer
                q_obj.difficulty = q_dto.difficulty or 1
                q_obj.order_index = q_dto.order_index or idx
                q_obj.explanation = q_dto.explanation or ""
                q_obj.audio_url = audio_u
                keep_ids.add(q_obj.id)
            else:
                new_q = models.Question(
                    lesson_id=lesson.id,
                    question_type=q_dto.question_type.lower(),
                    prompt=q_dto.prompt,
                    options_json=opts_json,
                    correct_answer=q_dto.correct_answer,
                    difficulty=q_dto.difficulty or 1,
                    order_index=q_dto.order_index or idx,
                    explanation=q_dto.explanation or "",
                    audio_url=audio_u,
                )
                db.add(new_q)
                db.flush()
                keep_ids.add(new_q.id)

        for old_id, old_q in existing_map.items():
            if old_id not in keep_ids:
                db.delete(old_q)

    db.commit()
    db.refresh(lesson)

    res = lesson.to_dict()
    ordered_q = sorted(lesson.questions, key=lambda x: (x.order_index or 1, x.id))
    res["questions"] = [q.to_dict(include_answer=True) for q in ordered_q]
    res["message"] = f"Урок «{lesson.title}» успешно обновлён"
    return res


@app.post("/api/teacher/lessons/{lesson_id}/duplicate", status_code=status.HTTP_201_CREATED)
def duplicate_lesson(
    lesson_id: int,
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    src = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not src:
        raise HTTPException(status_code=404, detail="Урок не найден")

    max_order = db.query(func.max(models.Lesson.order_index)).filter(models.Lesson.level == src.level).scalar()
    copy_lesson = models.Lesson(
        level=src.level,
        title=f"{src.title} (копия)",
        description=src.description,
        theory_text=src.theory_text,
        order_index=(max_order or 0) + 1,
        is_published=False,
        node_type=src.node_type,
        content_data=src.content_data,
        xp_reward=src.xp_reward,
    )
    db.add(copy_lesson)
    db.flush()

    for q in sorted(src.questions, key=lambda x: (x.order_index or 1, x.id)):
        db.add(
            models.Question(
                lesson_id=copy_lesson.id,
                question_type=q.question_type,
                prompt=q.prompt,
                options_json=q.options_json,
                correct_answer=q.correct_answer,
                difficulty=q.difficulty,
                order_index=q.order_index,
                explanation=q.explanation,
                audio_url=q.audio_url,
            )
        )

    db.commit()
    db.refresh(copy_lesson)
    res = copy_lesson.to_dict()
    res["questions"] = [q.to_dict(include_answer=True) for q in copy_lesson.questions]
    res["message"] = f"Создана копия урока «{copy_lesson.title}»"
    return res


@app.delete("/api/teacher/lessons/{lesson_id}", summary="Удаление урока")
def delete_lesson(
    lesson_id: int,
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Урок не найден")
    title = lesson.title
    db.delete(lesson)
    db.commit()
    return {"status": "deleted", "id": lesson_id, "message": f"Урок «{title}» удалён"}


@app.post("/api/teacher/upload-audio", summary="Загрузка MP3-аудиофайла преподавателем")
async def upload_audio_file(
    file: UploadFile = File(...),
    teacher: models.User = Depends(get_current_teacher),
):
    if not file.filename or not file.filename.lower().endswith(".mp3"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Недопустимый формат файла. Разрешены только аудиофайлы формата .mp3",
        )

    content = await file.read()
    MAX_SIZE = 10 * 1024 * 1024
    if len(content) > MAX_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Превышен максимальный размер файла. Лимит: 10 МБ",
        )

    safe_name = f"{uuid.uuid4().hex[:8]}_{re.sub(r'[^a-zA-Z0-9_.-]', '_', file.filename)}"
    audio_path = os.path.join(AUDIO_DIR, safe_name)
    with open(audio_path, "wb") as f:
        f.write(content)

    return {
        "status": "success",
        "filename": safe_name,
        "url": f"/static/audio/{safe_name}",
        "size_bytes": len(content),
        "message": "Аудиофайл успешно загружен и готов к воспроизведению",
    }


@app.post("/api/teacher/generate-tts", summary="Генерация MP3-озвучки через edge-tts")
async def generate_tts_audio(
    payload: GenerateTTSRequest,
    teacher: models.User = Depends(get_current_teacher),
):
    import edge_tts

    voice = payload.voice if payload.voice in ALLOWED_TTS_VOICES else ALLOWED_TTS_VOICES[0]
    filename = f"tts_{uuid.uuid4().hex[:10]}.mp3"
    out_path = os.path.join(AUDIO_DIR, filename)

    try:
        communicate = edge_tts.Communicate(text=payload.text.strip(), voice=voice)
        await communicate.save(out_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ошибка синтеза речи TTS: {exc}")

    size_bytes = os.path.getsize(out_path) if os.path.exists(out_path) else 0
    return {
        "status": "success",
        "filename": filename,
        "voice": voice,
        "url": f"/static/audio/{filename}",
        "size_bytes": size_bytes,
        "message": f"Озвучка ({voice}) успешно сгенерирована",
    }


@app.get("/api/teacher/analytics", summary="Аналитика успеваемости и проблемные вопросы")
def get_teacher_analytics(
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    students = db.query(models.User).filter(models.User.role == "student").all()
    total_students = len(students)
    cutoff = (datetime.now(timezone.utc).date() - timedelta(days=7)).isoformat()
    active_7d = sum(1 for s in students if s.last_active_date and s.last_active_date >= cutoff)
    avg_xp = round(sum(s.xp for s in students) / total_students, 1) if total_students else 0.0

    all_lessons = db.query(models.Lesson).all()
    published_lessons = sum(1 for l in all_lessons if l.is_published)

    level_stats = []
    for lvl in VALID_LEVELS:
        lvl_lessons = [l for l in all_lessons if l.level == lvl and l.node_type == "lesson"]
        lvl_ids = [l.id for l in lvl_lessons]
        completions = (
            db.query(models.Progress)
            .filter(models.Progress.lesson_id.in_(lvl_ids), models.Progress.is_completed == True)
            .count()
            if lvl_ids
            else 0
        )
        lvl_questions = (
            db.query(models.Question).filter(models.Question.lesson_id.in_(lvl_ids)).all()
            if lvl_ids
            else []
        )
        total_ans = sum(q.times_answered or 0 for q in lvl_questions)
        total_wrong = sum(q.times_wrong or 0 for q in lvl_questions)
        accuracy = round(((total_ans - total_wrong) / total_ans) * 100.0, 1) if total_ans > 0 else 100.0
        level_stats.append({
            "level": lvl,
            "lessons_count": len(lvl_lessons),
            "published_count": sum(1 for l in lvl_lessons if l.is_published),
            "completions": completions,
            "accuracy_percent": accuracy,
            "attempts": total_ans,
        })

    # Топ самых сложных вопросов (где больше всего ошибок)
    all_questions = db.query(models.Question).join(models.Lesson).all()
    scored_questions = []
    for q in all_questions:
        ans = q.times_answered or 0
        wrong = q.times_wrong or 0
        err_rate = round((wrong / ans) * 100.0, 1) if ans > 0 else 0.0
        scored_questions.append({
            "question_id": q.id,
            "lesson_id": q.lesson_id,
            "lesson_title": q.lesson.title if q.lesson else "",
            "level": q.lesson.level if q.lesson else "A1",
            "question_type": q.question_type,
            "prompt": q.prompt,
            "difficulty": q.difficulty or 1,
            "times_answered": ans,
            "times_wrong": wrong,
            "error_rate": err_rate,
        })

    hardest_questions = sorted(
        scored_questions,
        key=lambda item: (item["times_wrong"], item["error_rate"], item["difficulty"]),
        reverse=True,
    )[:10]

    return {
        "total_students": total_students,
        "active_last_7_days": active_7d,
        "average_xp": avg_xp,
        "total_lessons": len(all_lessons),
        "published_lessons": published_lessons,
        "level_stats": level_stats,
        "hardest_questions": hardest_questions,
    }


@app.get("/api/teacher/students", summary="Список студентов с поиском, сортировкой и прогрессом")
def get_teacher_students(
    search: Optional[str] = Query(None),
    sort_by: str = Query("xp", description="xp | streak_days | completed_count"),
    order: str = Query("desc", description="asc | desc"),
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    query = db.query(models.User).filter(models.User.role == "student")
    if search:
        pat = f"%{search.strip()}%"
        query = query.filter(
            (models.User.email.ilike(pat)) | (models.User.username.ilike(pat))
        )
    students = query.all()

    lessons = db.query(models.Lesson).filter(models.Lesson.is_published == True).all()
    lesson_level_map = {l.id: l.level for l in lessons}
    level_totals = {lvl: sum(1 for l in lessons if l.level == lvl) for lvl in VALID_LEVELS}

    result = []
    for s in students:
        completed_progs = [p for p in s.progresses if p.is_completed]
        lvl_progress = {}
        for lvl in VALID_LEVELS:
            comp = sum(1 for p in completed_progs if lesson_level_map.get(p.lesson_id) == lvl)
            lvl_progress[lvl] = {"completed": comp, "total": level_totals[lvl]}

        result.append({
            **s.to_dict(),
            "completed_lessons_count": len(completed_progs),
            "level_progress": lvl_progress,
        })

    reverse = order.lower() != "asc"
    if sort_by == "streak_days":
        result.sort(key=lambda x: x["streak_days"], reverse=reverse)
    elif sort_by == "completed_count":
        result.sort(key=lambda x: x["completed_lessons_count"], reverse=reverse)
    else:
        result.sort(key=lambda x: x["xp"], reverse=reverse)

    return result


@app.post("/api/teacher/students/{student_id}/reward", summary="Начислить бонусный XP или восстановить жизни ученику")
def reward_student(
    student_id: int,
    payload: StudentRewardRequest,
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    student = db.query(models.User).filter(models.User.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Ученик не найден")

    if payload.bonus_xp > 0:
        student.xp += payload.bonus_xp
    if payload.restore_lives:
        student.lives = 5
    elif payload.set_lives is not None:
        student.lives = payload.set_lives

    db.commit()
    db.refresh(student)
    return {
        "status": "success",
        "student": student.to_dict(),
        "message": f"Обновлены показатели ученика {student.email}: XP={student.xp}, жизни={student.lives}/5",
    }


@app.get("/api/teacher/announcement", summary="Получить текущее объявление таверны")
def teacher_get_announcement(
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    ann = db.query(models.Announcement).order_by(models.Announcement.id.desc()).first()
    return ann.to_dict() if ann else {"id": None, "title": "Весть от трактирщика", "message": "", "is_active": False}


@app.post("/api/teacher/announcement", summary="Создать или обновить объявление таверны")
@app.put("/api/teacher/announcement", summary="Обновить объявление таверны")
def teacher_upsert_announcement(
    payload: AnnouncementUpsertDTO,
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    ann = db.query(models.Announcement).order_by(models.Announcement.id.desc()).first()
    now_iso = datetime.now(timezone.utc).isoformat()
    if not ann:
        ann = models.Announcement(
            title=payload.title.strip(),
            message=payload.message.strip(),
            is_active=payload.is_active,
            author_id=teacher.id,
            updated_at=now_iso,
        )
        db.add(ann)
    else:
        ann.title = payload.title.strip()
        ann.message = payload.message.strip()
        ann.is_active = payload.is_active
        ann.author_id = teacher.id
        ann.updated_at = now_iso

    db.commit()
    db.refresh(ann)
    return {"status": "success", "announcement": ann.to_dict(), "message": "Объявление в таверне обновлено"}


@app.get("/api/teacher/export", summary="Экспорт курса или урока в JSON")
def teacher_export_json(
    lesson_id: Optional[int] = Query(None),
    level: Optional[str] = Query(None),
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    if lesson_id:
        lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
        if not lesson:
            raise HTTPException(status_code=404, detail="Урок не найден")
        lessons = [lesson]
    else:
        query = db.query(models.Lesson).filter(models.Lesson.node_type == "lesson")
        if level and level.strip().upper() in VALID_LEVELS:
            query = query.filter(models.Lesson.level == level.strip().upper())
        lessons = query.order_by(models.Lesson.level, models.Lesson.order_index).all()

    exported = []
    for l in lessons:
        ordered_q = sorted(l.questions, key=lambda x: (x.order_index or 1, x.id))
        exported.append({
            "title": l.title,
            "level": l.level,
            "description": l.description or "",
            "theory_text": l.theory_text or "",
            "order_index": l.order_index,
            "is_published": l.is_published,
            "xp_reward": l.xp_reward or 100,
            "questions": [
                {
                    "question_type": q.question_type,
                    "prompt": q.prompt,
                    "options": json.loads(q.options_json) if q.options_json else [],
                    "correct_answer": q.correct_answer,
                    "difficulty": q.difficulty or 1,
                    "order_index": q.order_index or idx,
                    "explanation": q.explanation or "",
                    "audio_url": q.audio_url or "",
                }
                for idx, q in enumerate(ordered_q, start=1)
            ],
        })

    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "level": level or "ALL",
        "count": len(exported),
        "lessons": exported,
    }


@app.post("/api/teacher/import", status_code=status.HTTP_201_CREATED, summary="Импорт уроков из JSON")
def teacher_import_json(
    payload: CourseImportDTO,
    teacher: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    items: List[LessonDraftCreateDTO] = []
    if payload.lessons:
        items.extend(payload.lessons)
    if payload.lesson:
        items.append(payload.lesson)
    if not items:
        raise HTTPException(status_code=400, detail="В JSON нет уроков для импорта (ожидается lessons или lesson)")

    imported_ids = []
    for item in items:
        lvl = (item.level or payload.level or "A1").strip().upper()
        if lvl not in VALID_LEVELS:
            lvl = "A1"
        max_order = db.query(func.max(models.Lesson.order_index)).filter(models.Lesson.level == lvl).scalar()
        new_l = models.Lesson(
            level=lvl,
            title=item.title.strip(),
            description=(item.description or "").strip(),
            theory_text=item.theory_text or item.theory or "",
            order_index=item.order_index or ((max_order or 0) + 1),
            is_published=bool(item.is_published),
            node_type="lesson",
            xp_reward=item.xp_reward or 100,
        )
        db.add(new_l)
        db.flush()

        for idx, q_dto in enumerate(item.questions or [], start=1):
            opts_json = json.dumps(q_dto.options, ensure_ascii=False) if not isinstance(q_dto.options, str) else q_dto.options
            db.add(
                models.Question(
                    lesson_id=new_l.id,
                    question_type=q_dto.question_type.lower(),
                    prompt=q_dto.prompt,
                    options_json=opts_json,
                    correct_answer=q_dto.correct_answer,
                    difficulty=q_dto.difficulty or 1,
                    order_index=q_dto.order_index or idx,
                    explanation=q_dto.explanation or "",
                    audio_url=q_dto.audio_url or "",
                )
            )
        imported_ids.append(new_l.id)

    db.commit()
    return {
        "status": "imported",
        "imported_count": len(imported_ids),
        "lesson_ids": imported_ids,
        "message": f"Успешно импортировано уроков: {len(imported_ids)}",
    }


# ======================================================================
# Достижения, Профиль и Публичные уроки
# ======================================================================

@app.get("/api/user/achievements")
def get_user_achievements(
    user_id: Optional[int] = Query(None),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    user = resolve_user(db, user_id, current_user)
    all_achievements = db.query(models.Achievement).all()
    user_unlocked_map = {}
    if user:
        unlocked = db.query(models.UserAchievement).filter_by(user_id=user.id).all()
        for u in unlocked:
            user_unlocked_map[u.achievement_id] = u.unlocked_at

    return [
        {
            "id": a.id,
            "code": a.code,
            "title": a.title,
            "description": a.description,
            "is_unlocked": a.id in user_unlocked_map,
            "unlocked_at": user_unlocked_map.get(a.id),
        }
        for a in all_achievements
    ]


@app.get("/api/lessons")
def get_lessons(level: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(models.Lesson).filter(models.Lesson.is_published == True)
    if level:
        query = query.filter(models.Lesson.level == level.strip().upper())
    lessons = query.order_by(models.Lesson.level, models.Lesson.order_index).all()
    result = []
    for l in lessons:
        item = l.to_dict()
        item["questions"] = [q.to_dict() for q in l.questions]
        result.append(item)
    return result


@app.get("/api/lessons/{lesson_id}")
def get_lesson(lesson_id: int, db: Session = Depends(get_db)):
    lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Урок не найден")
    data = lesson.to_dict()
    data["questions"] = [q.to_dict() for q in lesson.questions]
    return data


@app.get("/api/achievements")
def get_achievements(db: Session = Depends(get_db)):
    return [a.to_dict() for a in db.query(models.Achievement).all()]


@app.get("/api/user/profile")
def get_user_profile(
    user_id: Optional[int] = Query(None),
    current_user: Optional[models.User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    user = resolve_user(db, user_id, current_user)
    if not user:
        return {
            "email": "student@mkp.by",
            "username": "Студент",
            "role": "student",
            "xp": 0,
            "lives": 5,
            "streak_days": 0,
            "completed_lessons_count": 0,
            "average_accuracy": 100,
            "last_active_date": datetime.now(timezone.utc).date().isoformat(),
        }

    data = user.to_dict()
    completed = [p for p in user.progresses if p.is_completed]
    total_err = sum(p.errors_count or 0 for p in completed)
    avg_acc = max(0, min(100, round(100 - (total_err / max(len(completed) * 8, 1)) * 100))) if completed else 100
    data["completed_lessons_count"] = len(completed)
    data["average_accuracy"] = avg_acc
    return data


# ======================================================================
# SPA Fallback для собранного фронтенда (PWA Production Serving, Шаг 6)
# ======================================================================

@app.get("/{full_path:path}", include_in_schema=False)
def spa_fallback(full_path: str):
    if full_path.startswith("api/") or full_path.startswith("static/"):
        raise HTTPException(status_code=404, detail="Not Found")

    # Проверяем прямые статические файлы из frontend/dist (manifest.webmanifest, sw.js, иконки и т.д.)
    candidate = os.path.normpath(os.path.join(FRONTEND_DIST_DIR, full_path))
    if candidate.startswith(os.path.normpath(FRONTEND_DIST_DIR)) and os.path.isfile(candidate):
        return FileResponse(candidate)

    dist_index = os.path.join(FRONTEND_DIST_DIR, "index.html")
    if os.path.isfile(dist_index):
        return FileResponse(dist_index)

    raise HTTPException(status_code=404, detail="Frontend dist not built yet")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
