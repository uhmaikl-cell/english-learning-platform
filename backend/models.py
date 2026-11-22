from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="student", nullable=False)  # 'student', 'teacher', 'admin'
    xp = Column(Integer, default=0, nullable=False)
    lives = Column(Integer, default=5, nullable=False)
    streak_days = Column(Integer, default=0, nullable=False)
    last_active_date = Column(String(10), nullable=True)  # YYYY-MM-DD

    progresses = relationship("Progress", back_populates="user", cascade="all, delete-orphan")
    words = relationship("DictionaryWord", back_populates="user", cascade="all, delete-orphan")
    user_achievements = relationship("UserAchievement", back_populates="user", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "role": self.role,
            "xp": self.xp,
            "lives": self.lives,
            "streak_days": self.streak_days,
            "last_active_date": self.last_active_date,
        }


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    level = Column(String(10), default="A1", nullable=False)  # 'A1', 'A2', 'B1', 'B2', 'C1'
    title = Column(String(255), nullable=False)
    order_index = Column(Integer, default=1, nullable=False)
    is_published = Column(Boolean, default=True, nullable=False)
    node_type = Column(String(30), default="lesson", nullable=False)  # 'lesson', 'comic_node', 'boss_node'
    content_data = Column(Text, nullable=True)  # JSON-encoded data for comic slides or boss configuration

    questions = relationship("Question", back_populates="lesson", cascade="all, delete-orphan")
    progresses = relationship("Progress", back_populates="lesson", cascade="all, delete-orphan")

    def to_dict(self):
        import json
        parsed_content = None
        if self.content_data:
            try:
                parsed_content = json.loads(self.content_data)
            except Exception:
                parsed_content = self.content_data

        return {
            "id": self.id,
            "level": self.level,
            "title": self.title,
            "order_index": self.order_index,
            "is_published": self.is_published,
            "node_type": self.node_type or "lesson",
            "content_data": parsed_content,
            "questions_count": len(self.questions) if self.questions else 0,
        }


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    question_type = Column(String(30), nullable=False)  # 'choice', 'match', 'builder', 'listening'
    prompt = Column(String(500), nullable=False)
    options_json = Column(Text, nullable=False)  # JSON-encoded array or options dict
    correct_answer = Column(String(255), nullable=False)

    lesson = relationship("Lesson", back_populates="questions")

    def to_dict(self):
        import json
        try:
            parsed_options = json.loads(self.options_json)
        except Exception:
            parsed_options = self.options_json

        return {
            "id": self.id,
            "lesson_id": self.lesson_id,
            "question_type": self.question_type,
            "prompt": self.prompt,
            "options": parsed_options,
            "correct_answer": self.correct_answer,
        }


class Progress(Base):
    __tablename__ = "progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    errors_count = Column(Integer, default=0, nullable=False)
    earned_xp = Column(Integer, default=0, nullable=False)
    is_completed = Column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="progresses")
    lesson = relationship("Lesson", back_populates="progresses")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "lesson_id": self.lesson_id,
            "errors_count": self.errors_count,
            "earned_xp": self.earned_xp,
            "is_completed": self.is_completed,
        }


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(String(500), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "code": self.code,
            "title": self.title,
            "description": self.description,
        }


class DictionaryWord(Base):
    __tablename__ = "dictionary_words"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    word = Column(String(255), nullable=False)
    translation = Column(String(255), nullable=False)
    context_sentence = Column(String(500), nullable=True)
    created_at = Column(String(30), nullable=True)

    user = relationship("User", back_populates="words")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "word": self.word,
            "translation": self.translation,
            "context_sentence": self.context_sentence,
            "created_at": self.created_at,
        }


class UserAchievement(Base):
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    achievement_id = Column(Integer, ForeignKey("achievements.id"), nullable=False)
    unlocked_at = Column(String(30), nullable=True)

    user = relationship("User", back_populates="user_achievements")
    achievement = relationship("Achievement")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "achievement_id": self.achievement_id,
            "achievement": self.achievement.to_dict() if self.achievement else None,
            "unlocked_at": self.unlocked_at,
        }
