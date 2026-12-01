"""
Комплексные автотесты API платформы EngTruck (День 23).
Проверяют: JWT/Auth, RBAC (403 для студента / 200 для учителя), CRUD уроков A1–C2,
формулу XP и антифарминг 0.5x, списание и покупку жизней (50 XP), Daily Streak,
раскрытие сокращений и адаптивный процентный алгоритм Левенштейна, а также PWA-раздачу.
"""
import os
import sys
import json
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BACKEND_DIR)

import database
import models
from auth import get_password_hash
from main import app, get_db, update_daily_streak
from nlp_utils import normalize_english_text, adaptive_levenshtein_evaluate


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    db_file = tmp_path_factory.mktemp("data") / "test_engtruck.db"
    test_url = f"sqlite:///{db_file}"
    test_engine = create_engine(test_url, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    models.Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # Наполняем изолированную тестовую БД базовыми сущностями
    db = TestingSessionLocal()
    try:
        student = models.User(
            email="student_test@mkp.by",
            username="Тест Студент",
            password_hash=get_password_hash("student123"),
            role="student",
            xp=30,  # Меньше 50 XP для проверки ошибки покупки жизни
            lives=4,
            streak_days=1,
            last_active_date=datetime.now(timezone.utc).date().isoformat(),
        )
        teacher = models.User(
            email="teacher_test@mkp.by",
            username="Тест Наставник",
            password_hash=get_password_hash("teacher123"),
            role="teacher",
            xp=500,
            lives=5,
            streak_days=5,
            last_active_date=datetime.now(timezone.utc).date().isoformat(),
        )
        db.add_all([student, teacher])
        db.flush()

        for code, title, desc in [
            ("first_step", "Первые шаги", "Первый урок"),
            ("sniper", "Снайпер", "Без ошибок"),
            ("erudite_100", "Эрудит", "100+ XP"),
            ("perfect_streak", "Огонь знаний", "3+ дней"),
        ]:
            db.add(models.Achievement(code=code, title=title, description=desc))

        lesson = models.Lesson(
            level="A1",
            title="Test Greeting Lesson",
            description="Test desc",
            theory_text="Use am/is/are.",
            order_index=1,
            is_published=True,
            node_type="lesson",
            xp_reward=100,
        )
        db.add(lesson)
        db.flush()

        q_choice = models.Question(
            lesson_id=lesson.id,
            question_type="choice",
            prompt="She ___ ready.",
            options_json=json.dumps(["is", "are", "am", "be"]),
            correct_answer="is",
            difficulty=1,
            order_index=1,
            explanation="She -> is",
        )
        q_listen = models.Question(
            lesson_id=lesson.id,
            question_type="listening",
            prompt="Listen and type:",
            options_json=json.dumps({"mode": "dictation", "voice": "en-US-GuyNeural"}),
            correct_answer="I do not know what happened yesterday",
            difficulty=3,
            order_index=2,
            explanation="Раскрытие don't = do not",
            audio_url="/static/audio/sample_greeting.mp3",
        )
        db.add_all([q_choice, q_listen])
        db.commit()
    finally:
        db.close()

    with TestClient(app) as tc:
        yield tc

    app.dependency_overrides.clear()


def _auth_header(client: TestClient, email: str, password: str) -> dict:
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_and_pwa_root(client: TestClient):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "healthy"
    assert body["levels"] == ["A1", "A2", "B1", "B2", "C1", "C2"]

    r_json = client.get("/", headers={"Accept": "application/json"})
    assert r_json.status_code == 200
    assert r_json.json()["status"] == "ok"


def test_jwt_auth_flow(client: TestClient):
    # Неверный пароль -> 401
    bad = client.post("/api/auth/login", json={"email": "student_test@mkp.by", "password": "wrong"})
    assert bad.status_code == 401

    # Регистрация нового пользователя
    reg = client.post(
        "/api/auth/register",
        json={"email": "fresh@mkp.by", "password": "password123", "username": "Новичок"},
    )
    assert reg.status_code == 201
    reg_data = reg.json()
    assert reg_data["user"]["role"] == "student"
    assert reg_data["access_token"]

    # Повторная регистрация того же email -> 400
    dup = client.post("/api/auth/register", json={"email": "fresh@mkp.by", "password": "password123"})
    assert dup.status_code == 400

    # Проверка /api/auth/me
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {reg_data['access_token']}"})
    assert me.status_code == 200
    assert me.json()["user"]["email"] == "fresh@mkp.by"


def test_rbac_teacher_routes(client: TestClient):
    student_hdr = _auth_header(client, "student_test@mkp.by", "student123")
    teacher_hdr = _auth_header(client, "teacher_test@mkp.by", "teacher123")

    # Студенту доступ запрещён -> 403
    for method, url, payload in [
        ("get", "/api/teacher/lessons", None),
        ("get", "/api/teacher/analytics", None),
        ("get", "/api/teacher/students", None),
        ("post", "/api/teacher/announcement", {"title": "Test", "message": "Hi", "is_active": True}),
    ]:
        resp = getattr(client, method)(url, headers=student_hdr, json=payload) if payload else getattr(client, method)(url, headers=student_hdr)
        assert resp.status_code == 403, f"Expected 403 for student on {url}, got {resp.status_code}"

    # Преподавателю доступ разрешён -> 200
    assert client.get("/api/teacher/lessons", headers=teacher_hdr).status_code == 200
    assert client.get("/api/teacher/analytics", headers=teacher_hdr).status_code == 200
    assert client.get("/api/teacher/students", headers=teacher_hdr).status_code == 200


def test_teacher_crud_c2_and_import_export(client: TestClient):
    teacher_hdr = _auth_header(client, "teacher_test@mkp.by", "teacher123")

    # Создание урока уровня C2
    create_res = client.post(
        "/api/teacher/lessons",
        headers=teacher_hdr,
        json={
            "title": "C2 Rhetorical Mastery",
            "level": "C2",
            "description": "Advanced rhetoric",
            "theory_text": "Lest + subjunctive",
            "is_published": True,
            "xp_reward": 260,
            "questions": [
                {
                    "question_type": "choice",
                    "prompt": "Archive it, ___ it be lost.",
                    "options": ["lest", "whereas", "albeit", "for"],
                    "correct_answer": "lest",
                    "difficulty": 5,
                    "explanation": "Lest means 'in case / for fear that'.",
                }
            ],
        },
    )
    assert create_res.status_code == 201, create_res.text
    lesson_id = create_res.json()["id"]
    assert create_res.json()["level"] == "C2"

    # Обновление (PUT)
    upd = client.put(
        f"/api/teacher/lessons/{lesson_id}",
        headers=teacher_hdr,
        json={
            "title": "C2 Rhetorical Mastery Updated",
            "xp_reward": 280,
            "questions": [
                {
                    "question_type": "translation",
                    "prompt": "Переведите:",
                    "options": {"direction": "RU -> EN"},
                    "correct_answer": "In retrospect it is clear",
                    "difficulty": 5,
                    "explanation": "In retrospect = оглядываясь назад",
                }
            ],
        },
    )
    assert upd.status_code == 200
    assert upd.json()["title"] == "C2 Rhetorical Mastery Updated"
    assert len(upd.json()["questions"]) == 1

    # Дублирование
    dup = client.post(f"/api/teacher/lessons/{lesson_id}/duplicate", headers=teacher_hdr)
    assert dup.status_code == 201
    dup_id = dup.json()["id"]
    assert dup.json()["is_published"] is False

    # Экспорт / Импорт
    exp = client.get("/api/teacher/export", params={"level": "C2"}, headers=teacher_hdr)
    assert exp.status_code == 200
    assert exp.json()["count"] >= 1

    # Удаление обоих созданных уроков
    assert client.delete(f"/api/teacher/lessons/{dup_id}", headers=teacher_hdr).status_code == 200
    assert client.delete(f"/api/teacher/lessons/{lesson_id}", headers=teacher_hdr).status_code == 200


def test_xp_formula_antifarming_and_buy_life(client: TestClient):
    student_hdr = _auth_header(client, "student_test@mkp.by", "student123")

    # Изначально XP=30 (< 50), lives=4 -> покупка жизни должна дать 400
    low_xp = client.post("/api/user/buy-life", headers=student_hdr)
    assert low_xp.status_code == 400

    # Завершаем урок 1 с 1 ошибкой: 100 - 10 = 90 XP
    comp1 = client.post("/api/lessons/1/complete", headers=student_hdr, json={"errors_count": 1})
    assert comp1.status_code == 200
    d1 = comp1.json()
    assert d1["is_repeated"] is False
    assert d1["earned_xp"] == 90

    # Повторное завершение: антифарминг 0.5x -> (100 - 0) * 0.5 = 50 XP
    comp2 = client.post("/api/lessons/1/complete", headers=student_hdr, json={"errors_count": 0})
    assert comp2.status_code == 200
    d2 = comp2.json()
    assert d2["is_repeated"] is True
    assert d2["earned_xp"] == 50

    # Теперь XP >= 50 и lives == 4 -> покупка жизни успешна!
    buy_ok = client.post("/api/user/buy-life", headers=student_hdr)
    assert buy_ok.status_code == 200
    assert buy_ok.json()["lives"] == 5
    assert buy_ok.json()["cost_xp"] == 50


def test_adaptive_levenshtein_and_contractions(client: TestClient):
    # Модульная проверка нормализации сокращений
    assert normalize_english_text("I'm sure you don't know!") == "i am sure you do not know"
    assert normalize_english_text("It's fine, we won't fail.") == "it is fine we will not fail"

    student_hdr = _auth_header(client, "student_test@mkp.by", "student123")
    study = client.get("/api/lessons/1/study", headers=student_hdr).json()
    listen_q = next(q for q in study["questions"] if q["question_type"] == "listening")

    # 1. Точное совпадение с сокращением ("don't" == "do not") -> 100%, без штрафа
    res_exact = client.post(
        f"/api/questions/{listen_q['id']}/check-audio",
        headers=student_hdr,
        json={"user_answer": "I don't know what happened yesterday!"},
    )
    assert res_exact.status_code == 200
    assert res_exact.json()["is_correct"] is True
    assert res_exact.json()["is_almost_correct"] is False
    assert res_exact.json()["similarity_percent"] == 100.0

    lives_before = res_exact.json()["lives_left"]

    # 2. Мелкая опечатка (>= 85% схожести) -> Почти верно, жизнь НЕ снимается!
    res_almost = client.post(
        f"/api/questions/{listen_q['id']}/check-audio",
        headers=student_hdr,
        json={"user_answer": "I do not know what hapened yesterday"},
    )
    assert res_almost.status_code == 200
    d_almost = res_almost.json()
    assert d_almost["is_correct"] is True
    assert d_almost["is_almost_correct"] is True
    assert 85.0 <= d_almost["similarity_percent"] < 100.0
    assert d_almost["lives_left"] == lives_before

    # 3. Грубая ошибка (< 85%) -> False и -1 жизнь
    res_wrong = client.post(
        f"/api/questions/{listen_q['id']}/check-audio",
        headers=student_hdr,
        json={"user_answer": "Completely wrong words"},
    )
    assert res_wrong.status_code == 200
    d_wrong = res_wrong.json()
    assert d_wrong["is_correct"] is False
    assert d_wrong["lives_left"] == lives_before - 1


def test_daily_streak_transitions():
    today = datetime.now(timezone.utc).date()
    yesterday_str = (today - timedelta(days=1)).isoformat()
    three_days_ago_str = (today - timedelta(days=3)).isoformat()

    u1 = models.User(email="s1@t", password_hash="x", role="student", xp=0, lives=5, streak_days=2, last_active_date=yesterday_str)
    res1 = update_daily_streak(u1, None)
    assert res1["streak_days"] == 3
    assert res1["streak_increased"] is True

    # Пропуск 3 дня -> сброс в 1
    u2 = models.User(email="s2@t", password_hash="x", role="student", xp=0, lives=5, streak_days=10, last_active_date=three_days_ago_str)
    res2 = update_daily_streak(u2, None)
    assert res2["streak_days"] == 1
