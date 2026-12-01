"""
Генератор реальных MP3-аудиофайлов для всех заданий типа listening (A1–C2)
на базе библиотеки edge-tts с голосами носителей (US / UK).

Использование:
    python scripts/generate_audio.py
    python scripts/generate_audio.py --force   # перезаписать существующие файлы
"""
import argparse
import asyncio
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Добавляем backend в PYTHONPATH
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BACKEND_DIR)

import edge_tts
from database import SessionLocal
from models import Question, Lesson

VOICES = [
    "en-US-GuyNeural",
    "en-US-JennyNeural",
    "en-GB-SoniaNeural",
    "en-GB-RyanNeural",
]

AUDIO_DIR = os.path.join(BACKEND_DIR, "static", "audio")


async def synthesize_file(text: str, voice: str, out_path: str, sem: asyncio.Semaphore) -> int:
    async with sem:
        communicate = edge_tts.Communicate(text=text, voice=voice)
        await communicate.save(out_path)
    return os.path.getsize(out_path)


async def generate_all_audio(force: bool = False) -> None:
    os.makedirs(AUDIO_DIR, exist_ok=True)
    db = SessionLocal()
    sem = asyncio.Semaphore(4)

    try:
        # 1. Замена старой 30-байтной заглушки sample_greeting.mp3 реальной озвучкой
        sample_path = os.path.join(AUDIO_DIR, "sample_greeting.mp3")
        if force or not os.path.exists(sample_path) or os.path.getsize(sample_path) < 1024:
            size = await synthesize_file(
                "Welcome to the English practice course in the Rusty Rune tavern.",
                VOICES[0],
                sample_path,
                sem,
            )
            print(f"[TTS] sample_greeting.mp3 -> {size} bytes ({VOICES[0]})")

        # 2. Генерация MP3 для всех listening-вопросов в БД
        listening_questions = (
            db.query(Question)
            .join(Lesson, Lesson.id == Question.lesson_id)
            .filter(Question.question_type == "listening")
            .order_by(Lesson.level, Lesson.order_index, Question.order_index, Question.id)
            .all()
        )

        tasks = []
        updated_records = []

        for idx, q in enumerate(listening_questions):
            try:
                opts = json.loads(q.options_json) if q.options_json else {}
            except Exception:
                opts = {}
            if not isinstance(opts, dict):
                opts = {}

            spoken_text = (opts.get("audio_script") or q.correct_answer or "").strip()
            if not spoken_text:
                continue

            voice = opts.get("voice") or VOICES[idx % len(VOICES)]
            if voice not in VOICES:
                voice = VOICES[idx % len(VOICES)]

            # Имя файла берем из audio_url или формируем детерминированно
            raw_url = (q.audio_url or opts.get("audio_url") or "").strip()
            if raw_url and raw_url.startswith("/static/audio/") and raw_url.endswith(".mp3"):
                filename = os.path.basename(raw_url)
            else:
                filename = f"q_{q.lesson_id}_{q.id}.mp3"

            rel_url = f"/static/audio/{filename}"
            out_path = os.path.join(AUDIO_DIR, filename)

            q.audio_url = rel_url
            opts["audio_url"] = rel_url
            opts["voice"] = voice
            q.options_json = json.dumps(opts, ensure_ascii=False)
            updated_records.append((filename, voice, out_path))

            if force or not os.path.exists(out_path) or os.path.getsize(out_path) < 1024:
                tasks.append((filename, voice, out_path, synthesize_file(spoken_text, voice, out_path, sem)))

        db.commit()

        if not tasks:
            print(f"[TTS] Все {len(updated_records)} аудиофайлов уже сгенерированы.")
            return

        print(f"[TTS] Генерация {len(tasks)} MP3-файлов через edge-tts...")
        results = await asyncio.gather(*(t[3] for t in tasks), return_exceptions=True)

        ok_count = 0
        for (filename, voice, _out_path, _coro), res in zip(tasks, results):
            if isinstance(res, Exception):
                print(f"[ERROR] {filename}: {res}")
            else:
                ok_count += 1
                print(f"  ✓ {filename} ({voice}) -> {res} bytes")

        print(f"[TTS] Готово! Успешно сгенерировано: {ok_count}/{len(tasks)} файлов в {AUDIO_DIR}")
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate real MP3 audio for listening questions via edge-tts")
    parser.add_argument("--force", action="store_true", help="Overwrite existing audio files")
    args = parser.parse_args()
    asyncio.run(generate_all_audio(force=args.force))
