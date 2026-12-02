"""
Идемпотентный скрипт наполнения БД (Seed Script) для курсов CEFR A1–C2.
Содержит:
- Тестовые аккаунты: student@mkp.by, teacher@mkp.by, admin@mkp.by
- 6 уровней CEFR (A1, A2, B1, B2, C1, C2)
- 60 насыщенных уроков (ровно по 10 уроков на уровень, по 7–9 разнотипных вопросов с нарастающей сложностью 1..5)
- 6 типов заданий: choice, match, builder (с дистракторами), translation, qa, listening
- Достижения, начальный словарь студента и приветственное объявление таверны.
"""
import json
import sys
from datetime import datetime, timezone

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from database import engine, SessionLocal, Base
from models import (
    User,
    Lesson,
    Question,
    Progress,
    Achievement,
    DictionaryWord,
    Announcement,
)
from auth import get_password_hash
from seed_extra_lessons import get_extra_lessons_by_level

GREEN = "\033[92m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
RESET = "\033[0m"
BOLD = "\033[1m"

LEVEL_XP = {
    "A1": 100,
    "A2": 120,
    "B1": 150,
    "B2": 180,
    "C1": 220,
    "C2": 260,
}

VOICES = [
    "en-US-GuyNeural",
    "en-US-JennyNeural",
    "en-GB-SoniaNeural",
    "en-GB-RyanNeural",
]


def q(
    q_type: str,
    prompt: str,
    options,
    correct_answer: str,
    difficulty: int,
    explanation: str,
    audio_url: str = "",
):
    return {
        "question_type": q_type,
        "prompt": prompt,
        "options": options,
        "correct_answer": correct_answer,
        "difficulty": difficulty,
        "explanation": explanation,
        "audio_url": audio_url,
    }


def build_curriculum():
    """Возвращает структурированную программу A1–C2 (4 урока + комикс + босс на каждый уровень)."""
    return {
        # ==================================================================
        # LEVEL A1 — BEGINNER
        # ==================================================================
        "A1": {
            "lessons": [
                {
                    "title": "Знакомство и глагол To Be",
                    "description": "Живые фразы приветствия, формы am / is / are, местоимения и представление себя в таверне.",
                    "theory_text": (
                        "Глагол **to be** (быть, являться) в настоящем времени имеет три формы:\n"
                        "- **I am** (I'm) — Я есть\n"
                        "- **He / She / It is** (He's / She's / It's) — Он/она/оно есть\n"
                        "- **You / We / They are** (You're / We're / They're) — Вы/мы/они есть\n\n"
                        "В вопросе глагол ставится перед подлежащим: *Are you from Minsk? — Yes, I am.*"
                    ),
                    "questions": [
                        q("choice", "Выберите верную форму глагола: My friend and I ___ ready for the journey.",
                          ["are", "is", "am", "be"], "are", 1,
                          "«My friend and I» соответствует местоимению «we» (мы), поэтому требуется форма множественного числа «are»."),
                        q("match", "Сопоставьте базовые выражения знакомства с переводом:",
                          {"Nice to meet you": "Приятно познакомиться", "Where are you from?": "Откуда вы?", "My name is Alex": "Меня зовут Алекс", "Good evening": "Добрый вечер"},
                          "Nice to meet you:Приятно познакомиться,Where are you from?:Откуда вы?,My name is Alex:Меня зовут Алекс,Good evening:Добрый вечер", 1,
                          "Запомните клише приветствия: Nice to meet you и вопрос о происхождении Where are you from?."),
                        q("choice", "Найдите грамматически верный вопрос для собеседника:",
                          ["Are you a new student here?", "Is you a new student here?", "Am you a new student here?", "You are a new student?"], "Are you a new student here?", 2,
                          "С местоимением «you» всегда используется «are», а в вопросе вспомогательный глагол выносится на первое место."),
                        q("builder", "Соберите предложение, избегая лишних слов: «Он не из Лондона, он из Минска»",
                          ["He", "is", "not", "from", "London", "are", "am"], "He is not from London", 2,
                          "Для третьего лица единственного числа (He) отрицание строится через «is not»."),
                        q("translation", "Переведите на английский: «Меня зовут Михаил, и я студент»",
                          {"direction": "RU -> EN", "hint": "Используйте конструкцию My name is... and I am..."},
                          "My name is Mikhail and I am a student", 3,
                          "Перед исчисляемым существительным в единственном числе (student) обязателен неопределённый артикль «a»."),
                        q("qa", "Прочитайте диалог и ответьте на вопрос: «Where does Clara work?»",
                          {
                              "passage": "Goblin: Good evening! Are you a traveler? Clara: Hello! No, I am not a traveler. I am a librarian in the Old Town, and my brother is a baker.",
                              "choices": ["In the Old Town library", "At a bakery", "At the tavern", "She is a traveler"]
                          },
                          "In the Old Town library", 3,
                          "Клара прямо говорит: «I am a librarian in the Old Town» (библиотекарь в Старом городе)."),
                        q("listening", "Прослушайте фразу и запишите её точно на английском:",
                          {"mode": "dictation", "voice": VOICES[0], "translation_ru": "Добро пожаловать в нашу маленькую таверну у дороги."},
                          "Welcome to our small tavern near the road", 4,
                          "Обратите внимание на предлог направления «to» и предлог близости «near the road».",
                          "/static/audio/a1_l1_q7.mp3"),
                        q("listening", "Прослушайте реплику путешественника и ответьте, откуда он:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[2],
                              "audio_script": "Hello everyone, my name is Arthur and I am from a quiet village in Scotland.",
                              "choices": ["Из тихой деревни в Шотландии", "Из центра Лондона", "Из горного замка в Уэльсе", "Из шумного порта"]
                          },
                          "Из тихой деревни в Шотландии", 4,
                          "Диктор произносит: «from a quiet village in Scotland».",
                          "/static/audio/a1_l1_q8.mp3"),
                        q("translation", "Финальное задание: переведите фразу на английский: «Они наши старые друзья из колледжа»",
                          {"direction": "RU -> EN", "hint": "friends — множественное число"},
                          "They are our old friends from college", 5,
                          "Союз местоимения «They» с «are» и предлог «from college» без артикля."),
                    ],
                },
                {
                    "title": "Быт, еда и заказ в таверне (Present Simple)",
                    "description": "Повседневные действия, окончание -s/-es, исчисляемые и неисчисляемые существительные, артикли a/an/some.",
                    "theory_text": (
                        "В **Present Simple** для **he / she / it** к глаголу добавляется окончание **-s / -es**:\n"
                        "*He drinks tea every morning. She watches the fire.*\n\n"
                        "Для вопросов и отрицаний используйте **do / does**: *Do you want some bread? She doesn't like cold soup.*"
                    ),
                    "questions": [
                        q("choice", "Выберите верный вариант: The innkeeper always ___ fresh bread in the morning.",
                          ["bakes", "bake", "baking", "is bake"], "bakes", 1,
                          "Маркер регулярности «always» и подлежащее 3-го лица ед. числа (the innkeeper) требуют окончания «-s»."),
                        q("match", "Соедините продукты и напитки с переводом:",
                          {"Roasted meat": "Жареное мясо", "Fresh bread": "Свежий хлеб", "Herbal tea": "Травяной чай", "Cheese pie": "Сырный пирог"},
                          "Roasted meat:Жареное мясо,Fresh bread:Свежий хлеб,Herbal tea:Травяной чай,Cheese pie:Сырный пирог", 1,
                          "Слова roasted (жареный) и herbal (травяной) часто встречаются в меню."),
                        q("choice", "Выберите правильный артикль: Could I have ___ apple and ___ cup of water, please?",
                          ["an / a", "a / an", "a / a", "an / an"], "an / a", 2,
                          "Перед гласным звуком (apple) ставим «an», перед согласным звуком (cup) — «a»."),
                        q("builder", "Соберите вежливую просьбу (лишние слова отбросьте): «Я бы хотел горячий суп без лука»",
                          ["I", "would", "like", "hot", "soup", "without", "onions", "likes", "wanting"], "I would like hot soup without onions", 3,
                          "Вежливая конструкция «I would like...» не изменяется по лицам и не требует окончания -s."),
                        q("translation", "Переведите на английский: «Она не пьёт кофе вечером»",
                          {"direction": "RU -> EN", "hint": "Используйте does not / doesn't"},
                          "She does not drink coffee in the evening", 3,
                          "При появлении «does not» основной глагол «drink» теряет окончание -s."),
                        q("qa", "Прочитайте меню таверны и ответьте: «How much do two cups of tea cost?»",
                          {
                              "passage": "Tavern Menu: Mushroom Soup — 4 silver coins. Cheese Pie — 5 coins. Warm Apple Juice — 2 coins. Herbal Tea — 3 coins per cup.",
                              "choices": ["6 silver coins", "4 silver coins", "5 silver coins", "3 silver coins"]
                          },
                          "6 silver coins", 3,
                          "Одна чашка чая стоит 3 монеты (3 coins per cup), значит две — 6 монет."),
                        q("listening", "Прослушайте заказ гостя и запишите услышанную фразу:",
                          {"mode": "dictation", "voice": VOICES[1], "translation_ru": "Пожалуйста, принесите мне два тёплых пирога и немного воды."},
                          "Please bring me two warm pies and some water", 4,
                          "«Some water» используется для неисчисляемых жидкостей в просьбах.",
                          "/static/audio/a1_l2_q7.mp3"),
                        q("listening", "Прослушайте диалог у стойки и выберите верное утверждение:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[3],
                              "audio_script": "Excuse me, does this pie contain nuts? My sister never eats nuts.",
                              "choices": ["Гость уточняет, есть ли в пироге орехи", "Гость заказывает ореховый торт", "Сестра гостя любит есть орехи", "Пирог закончился на кухне"]
                          },
                          "Гость уточняет, есть ли в пироге орехи", 4,
                          "Фраза «does this pie contain nuts?» означает вопрос о наличии орехов.",
                          "/static/audio/a1_l2_q8.mp3"),
                        q("translation", "Переведите на английский: «Мы всегда завтракаем в восемь часов утра»",
                          {"direction": "RU -> EN"},
                          "We always have breakfast at eight o'clock in the morning", 5,
                          "Выражение «завтракать» по-английски — «have breakfast», а точное время вводится предлогом «at»."),
                    ],
                },
                {
                    "title": "Город, предлоги места и Present Continuous",
                    "description": "Описание действий прямо сейчас (am/is/are + V-ing), ориентирование в городе и предлоги in, on, at, between, opposite.",
                    "theory_text": (
                        "**Present Continuous** описывает действие, происходящее в момент речи: *Look! The merchant is opening his shop.*\n"
                        "Предлоги места:\n"
                        "- **between** — между двумя объектами\n"
                        "- **opposite** — напротив\n"
                        "- **next to** — рядом с"
                    ),
                    "questions": [
                        q("choice", "Выберите верную форму для действия сейчас: Listen! Someone ___ at the wooden door.",
                          ["is knocking", "knocks", "knocked", "knock"], "is knocking", 1,
                          "Слово-сигнал «Listen!» указывает на действие прямо в момент речи — Present Continuous."),
                        q("match", "Сопоставьте предлоги места с их значением:",
                          {"Opposite": "Напротив", "Between": "Между", "Behind": "Позади", "Next to": "Рядом с"},
                          "Opposite:Напротив,Between:Между,Behind:Позади,Next to:Рядом с", 1,
                          "Эти четыре предлога незаменимы при объяснении дороги в городе."),
                        q("choice", "Где находится аптека? The pharmacy is ___ the bank and the post office.",
                          ["between", "among", "under", "into"], "between", 2,
                          "Между двумя чётко названными объектами всегда используется «between»."),
                        q("builder", "Соберите предложение (остерегайтесь лишних слов): «Сейчас мы идём к железнодорожной станции»",
                          ["We", "are", "walking", "to", "the", "train", "station", "now", "walk", "is"], "We are walking to the train station now", 3,
                          "Present Continuous требует связки «are walking» и предлога направления «to»."),
                        q("translation", "Переведите на английский: «Книга лежит на столе рядом с лампой»",
                          {"direction": "RU -> EN"},
                          "The book is on the table next to the lamp", 3,
                          "Используем «on the table» (на поверхности стола) и «next to» (рядом с)."),
                        q("qa", "Прочитайте записку и ответьте: «Where are the keys right now?»",
                          {
                              "passage": "Note for Anna: I am sitting in the garden reading a book. Please take the spare keys — they are inside the small wooden box opposite the mirror.",
                              "choices": ["Inside the small wooden box", "In the garden", "Under the mirror", "In Anna's pocket"]
                          },
                          "Inside the small wooden box", 3,
                          "В тексте указано: «they are inside the small wooden box opposite the mirror»."),
                        q("listening", "Прослушайте объявление на улице и запишите его дословно:",
                          {"mode": "dictation", "voice": VOICES[0], "translation_ru": "Прямо сейчас два музыканта играют на старой площади."},
                          "Two musicians are playing in the old square right now", 4,
                          "«In the square» (на площади) в английском употребляется с предлогом «in».",
                          "/static/audio/a1_l3_q7.mp3"),
                        q("listening", "Прослушайте подсказку прохожего и выберите, где находится музей:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[2],
                              "audio_script": "Go straight down this street and turn left at the traffic lights. The museum is right opposite the park.",
                              "choices": ["Прямо напротив парка после поворота налево", "Справа за парком", "На первом перекрёстке направо", "Рядом с вокзалом"]
                          },
                          "Прямо напротив парка после поворота налево", 4,
                          "Ключевые указания: «turn left» и «right opposite the park».",
                          "/static/audio/a1_l3_q8.mp3"),
                        q("translation", "Переведите на английский: «Почему ты стоишь под дождём без зонта?»",
                          {"direction": "RU -> EN"},
                          "Why are you standing in the rain without an umbrella", 5,
                          "По-английски «под дождём» переводится устойчивым выражением «in the rain», а перед umbrella нужен артикль «an»."),
                    ],
                },
                {
                    "title": "Планы, числа и время (A1 Финал)",
                    "description": "Оборот There is / There are, конструкция be going to для ближайших планов, дни недели и предлоги времени at/on/in.",
                    "theory_text": (
                        "Предлоги времени:\n"
                        "- **at** + точное время (*at 7:30, at midnight*)\n"
                        "- **on** + дни и даты (*on Monday, on May 5th*)\n"
                        "- **in** + месяцы, сезоны, годы (*in winter, in 2026*)\n\n"
                        "Для ближайших планов используйте **am/is/are going to + глагол**."
                    ),
                    "questions": [
                        q("choice", "Выберите верную комбинацию предлогов: The meeting starts ___ 10 a.m. ___ Friday.",
                          ["at / on", "on / at", "in / on", "at / in"], "at / on", 1,
                          "С часами всегда ставим «at», с днём недели (Friday) — «on»."),
                        q("match", "Сопоставьте выражения времени с переводом:",
                          {"At midnight": "В полночь", "Every Tuesday": "Каждый вторник", "In autumn": "Осенью", "Quarter past four": "Четверть пятого"},
                          "At midnight:В полночь,Every Tuesday:Каждый вторник,In autumn:Осенью,Quarter past four:Четверть пятого", 2,
                          "«Quarter past four» дословно означает 15 минут после четырёх (4:15)."),
                        q("choice", "Заполните пропуск: Look at those dark clouds! It ___ rain soon.",
                          ["is going to", "are going to", "going to", "was going to"], "is going to", 2,
                          "Конструкция «is going to» выражает очевидный прогноз по текущим признакам."),
                        q("builder", "Соберите предложение, отбросив лишнее: «В этой комнате есть три окна и большой стол»",
                          ["There", "are", "three", "windows", "and", "a", "big", "table", "in", "this", "room", "is", "has"], "There are three windows and a big table in this room", 3,
                          "При перечислении нескольких предметов глагол согласуется с первым: «three windows» -> «There are»."),
                        q("translation", "Переведите на английский: «Мы собираемся посетить старый замок в субботу»",
                          {"direction": "RU -> EN"},
                          "We are going to visit the old castle on Saturday", 4,
                          "Для планов на выходной день используйте «are going to visit» и предлог «on Saturday»."),
                        q("qa", "Прочитайте расписание и ответьте: «When does the evening train leave?»",
                          {
                              "passage": "Station Notice: Morning trains depart at 08:15 on weekdays. On Saturday, the afternoon train leaves at 14:40, and the final evening train departs at 21:05.",
                              "choices": ["At 21:05", "At 08:15", "At 14:40", "Only on weekdays"]
                          },
                          "At 21:05", 4,
                          "Последний вечерний поезд отправляется в 21:05 («the final evening train departs at 21:05»)."),
                        q("listening", "Прослушайте фразу о планах и запишите её точно:",
                          {"mode": "dictation", "voice": VOICES[1], "translation_ru": "В следующее воскресенье мы собираемся пойти в новый музей."},
                          "We are going to visit the new museum next Sunday", 4,
                          "Перед словами next/last/this предлог «on» не ставится: просто «next Sunday».",
                          "/static/audio/a1_l4_q7.mp3"),
                        q("listening", "Прослушайте сообщение о расписании и определите точное время встречи:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[3],
                              "audio_script": "Our English club does not meet on Monday anymore. From this week, we meet on Thursday at half past six.",
                              "choices": ["В четверг в 18:30", "В понедельник в 18:30", "В четверг в 17:30", "Во вторник в 18:00"]
                          },
                          "В четверг в 18:30", 5,
                          "«On Thursday at half past six» = в четверг в половине седьмого (6:30).",
                          "/static/audio/a1_l4_q8.mp3"),
                        q("translation", "Контрольный перевод A1: «В моей сумке нет никаких лишних ключей»",
                          {"direction": "RU -> EN", "hint": "Используйте There are not any..."},
                          "There are not any extra keys in my bag", 5,
                          "В отрицательном предложении со множественным числом используйте «There are not any»."),
                    ],
                },
            ],
            "comic": {
                "title": "📖 Глава I: Первая ночь в таверне «Ржавая Руна»",
                "frames": [
                    {"art": "🏰🌙", "bg": "#111827", "speaker": "Гримток", "speakerIcon": "👺", "text": "Good evening, traveler! You know To Be and Present Simple now — the tavern doors open for you!", "bubblePos": "bubble-left"},
                    {"art": "🍞☕", "bg": "#1e1b4b", "speaker": "Вы", "speakerIcon": "⚔️", "text": "Thank you! Could I have some warm bread and herbal tea, please?", "bubblePos": "bubble-right"},
                    {"art": "🗺️🕯️", "bg": "#27150a", "speaker": "Гримток", "speakerIcon": "👺", "text": "Watch out! The Grammar Goblin guards the bridge to A2. Sharpen your prepositions!", "bubblePos": "bubble-left"},
                ],
            },
            "boss": {
                "boss_name": "Grammar Goblin",
                "boss_title": "Страж базовых рун (A1)",
                "boss_emoji": "👹",
                "hp_max": 3,
                "rounds": [
                    {"round": 1, "type": "choice", "prompt": "Быстрый удар! Выберите правильный вариант: She ___ to work at 8 a.m.", "target_word": "Present Simple", "options": ["goes", "go", "going", "is go"], "correct_answer": "goes", "time_limit": 6.0},
                    {"round": 2, "type": "builder", "prompt": "Щит! Соберите: «Мы не из Лондона»", "target_word": "Negative to be", "options": ["We", "are", "not", "from", "London", "is"], "correct_answer": "We are not from London", "time_limit": 7.5},
                    {"round": 3, "type": "choice", "prompt": "Добивающий удар! Our meeting is ___ Monday ___ 9 o'clock.", "target_word": "Prepositions", "options": ["on / at", "in / on", "at / on", "in / at"], "correct_answer": "on / at", "time_limit": 5.5},
                ],
            },
        },

        # ==================================================================
        # LEVEL A2 — ELEMENTARY
        # ==================================================================
        "A2": {
            "lessons": [
                {
                    "title": "Путешествия и Past Simple (Неправильные глаголы)",
                    "description": "Рассказ о прошлых поездках, формы V2 неправильных глаголов, вопросы и отрицания через did.",
                    "theory_text": (
                        "**Past Simple** описывает завершённые действия в прошлом (маркеры: *yesterday, last week, two days ago*).\n"
                        "Утверждение: *We bought tickets and flew to Rome.* (V2)\n"
                        "Вопрос/отрицание: **did + V1** (*Did you see the castle? We didn't miss the train.*)"
                    ),
                    "questions": [
                        q("choice", "Выберите верную форму прошедшего времени: Yesterday we ___ our train by two minutes.",
                          ["missed", "miss", "missing", "were miss"], "missed", 1,
                          "Маркер «Yesterday» требует Past Simple; «miss» — правильный глагол -> missed."),
                        q("match", "Сопоставьте инфинитивы неправильных глаголов с их формой Past Simple:",
                          {"Buy": "Bought", "Catch": "Caught", "Leave": "Left", "Fly": "Flew"},
                          "Buy:Bought,Catch:Caught,Leave:Left,Fly:Flew", 2,
                          "Неправильные глаголы нужно запоминать парами: buy-bought, catch-caught, leave-left, fly-flew."),
                        q("choice", "Найдите правильный вопрос о прошлом отпуске:",
                          ["Where did you stay during the trip?", "Where you stayed during the trip?", "Where did you stayed during the trip?", "Where were you stay during the trip?"], "Where did you stay during the trip?", 2,
                          "После вспомогательного глагола «did» смысловой глагол всегда возвращается в первую форму (stay)."),
                        q("builder", "Соберите фразу, игнорируя лишние токены: «Они купили два билета и покинули станцию»",
                          ["They", "bought", "two", "tickets", "and", "left", "the", "station", "buyed", "leaving"], "They bought two tickets and left the station", 3,
                          "Оба глагола стоят во 2-й форме Past Simple: bought и left."),
                        q("translation", "Переведите на английский: «Я не видел тебя вчера в библиотеке»",
                          {"direction": "RU -> EN"},
                          "I did not see you at the library yesterday", 3,
                          "Отрицание в Past Simple строится как «did not see» (без saw)."),
                        q("qa", "Прочитайте отзыв путешественника и ответьте: «Why did they take a taxi?»",
                          {
                              "passage": "Travel Log: Our flight arrived late at night because of heavy fog. Since the last bus had already left, we decided to take a taxi straight to the hotel.",
                              "choices": ["Because the last bus had already left", "Because the hotel was closed", "Because it was cheaper than the bus", "Because they missed their flight"]
                          },
                          "Because the last bus had already left", 3,
                          "Причина указана союзом «Since» (так как): последний автобус уже ушёл."),
                        q("listening", "Прослушайте рассказ о поездке и запишите предложение:",
                          {"mode": "dictation", "voice": VOICES[2], "translation_ru": "В прошлом месяце мы взяли напрокат маленькую машину и объехали всё побережье."},
                          "Last month we rented a small car and drove along the coast", 4,
                          "Обратите внимание на неправильный глагол drive -> drove и предлог «along the coast».",
                          "/static/audio/a2_l1_q7.mp3"),
                        q("listening", "Прослушайте диалог на стойке регистрации и выберите верный факт:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[0],
                              "audio_script": "I am sorry, your suitcase did not arrive on this flight, but we will deliver it to your hotel tomorrow morning.",
                              "choices": ["Чемодан доставят в отель завтра утром", "Чемодан потерялся навсегда", "Пассажир опоздал на рейс", "Отель отменил бронирование"]
                          },
                          "Чемодан доставят в отель завтра утром", 4,
                          "Ключевая фраза: «deliver it to your hotel tomorrow morning».",
                          "/static/audio/a2_l1_q8.mp3"),
                        q("translation", "Переведите на английский: «Сколько времени занял твой перелёт в Лондон?»",
                          {"direction": "RU -> EN"},
                          "How long did your flight to London take", 5,
                          "Вопрос о длительности — «How long did ... take?»."),
                    ],
                },
                {
                    "title": "Сравнение прилагательных и городской комфорт",
                    "description": "Сравнительная и превосходная степени (-er/-est, more/most), исключения good/bad/far, конструкция as...as.",
                    "theory_text": (
                        "Короткие прилагательные (1–2 слога): **faster — the fastest**.\n"
                        "Длинные (2+ слога): **more comfortable — the most comfortable**.\n"
                        "Исключения: *good — better — the best*; *bad — worse — the worst*; *far — farther/further — the farthest*."
                    ),
                    "questions": [
                        q("choice", "Заполните сравнение: Travelling by train is much ___ than driving in heavy traffic.",
                          ["more relaxing", "relaxinger", "most relaxing", "more relax"], "more relaxing", 1,
                          "Длинное прилагательное «relaxing» образует сравнительную степень с помощью «more»."),
                        q("match", "Соедините базовые прилагательные и их неправильные степени сравнения:",
                          {"Good": "Better", "Bad": "Worse", "Far": "Further", "Little": "Less"},
                          "Good:Better,Bad:Worse,Far:Further,Little:Less", 2,
                          "Это базовые исключения степеней сравнения в английском языке."),
                        q("choice", "Выберите превосходную степень: That was ___ meal I have ever tasted in this town!",
                          ["the best", "better", "the goodest", "most best"], "the best", 2,
                          "Превосходная степень от «good» — «the best» (артикль the обязателен)."),
                        q("builder", "Соберите предложение (дистракторы присутствуют): «Этот маршрут короче, но гораздо опаснее»",
                          ["This", "route", "is", "shorter", "but", "much", "more", "dangerous", "short", "most"], "This route is shorter but much more dangerous", 3,
                          "«Short» -> «shorter» (короткое), «dangerous» -> «more dangerous» (длинное), усиление «much»."),
                        q("translation", "Переведите на английский: «Новый отель не такой дешёвый, как старый»",
                          {"direction": "RU -> EN", "hint": "Используйте конструкцию not as ... as"},
                          "The new hotel is not as cheap as the old one", 3,
                          "Равенство/неравенство признаков передаётся через «as + прилагательное + as»."),
                        q("qa", "Прочитайте сравнение квартир и ответьте: «Which apartment is quieter?»",
                          {
                              "passage": "Rental Guide: Apartment A is closer to the central square, so it is brighter but quite noisy at night. Apartment B is farther from the center, smaller, yet much quieter.",
                              "choices": ["Apartment B", "Apartment A", "Both are equally noisy", "Neither has windows"]
                          },
                          "Apartment B", 3,
                          "В тексте прямо сказано: «Apartment B is ... much quieter»."),
                        q("listening", "Прослушайте сравнение двух дорог и запишите предложение:",
                          {"mode": "dictation", "voice": VOICES[3], "translation_ru": "Северная тропа намного уже и холоднее, чем южная дорога."},
                          "The northern path is much narrower and colder than the southern road", 4,
                          "Прилагательные narrow и cold принимают суффикс -er в сравнении перед «than».",
                          "/static/audio/a2_l2_q7.mp3"),
                        q("listening", "Прослушайте мнение о курсе и выберите главный вывод:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[1],
                              "audio_script": "Although this grammar textbook is thicker than the previous one, the explanations inside are far clearer and easier to remember.",
                              "choices": ["Новый учебник толще, но объяснения в нём гораздо понятнее", "Старый учебник понятнее нового", "В новом учебнике нет правил грамматики", "Оба учебника слишком сложные"]
                          },
                          "Новый учебник толще, но объяснения в нём гораздо понятнее", 5,
                          "«Although ... thicker ... far clearer and easier» — противопоставление.",
                          "/static/audio/a2_l2_q8.mp3"),
                        q("translation", "Переведите на английский: «Чем раньше мы выйдем, тем быстрее прибудем»",
                          {"direction": "RU -> EN"},
                          "The earlier we leave the faster we arrive", 5,
                          "Парная конструкция «The + сравнительная степень..., the + сравнительная степень...»."),
                    ],
                },
                {
                    "title": "Модальные глаголы и правила работы",
                    "description": "Обязанности, советы и запреты: must, have to, should, can, could, mustn't vs don't have to.",
                    "theory_text": (
                        "- **mustn't** = строго запрещено (*You mustn't touch ancient relics.*)\n"
                        "- **don't have to** = не обязательно, нет необходимости (*You don't have to pay today.*)\n"
                        "- **should / shouldn't** = дружеский совет или рекомендация."
                    ),
                    "questions": [
                        q("choice", "Выберите верный смысл: In this guild, you ___ wear a helmet inside the forge; it's strictly forbidden to enter without one.",
                          ["must", "don't have to", "might", "couldn't"], "must", 1,
                          "Если без шлема вход запрещён, значит носить его обязательно (must)."),
                        q("match", "Сопоставьте модальные глаголы с их оттенком смысла:",
                          {"Should": "Следует (совет)", "Mustn't": "Строго запрещено", "Don't have to": "Не обязательно", "Could": "Мог / вежливая просьба"},
                          "Should:Следует (совет),Mustn't:Строго запрещено,Don't have to:Не обязательно,Could:Мог / вежливая просьба", 2,
                          "Очень важно различать mustn't (запрет) и don't have to (отсутствие необходимости)."),
                        q("choice", "Избегите ловушки! It's Sunday tomorrow, so we ___ wake up at six.",
                          ["don't have to", "mustn't", "shouldn't to", "can't to"], "don't have to", 2,
                          "В воскресенье просыпаться в шесть НЕ обязательно -> don't have to."),
                        q("builder", "Соберите рекомендацию (исключите лишние слова): «Тебе следует проверить свой код перед отправкой»",
                          ["You", "should", "check", "your", "code", "before", "sending", "musts", "to"], "You should check your code before sending", 3,
                          "После модального глагола «should» частица «to» не ставится, а после предлога «before» идёт -ing форма."),
                        q("translation", "Переведите на английский: «Не могли бы вы говорить немного медленнее?»",
                          {"direction": "RU -> EN"},
                          "Could you speak a bit more slowly", 3,
                          "Вежливая просьба в английском часто начинается с «Could you + V1?»."),
                        q("qa", "Прочитайте правила офиса и ответьте: «Can employees work from home on Fridays?»",
                          {
                              "passage": "Office Rules: Staff must attend team meetings on Mondays and Wednesdays. On Fridays, you don't have to come to the office if all weekly tasks are finished — remote work is welcome.",
                              "choices": ["Yes, if weekly tasks are finished", "No, attendance is mandatory every day", "Only on Mondays", "Remote work is prohibited"]
                          },
                          "Yes, if weekly tasks are finished", 4,
                          "В тексте указано условие: «if all weekly tasks are finished»."),
                        q("listening", "Прослушайте инструкцию наставника и запишите её:",
                          {"mode": "dictation", "voice": VOICES[0], "translation_ru": "Вам не обязательно запоминать всё за один день, но практиковаться нужно регулярно."},
                          "You do not have to memorize everything in one day but you should practice regularly", 4,
                          "Контраст между отсутствием необходимости (do not have to) и советом (should).",
                          "/static/audio/a2_l3_q7.mp3"),
                        q("listening", "Прослушайте объявление в библиотеке и определите, что запрещено:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[2],
                              "audio_script": "Visitors may read rare manuscripts at the main desk, but you must not take photographs with a flash.",
                              "choices": ["Запрещено фотографировать со вспышкой", "Запрещено читать редкие рукописи", "Нельзя сидеть за главным столом", "Нужно покупать билет"]
                          },
                          "Запрещено фотографировать со вспышкой", 4,
                          "«Must not take photographs with a flash» — строгий запрет на вспышку.",
                          "/static/audio/a2_l3_q8.mp3"),
                        q("translation", "Переведите на английский: «Мне пришлось остаться на работе допоздна вчера»",
                          {"direction": "RU -> EN"},
                          "I had to stay at work late yesterday", 5,
                          "У глагола must нет прошедшего времени — для «пришлось» используем «had to»."),
                    ],
                },
                {
                    "title": "Планы на будущее и ввод в Present Perfect",
                    "description": "Will (спонтанные решения и обещания), Future vs Going to, базовый Present Perfect (have/has + V3 с ever/never/just).",
                    "theory_text": (
                        "- **Will**: решение принято прямо сейчас (*Oh, the phone is ringing — I'll answer it!*).\n"
                        "- **Present Perfect (have/has + V3)**: жизненный опыт или результат к настоящему моменту (*I have never visited Edinburgh.*)."
                    ),
                    "questions": [
                        q("choice", "Реакция в момент речи: — The bag looks very heavy! — Don't worry, I ___ carry it for you.",
                          ["will", "am going to", "carried", "have"], "will", 1,
                          "Спонтанная готовность помочь в момент речи всегда выражается через «will»."),
                        q("match", "Соедините маркеры Present Perfect с их значением:",
                          {"Already": "Уже", "Never": "Никогда", "Recently": "Недавно", "Just": "Только что"},
                          "Already:Уже,Never:Никогда,Recently:Недавно,Just:Только что", 2,
                          "Эти наречия обычно стоят между have/has и третьей формой глагола (V3)."),
                        q("choice", "Выберите верную форму: Have you ___ tried traditional Scottish porridge?",
                          ["ever", "never", "yesterday", "ago"], "ever", 2,
                          "В вопросах о жизненном опыте используется «ever» (когда-либо)."),
                        q("builder", "Соберите предложение (учитывайте лишние токены): «Она уже закончила свой первый проект»",
                          ["She", "has", "already", "finished", "her", "first", "project", "have", "finishing", "yet"], "She has already finished her first project", 3,
                          "С подлежащим «She» используется «has», а «already» ставится перед смысловым причастием «finished»."),
                        q("translation", "Переведите на английский: «Я никогда не видел такого яркого заката»",
                          {"direction": "RU -> EN"},
                          "I have never seen such a bright sunset", 4,
                          "В английском языке два отрицания не сочетаются: «have never seen» уже само по себе отрицательно."),
                        q("qa", "Прочитайте переписку друзей и ответьте: «Has Leo bought the concert tickets yet?»",
                          {
                              "passage": "Maya: Hey Leo, have you bought the tickets for Saturday's show? Leo: Not yet! The website crashed ten minutes ago, so I'll try again after lunch.",
                              "choices": ["No, not yet — the website crashed", "Yes, he bought them ten minutes ago", "Yes, after lunch yesterday", "He decided not to go"]
                          },
                          "No, not yet — the website crashed", 4,
                          "Лео отвечает: «Not yet! The website crashed ten minutes ago»."),
                        q("listening", "Прослушайте фразу и запишите её на английском:",
                          {"mode": "dictation", "voice": VOICES[1], "translation_ru": "Мы только что прибыли в город и ещё не нашли нашу гостиницу."},
                          "We have just arrived in the city and have not found our hotel yet", 4,
                          "«Just» ставится в утверждении (have just arrived), «yet» — в конце отрицания.",
                          "/static/audio/a2_l4_q7.mp3"),
                        q("listening", "Прослушайте реплику и выберите верный вывод:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[3],
                              "audio_script": "I have worked in this software company for three years, and next month I will lead my own small team.",
                              "choices": ["Спикер работает в компании 3 года и скоро возглавит команду", "Спикер увольняется в следующем месяце", "Спикер работал в компании 3 года назад", "Команда ещё не создана"]
                          },
                          "Спикер работает в компании 3 года и скоро возглавит команду", 5,
                          "Present Perfect «have worked ... for three years» означает, что действие длится до сих пор.",
                          "/static/audio/a2_l4_q8.mp3"),
                        q("translation", "Контрольный перевод A2: «Ты когда-нибудь разговаривал с носителем языка?»",
                          {"direction": "RU -> EN"},
                          "Have you ever spoken to a native speaker", 5,
                          "Вопрос о жизненном опыте: Have you ever + V3 (spoken)."),
                    ],
                },
            ],
            "comic": {
                "title": "📖 Глава II: Путь через Королевский Тракт",
                "frames": [
                    {"art": "🌲🐎", "bg": "#14532d", "speaker": "Разведчик", "speakerIcon": "🛡️", "text": "We traveled for three days and finally found a shelter safer than the old mill!", "bubblePos": "bubble-left"},
                    {"art": "🎒📜", "bg": "#1e293b", "speaker": "Вы", "speakerIcon": "⚔️", "text": "Have you ever seen the Stone Citadel before? Wait — I'll check the map right now!", "bubblePos": "bubble-right"},
                    {"art": "🗿⚡", "bg": "#31102f", "speaker": "Титан Времен", "speakerIcon": "🗿", "text": "Halt! Only those who master Past Simple and Present Perfect may pass!", "bubblePos": "bubble-left"},
                ],
            },
            "boss": {
                "boss_name": "Tense Titan",
                "boss_title": "Хранитель Королевского Тракта (A2)",
                "boss_emoji": "🗿",
                "hp_max": 3,
                "rounds": [
                    {"round": 1, "type": "choice", "prompt": "Атака! They ___ in Paris two summers ago.", "target_word": "Past Simple", "options": ["were", "have been", "are", "was"], "correct_answer": "were", "time_limit": 6.0},
                    {"round": 2, "type": "builder", "prompt": "Контратака! «Вы не обязаны платить сейчас»", "target_word": "Modal", "options": ["You", "do", "not", "have", "to", "pay", "now", "must"], "correct_answer": "You do not have to pay now", "time_limit": 7.5},
                    {"round": 3, "type": "choice", "prompt": "Финальный удар! She has ___ finished her task.", "target_word": "Present Perfect", "options": ["already", "yesterday", "ago", "last"], "correct_answer": "already", "time_limit": 5.5},
                ],
            },
        },

        # ==================================================================
        # LEVEL B1 — INTERMEDIATE
        # ==================================================================
        "B1": {
            "lessons": [
                {
                    "title": "Present Perfect vs Past Simple и длительность",
                    "description": "Тонкая граница между завершённым фактом в прошлом (when?) и опытом/результатом в настоящем (since/for).",
                    "theory_text": (
                        "- **Past Simple**: когда время закрыто (*in 2022, two hours ago, when I was a child*).\n"
                        "- **Present Perfect / Perfect Continuous**: когда период продолжается или важен результат сейчас (*since 2022, for five years, this week*)."
                    ),
                    "questions": [
                        q("choice", "Выберите верное время: My colleague ___ in Minsk since 2021, and she still loves it here.",
                          ["has lived", "lived", "is living", "lives"], "has lived", 2,
                          "Предлог «since» и связь с настоящим («still loves it») требуют Present Perfect."),
                        q("match", "Сопоставьте предлоги и наречия времени с нужной грамматикой:",
                          {"Since Monday": "Точка отсчёта (Perfect)", "For two hours": "Длительность (Perfect)", "Two hours ago": "Закрытое прошлое (Past)", "When I was ten": "Момент в прошлом (Past)"},
                          "Since Monday:Точка отсчёта (Perfect),For two hours:Длительность (Perfect),Two hours ago:Закрытое прошлое (Past),When I was ten:Момент в прошлом (Past)", 2,
                          "Наличие слова «ago» или придаточного с «when» в прошлом всегда переводит фразу в Past Simple."),
                        q("choice", "Найдите ошибку в диалоге и выберите верную реплику:",
                          ["I lost my wallet yesterday, and I haven't found it yet.", "I have lost my wallet yesterday, and I didn't find it yet.", "I lost my wallet yesterday, and I don't find it yet.", "I was losing my wallet yesterday, so I haven't found it."], "I lost my wallet yesterday, and I haven't found it yet.", 3,
                          "Первая часть привязана к «yesterday» (Past Simple: lost), а вторая отражает результат к текущему моменту («haven't found yet»)."),
                        q("builder", "Соберите предложение (дистракторов стало больше!): «Как долго ты изучаешь программирование на Python?»",
                          ["How", "long", "have", "you", "been", "learning", "Python", "did", "was", "learn", "since"], "How long have you been learning Python", 3,
                          "Для длительности процесса, продолжающегося до сих пор, используется Present Perfect Continuous."),
                        q("translation", "Переведите на английский: «Когда вы последний раз общались со своим наставником?»",
                          {"direction": "RU -> EN"},
                          "When did you last talk to your mentor", 4,
                          "Вопросы, начинающиеся с «When...?», в классическом английском строятся в Past Simple."),
                        q("qa", "Прочитайте выдержку из резюме и ответьте: «Does Daniel still work at BrightCode?»",
                          {
                              "passage": "Career Summary: Daniel joined BrightCode in 2020 as a junior tester. After working there for two years, he moved to CloudPeak in 2022, where he has been a senior backend engineer ever since.",
                              "choices": ["No, he moved to CloudPeak in 2022", "Yes, he has been there since 2020", "He left CloudPeak in 2022", "He is still a junior tester"]
                          },
                          "No, he moved to CloudPeak in 2022", 4,
                          "В CloudPeak он работает «ever since» (с 2022 по настоящее время), а BrightCode покинул."),
                        q("listening", "Прослушайте историю и запишите её дословно (12 слов):",
                          {"mode": "dictation", "voice": VOICES[0], "translation_ru": "Хотя он переехал в другой город в прошлом году, мы поддерживаем связь каждую неделю."},
                          "Although he moved to another city last year we have kept in touch every week", 4,
                          "Обратите внимание на переход от «moved ... last year» к «have kept in touch».",
                          "/static/audio/b1_l1_q7.mp3"),
                        q("listening", "Прослушайте аудиосообщение и выберите точный вывод:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[2],
                              "audio_script": "I have been waiting for the courier since noon, and nobody has called me back from the delivery office yet.",
                              "choices": ["Курьер ещё не приехал, ожидание длится с полудня", "Курьер приехал ровно в полдень", "Доставка перезвонила минуту назад", "Заказ был отменён вчера"]
                          },
                          "Курьер ещё не приехал, ожидание длится с полудня", 5,
                          "«Have been waiting ... since noon» и «nobody has called ... yet».",
                          "/static/audio/b1_l1_q8.mp3"),
                        q("translation", "Переведите на английский: «Это самый интересный проект, над которым я когда-либо работал»",
                          {"direction": "RU -> EN"},
                          "This is the most interesting project I have ever worked on", 5,
                          "После конструкции «This is the + превосходная степень» всегда используется Present Perfect с «ever»."),
                    ],
                },
                {
                    "title": "Условные предложения (Conditionals 0, 1, 2)",
                    "description": "Реальные закономерности, условия будущего (will) и гипотетические воображаемые ситуации (If I were..., I would...).",
                    "theory_text": (
                        "- **Zero Conditional**: факты природы (*If you heat water to 100°C, it boils.*)\n"
                        "- **First Conditional**: реальное будущее (*If it rains, we will stay inside.* — **без will в части if!**)\n"
                        "- **Second Conditional**: воображаемое настоящее (*If I had more time, I would learn Japanese.*)"
                    ),
                    "questions": [
                        q("choice", "Поймайте грамматическую ловушку! If the server ___ down tonight, our backup system will take over.",
                          ["goes", "will go", "went", "would go"], "goes", 2,
                          "В придаточном условии с «if» (1-й тип) будущее время «will» НЕ употребляется — ставим Present Simple («goes»)."),
                        q("match", "Сопоставьте условные фразы с их типом:",
                          {"If you freeze water, it turns to ice": "Zero Conditional (Факт)", "If she studies hard, she will pass": "First Conditional (Реально)", "If I knew his number, I would call him": "Second Conditional (Гипотеза)", "Unless you hurry, you will be late": "Unless = If not"},
                          "If you freeze water, it turns to ice:Zero Conditional (Факт),If she studies hard, she will pass:First Conditional (Реально),If I knew his number, I would call him:Second Conditional (Гипотеза),Unless you hurry, you will be late:Unless = If not", 2,
                          "«Unless» уже содержит отрицание («если не»), поэтому после него глагол стоит в утвердительной форме."),
                        q("choice", "Выберите верный совет в гипотетической ситуации: If I ___ you, I would back up the database first.",
                          ["were", "am", "will be", "would be"], "were", 3,
                          "Во 2-м типе условных предложений для совета принято использовать форму «If I were you»."),
                        q("builder", "Соберите предложение (дистракторы отсейте): «Если бы у нас было достаточно золота, мы бы наняли лучших стражей»",
                          ["If", "we", "had", "enough", "gold", "we", "would", "hire", "better", "guards", "have", "will", "hired"], "If we had enough gold we would hire better guards", 3,
                          "Схема 2-го типа: If + Past Simple (had), Subject + would + V1 (would hire)."),
                        q("translation", "Переведите на английский: «Если ты не сохранишь документ сейчас, ты потеряешь все изменения»",
                          {"direction": "RU -> EN", "hint": "Можно начать с Unless или If you don't..."},
                          "If you do not save the document now you will lose all changes", 4,
                          "В 1-м типе: If + Present Simple, главная часть + will + глагол."),
                        q("qa", "Прочитайте условие контракта и ответьте: «What happens if a student submits the task after Friday?»",
                          {
                              "passage": "Course Policy: Every lab report earns up to 100 points. If a student submits work on time, they receive full feedback. However, unless an extension is approved in advance, late submissions lose ten percent per day.",
                              "choices": ["They lose 10% per day unless approved in advance", "They receive bonus feedback", "They cannot submit anything at all", "They automatically get 100 points"]
                          },
                          "They lose 10% per day unless approved in advance", 4,
                          "Союз «unless» задаёт единственное исключение — заранее согласованная отсрочка."),
                        q("listening", "Прослушайте рассуждение и запишите фразу на английском:",
                          {"mode": "dictation", "voice": VOICES[1], "translation_ru": "Если бы мне не приходилось работать в эти выходные, я бы поехал к морю с друзьями."},
                          "If I did not have to work this weekend I would travel to the coast with my friends", 4,
                          "Отрицание во 2-м типе: «did not have to» + «would travel».",
                          "/static/audio/b1_l2_q7.mp3"),
                        q("listening", "Прослушайте диалог и определите, о чём договорились собеседники:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[3],
                              "audio_script": "If the weather clears up by three o'clock, we'll hold the workshop in the courtyard; otherwise, we'll move to room two hundred.",
                              "choices": ["При хорошей погоде проведут занятие во дворе, иначе — в аудитории 200", "Занятие отменят в любом случае", "Аудитория 200 закрыта до трёх часов", "Занятие точно перенесено на завтра"]
                          },
                          "При хорошей погоде проведут занятие во дворе, иначе — в аудитории 200", 5,
                          "Слово «otherwise» вводит альтернативный сценарий первого условного наклонения.",
                          "/static/audio/b1_l2_q8.mp3"),
                        q("translation", "Переведите на английский: «Что бы ты изменил в этом приложении, если бы стал его автором?»",
                          {"direction": "RU -> EN"},
                          "What would you change in this application if you became its author", 5,
                          "Вопросительная форма 2-го типа: What would you + V1 if + Past Simple?"),
                    ],
                },
                {
                    "title": "Пассивный залог (Passive Voice) и технологии",
                    "description": "Фокус на действии и объекте (be + V3), пассив в разных временах, предлоги by (кем) и with (чем).",
                    "theory_text": (
                        "Пассивный залог: **be (в нужном времени) + V3**:\n"
                        "- Present: *The data is encrypted automatically.*\n"
                        "- Past: *This bridge was built in 1890.*\n"
                        "- Future / Modal: *The bug will be fixed tomorrow. The rule must be followed.*"
                    ),
                    "questions": [
                        q("choice", "Выберите верную пассивную конструкцию: Every night, all user backups ___ safely on two independent servers.",
                          ["are stored", "stored", "are storing", "have store"], "are stored", 2,
                          "Бэкапы хранятся сами собой? Нет, их хранят — значит пассив: «are stored»."),
                        q("match", "Сопоставьте активные и пассивные формы времени:",
                          {"Writes": "Is written", "Wrote": "Was written", "Will write": "Will be written", "Has written": "Has been written"},
                          "Writes:Is written,Wrote:Was written,Will write:Will be written,Has written:Has been written", 2,
                          "Во всех временах меняется только вспомогательный глагол «be», а причастие «written» (V3) остаётся неизменным."),
                        q("choice", "Выберите правильный предлог агента и инструмента: The portrait was painted ___ a local artist ___ a thin brush.",
                          ["by / with", "with / by", "from / by", "by / from"], "by / with", 3,
                          "Исполнитель действия вводится предлогом «by», а инструмент (кисть) — предлогом «with»."),
                        q("builder", "Соберите предложение (будьте внимательны к лишним словам): «Эта новая функция была протестирована нашей командой вчера»",
                          ["This", "new", "feature", "was", "tested", "by", "our", "team", "yesterday", "were", "testing", "with"], "This new feature was tested by our team yesterday", 3,
                          "Единственное число «feature» + прошлое время «yesterday» = «was tested by»."),
                        q("translation", "Переведите на английский в пассиве: «Дверь таверны нельзя открывать после полуночи»",
                          {"direction": "RU -> EN", "hint": "Используйте must not be + V3"},
                          "The tavern door must not be opened after midnight", 4,
                          "Модальный глагол в пассиве строится по схеме: modal + (not) + be + V3."),
                        q("qa", "Прочитайте технический отчёт и ответьте: «How is user privacy protected?»",
                          {
                              "passage": "Security Bulletin: Earlier this week, a minor flaw was discovered in the login module. Within two hours, the issue was patched by our engineers. Today, all passwords are hashed with bcrypt before being saved.",
                              "choices": ["Passwords are hashed with bcrypt before saving", "Engineers delete all user accounts", "Passwords are stored as plain text", "The login module is permanently disabled"]
                          },
                          "Passwords are hashed with bcrypt before saving", 4,
                          "В отчёте указано: «all passwords are hashed with bcrypt before being saved»."),
                        q("listening", "Прослушайте новостную сводку и запишите предложение:",
                          {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Окончательные результаты конкурса будут объявлены завтра утром в прямом эфире."},
                          "The final results of the competition will be announced live tomorrow morning", 4,
                          "Будущее время в пассивном залоге: «will be announced».",
                          "/static/audio/b1_l3_q7.mp3"),
                        q("listening", "Прослушайте комментарий архитектора и выберите верный факт:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[0],
                              "audio_script": "Although the stone tower was damaged during the storm last autumn, it has already been completely restored using traditional materials.",
                              "choices": ["Башню повредило штормом, но её уже полностью восстановили", "Башню снесут следующей осенью", "Реставрация ещё не начиналась", "Использовались только пластиковые панели"]
                          },
                          "Башню повредило штормом, но её уже полностью восстановили", 5,
                          "«Was damaged» (была повреждена) -> «has already been completely restored» (уже восстановлена).",
                          "/static/audio/b1_l3_q8.mp3"),
                        q("translation", "Переведите на английский: «Этот древний манускрипт переводят на русский язык прямо сейчас»",
                          {"direction": "RU -> EN", "hint": "Present Continuous Passive: is being + V3"},
                          "This ancient manuscript is being translated into Russian right now", 5,
                          "Длительный пассив прямо сейчас строится как «is being + V3 (translated)»."),
                    ],
                },
                {
                    "title": "Фразовые глаголы и выражение мнения",
                    "description": "Ключевые фразовые глаголы (give up, figure out, look forward to, put off), герундий после предлогов и дискуссия.",
                    "theory_text": (
                        "После фразовых глаголов с предлогами (включая **look forward to**!) используется **герундий (V-ing)**:\n"
                        "*I am looking forward to meeting you.* (НЕ *to meet*!)\n"
                        "- **figure out** — разобраться, понять\n"
                        "- **put off** — отложить на потом\n"
                        "- **give up** — сдаться / бросить"
                    ),
                    "questions": [
                        q("choice", "Выберите верное окончание: Don't ___! With a bit more practice, you will solve this riddle.",
                          ["give up", "give off", "give in to", "put out"], "give up", 2,
                          "«Give up» означает «сдаваться» или «бросать начатое»."),
                        q("match", "Сопоставьте фразовые глаголы с их значением:",
                          {"Figure out": "Разобраться, выяснить", "Put off": "Отложить на потом", "Carry on": "Продолжать", "Turn down": "Отклонить, убавить"},
                          "Figure out:Разобраться, выяснить,Put off:Отложить на потом,Carry on:Продолжать,Turn down:Отклонить, убавить", 2,
                          "Эти четыре фразовых глагола постоянно встречаются в деловой и повседневной речи B1."),
                        q("choice", "Внимание на коварное «to»! We are really looking forward to ___ your final presentation.",
                          ["seeing", "see", "saw", "be see"], "seeing", 3,
                          "В выражении «look forward to» слово «to» — предлог, поэтому далее ставится герундий «seeing»."),
                        q("builder", "Соберите предложение (дистракторы присутствуют): «Нам пришлось отложить поездку из-за сильной бури»",
                          ["We", "had", "to", "put", "off", "the", "journey", "because", "of", "the", "storm", "on", "away", "putting"], "We had to put off the journey because of the storm", 3,
                          "«Had to put off» (пришлось отложить) + «because of» (из-за существительного)."),
                        q("translation", "Переведите на английский: «На мой взгляд, регулярная практика гораздо эффективнее зубрёжки»",
                          {"direction": "RU -> EN", "hint": "In my opinion, regular practice..."},
                          "In my opinion regular practice is much more effective than cramming", 4,
                          "Вводная конструкция «In my opinion» отделяется запятой."),
                        q("qa", "Прочитайте переписку и ответьте: «What did Elena finally figure out?»",
                          {
                              "passage": "Elena: I almost gave up on fixing the audio player! After three hours of debugging, I figured out that the microphone driver had turned off automatically after the update.",
                              "choices": ["That the microphone driver had turned off automatically", "That she needs to buy new speakers", "That the server was offline", "That the update was cancelled"]
                          },
                          "That the microphone driver had turned off automatically", 4,
                          "После слов «I figured out that...» указана найденная причина."),
                        q("listening", "Прослушайте реплику и запишите её точно:",
                          {"mode": "dictation", "voice": VOICES[0], "translation_ru": "Наконец мы разобрались, как настроить эту систему без лишних ошибок."},
                          "We have finally figured out how to set up this system without extra errors", 4,
                          "Два фразовых глагола подряд: «figured out» (разобрались) и «set up» (настроить).",
                          "/static/audio/b1_l4_q7.mp3"),
                        q("listening", "Прослушайте совет коллеги и выберите его главную мысль:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[1],
                              "audio_script": "Whenever you come across an unfamiliar idiom, write it down right away instead of putting it off until tomorrow.",
                              "choices": ["Записывайте незнакомую идиому сразу, не откладывая на завтра", "Не тратьте время на идиомы вообще", "Откладывайте повторение слов на выходные", "Удаляйте сложные фразы из словаря"]
                          },
                          "Записывайте незнакомую идиому сразу, не откладывая на завтра", 5,
                          "Фразовые глаголы «come across» (наткнуться) и «put off» (отложить).",
                          "/static/audio/b1_l4_q8.mp3"),
                        q("translation", "Контрольный перевод B1: «Я с нетерпением жду начала нашего осеннего курса»",
                          {"direction": "RU -> EN", "hint": "Используйте look forward to + V-ing"},
                          "I am looking forward to starting our autumn course", 5,
                          "После «looking forward to» обязательно ставим форму на -ing («starting»)."),
                    ],
                },
            ],
            "comic": {
                "title": "📖 Глава III: Секреты Каменной Цитадели",
                "frames": [
                    {"art": "🏰🗝️", "bg": "#1e293b", "speaker": "Страж", "speakerIcon": "⚔️", "text": "Look! The ancient gate has been sealed by magic since the last eclipse.", "bubblePos": "bubble-left"},
                    {"art": "🔮✨", "bg": "#312e81", "speaker": "Вы", "speakerIcon": "🧙‍♂️", "text": "If we figure out the riddle quickly, the gate will open before midnight!", "bubblePos": "bubble-right"},
                    {"art": "👻⚡", "bg": "#1f1224", "speaker": "Теневой Владыка", "speakerIcon": "👻", "text": "I have been waiting for worthy challengers. Show me your Conditionals and Passive Voice!", "bubblePos": "bubble-left"},
                ],
            },
            "boss": {
                "boss_name": "Shadow Overlord",
                "boss_title": "Повелитель Каменной Цитадели (B1)",
                "boss_emoji": "👻",
                "hp_max": 3,
                "rounds": [
                    {"round": 1, "type": "choice", "prompt": "Теневой выпад! If she ___ early tomorrow, we will start at 8.", "target_word": "1st Conditional", "options": ["arrives", "will arrive", "arrived", "would arrive"], "correct_answer": "arrives", "time_limit": 6.0},
                    {"round": 2, "type": "builder", "prompt": "Щит! «Замок был построен два века назад»", "target_word": "Passive", "options": ["The", "castle", "was", "built", "two", "centuries", "ago", "were", "build"], "correct_answer": "The castle was built two centuries ago", "time_limit": 7.5},
                    {"round": 3, "type": "choice", "prompt": "Финальный удар! I am looking forward to ___ you again.", "target_word": "Gerund", "options": ["meeting", "meet", "met", "be meet"], "correct_answer": "meeting", "time_limit": 5.5},
                ],
            },
        },

        # ==================================================================
        # LEVEL B2 — UPPER-INTERMEDIATE
        # ==================================================================
        "B2": {
            "lessons": [
                {
                    "title": "Third & Mixed Conditionals (Сожаления и альтернативы)",
                    "description": "Нереальное прошлое (If I had known..., I would have...), смешанные условия и альтернативы без if (Provided that, Supposing).",
                    "theory_text": (
                        "- **Third Conditional** (нереальное прошлое): *If we had left earlier, we wouldn't have missed the ferry.*\n"
                        "- **Mixed Conditional** (прошлое условие -> результат в настоящем): *If I had taken that job, I would be living in Vienna now.*\n"
                        "- Усиления: **Had I known...** (инверсия без if)."
                    ),
                    "questions": [
                        q("choice", "Выберите верную форму для сожаления о прошлом: If they had checked the logs earlier, they ___ the crash.",
                          ["would have prevented", "would prevent", "prevented", "will have prevented"], "would have prevented", 2,
                          "3-й тип условного наклонения (оба события в прошлом): would have + V3."),
                        q("match", "Сопоставьте союзы условных предложений с их оттенками:",
                          {"Provided that": "При условии что", "As long as": "Пока / если только", "In case": "На случай если", "Otherwise": "Иначе, в противном случае"},
                          "Provided that:При условии что,As long as:Пока / если только,In case:На случай если,Otherwise:Иначе, в противном случае", 2,
                          "Эти союзы придают речи уровень B2 и заменяют однообразное «if»."),
                        q("choice", "Смешанное условие (прошлое -> сейчас): If Marcus hadn't wasted his savings last year, he ___ debt-free today.",
                          ["would be", "would have been", "is", "had been"], "would be", 3,
                          "Причина в прошлом (hadn't wasted), а следствие актуально сейчас (today) -> «would be»."),
                        q("builder", "Соберите фразу (4 дистрактора!): «Если бы я знал об этом заранее, я бы не подписал договор»",
                          ["If", "I", "had", "known", "about", "it", "beforehand", "I", "would", "not", "have", "signed", "wouldn't", "knew", "sign", "will"], "If I had known about it beforehand I would not have signed", 4,
                          "Классический 3rd Conditional: If + had + V3, would not have + V3."),
                        q("translation", "Переведите на английский: «На твоём месте я бы взял зонт на случай, если пойдёт дождь»",
                          {"direction": "RU -> EN", "hint": "Используйте in case + Present Simple"},
                          "If I were you I would take an umbrella in case it rains", 4,
                          "После «in case» в значении предосторожности используется Present Simple («it rains»), а не «will rain»."),
                        q("qa", "Прочитайте анализ инцидента и ответьте: «What would be true today if the team had automated tests earlier?»",
                          {
                              "passage": "Post-Mortem Review: Had the engineering team written automated API tests in January, the billing bug would never have reached production in March, and developers wouldn't be spending this entire weekend fixing legacy records.",
                              "choices": ["Developers wouldn't be spending the weekend fixing legacy records", "The billing bug would happen in January", "Automated tests failed in March", "The team wouldn't have a production server"]
                          },
                          "Developers wouldn't be spending the weekend fixing legacy records", 4,
                          "Смешанное условие: причина в январе влияет на то, что происходит в эти выходные."),
                        q("listening", "Прослушайте монолог и запишите предложение без ошибок:",
                          {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Если бы мы более тщательно протестировали систему перед запуском, клиенты бы не столкнулись с задержками."},
                          "If we had tested the system more thoroughly before launch customers would not have faced delays", 4,
                          "Обратите внимание на наречие «thoroughly» (тщательно) и форму «would not have faced».",
                          "/static/audio/b2_l1_q7.mp3"),
                        q("listening", "Прослушайте рассуждение и определите правильный сценарий:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[0],
                              "audio_script": "Had she accepted the scholarship in Prague five years ago, she would probably be speaking fluent Czech by now.",
                              "choices": ["Она отказалась от стипендии 5 лет назад и сейчас не говорит бегло по-чешски", "Она сейчас учится в Праге", "Она отказалась от стипендии, но бегло знает чешский", "Стипендию отменили в этом году"]
                          },
                          "Она отказалась от стипендии 5 лет назад и сейчас не говорит бегло по-чешски", 5,
                          "Инверсия «Had she accepted» (= If she had accepted) описывает нереальное прошлое.",
                          "/static/audio/b2_l1_q8.mp3"),
                        q("translation", "Переведите на английский: «При условии, что ты сохранишь спокойствие, переговоры пройдут гладко»",
                          {"direction": "RU -> EN"},
                          "Provided that you stay calm the negotiations will go smoothly", 5,
                          "«Negotiations» (переговоры) в английском языке всегда во множественном числе."),
                    ],
                },
                {
                    "title": "Инверсия, эмфаза и формальный стиль",
                    "description": "Стилистическая инверсия с отрицательными наречиями (Never have I..., Not only did..., Little did he know...).",
                    "theory_text": (
                        "Когда предложение начинается с ограничительного или отрицательного выражения, порядок слов становится вопросительным (**вспомогательный глагол + подлежащее**):\n"
                        "- **Never have I seen** such dedication.\n"
                        "- **Not only did she finish** on time, **but she also** helped others.\n"
                        "- **Rarely do we encounter** such an honest merchant."
                    ),
                    "questions": [
                        q("choice", "Выберите верную инверсию: Never ___ a more challenging puzzle in this guild!",
                          ["have I encountered", "I have encountered", "did I encountered", "I encountered"], "have I encountered", 3,
                          "После «Never» в начале предложения вспомогательный глагол «have» выходит перед «I»."),
                        q("match", "Сопоставьте инверсионные зачины с их русским эквивалентом:",
                          {"Not only did he...": "Мало того что он...", "Little did they know...": "Они и не подозревали...", "Seldom have we seen...": "Редко мы видели...", "No sooner had I arrived...": "Не успел я прийти..."},
                          "Not only did he...:Мало того что он...,Little did they know...:Они и не подозревали...,Seldom have we seen...:Редко мы видели...,No sooner had I arrived...:Не успел я прийти...", 2,
                          "Инверсия придаёт речи выразительность и академический вес уровня B2–C1."),
                        q("choice", "Завершите парный союз: No sooner had the lecture begun ___ the fire alarm went off.",
                          ["than", "when", "then", "that"], "than", 3,
                          "Устойчивая пара — «No sooner ... than» (в отличие от «Hardly ... when»)."),
                        q("builder", "Соберите предложение с инверсией (уберите лишние слова): «Лишь после разговора с ним мы осознали правду»",
                          ["Only", "after", "talking", "to", "him", "did", "we", "realize", "the", "truth", "realized", "we did", "were"], "Only after talking to him did we realize the truth", 4,
                          "Инверсия («did we realize») происходит во второй (главной) части предложения после «Only after...»."),
                        q("translation", "Переведите с инверсией: «Редко кому удаётся решить эту задачу с первой попытки»",
                          {"direction": "RU -> EN", "hint": "Начните с Rarely does anyone..."},
                          "Rarely does anyone manage to solve this problem on the first attempt", 4,
                          "После «Rarely» в начале ставим вспомогательный глагол «does» перед подлежащим «anyone»."),
                        q("qa", "Прочитайте отрывок хроники и ответьте: «What surprised the researchers?»",
                          {
                              "passage": "Archive Note: Little did the archaeologists suspect that beneath the dusty floor of the tavern lay a network of Roman tunnels. Not only were the tunnels intact, but they also contained sealed amphorae.",
                              "choices": ["Intact Roman tunnels with sealed amphorae lay beneath the tavern", "The tavern floor collapsed during rain", "The amphorae were completely empty", "The tunnels had already been looted"]
                          },
                          "Intact Roman tunnels with sealed amphorae lay beneath the tavern", 4,
                          "«Little did they suspect» подчёркивает полную неожиданность находки."),
                        q("listening", "Прослушайте фразу с эмфатической инверсией и запишите её:",
                          {"mode": "dictation", "voice": VOICES[3], "translation_ru": "Мало того что она перевела весь документ, так ещё и обнаружила три скрытые ошибки."},
                          "Not only did she translate the entire document but she also spotted three hidden errors", 5,
                          "В первой части инверсия «did she translate», во второй порядок слов прямой.",
                          "/static/audio/b2_l2_q7.mp3"),
                        q("listening", "Прослушайте новостной репортаж и выберите точный смысл:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[1],
                              "audio_script": "Under no circumstances should confidential client records be shared on an unencrypted public network.",
                              "choices": ["Ни при каких обстоятельствах нельзя передавать данные клиентов по открытой сети", "Данные можно передавать только по ночам", "Клиенты сами решают, шифровать ли сеть", "Открытая сеть безопаснее шифрования"]
                          },
                          "Ни при каких обстоятельствах нельзя передавать данные клиентов по открытой сети", 5,
                          "«Under no circumstances should ... be shared» — строжайший запрет с инверсией.",
                          "/static/audio/b2_l2_q8.mp3"),
                        q("translation", "Переведите на английский: «Не успели мы закрыть дверь, как пошёл проливной дождь»",
                          {"direction": "RU -> EN", "hint": "Начните с Hardly had we... when..."},
                          "Hardly had we closed the door when heavy rain started", 5,
                          "Конструкция «Hardly had + Subject + V3 + when + Past Simple»."),
                    ],
                },
                {
                    "title": "Деловой английский, идиомы и переговоры",
                    "description": "Профессиональная коммуникация, деловая переписка, идиомы (cut corners, on the same page, touch base, call it a day).",
                    "theory_text": (
                        "Популярные бизнес-идиомы уровня B2:\n"
                        "- **get on the same page** — прийти к единому пониманию\n"
                        "- **cut corners** — экономить в ущерб качеству, халтурить\n"
                        "- **meet the deadline** — уложиться в срок\n"
                        "- **think outside the box** — мыслить нестандартно"
                    ),
                    "questions": [
                        q("choice", "Выберите подходящую идиому: If we ___ on security testing just to ship early, we'll regret it later.",
                          ["cut corners", "call it a day", "hit the sack", "break a leg"], "cut corners", 2,
                          "«Cut corners» означает срезать углы / экономить на качестве ради скорости."),
                        q("match", "Сопоставьте деловые идиомы с их значением:",
                          {"On the same page": "На одной волне / согласны", "Touch base": "Связаться, сверить статус", "Call it a day": "Завершить работу на сегодня", "By the book": "Строго по правилам"},
                          "On the same page:На одной волне / согласны,Touch base:Связаться, сверить статус,Call it a day:Завершить работу на сегодня,By the book:Строго по правилам", 2,
                          "Эти идиомы звучат естественно в международных IT-командах и на собеседованиях."),
                        q("choice", "Выберите наиболее корректную фразу для делового письма:",
                          ["I would appreciate it if you could send the revised proposal by Friday.", "Send me the new proposal until Friday, thanks.", "I want that you send proposal at Friday.", "Could you sending the proposal till Friday?"], "I would appreciate it if you could send the revised proposal by Friday.", 3,
                          "Конструкция «I would appreciate it if you could...» + «by Friday» (к пятнице)."),
                        q("builder", "Соберите реплику для митинга (отсейте дистракторы): «Давайте убедимся, что все мы понимаем цели одинаково, прежде чем продолжить»",
                          ["Let's", "make", "sure", "we", "are", "all", "on", "the", "same", "page", "before", "proceeding", "proceed", "at", "one"], "Let's make sure we are all on the same page before proceeding", 4,
                          "После предлога «before» глагол ставится в -ing форму («proceeding»)."),
                        q("translation", "Переведите на английский: «Команда уложилась в жёсткий дедлайн без потери качества»",
                          {"direction": "RU -> EN"},
                          "The team met the tight deadline without compromising quality", 4,
                          "Устойчивые коллокации: «meet a tight deadline» и «compromise quality»."),
                        q("qa", "Прочитайте письмо менеджера и ответьте: «What is the main purpose of Laura's email?»",
                          {
                              "passage": "Hi Team, Following yesterday's client call, we need to postpone the marketing campaign until next Tuesday so QA can resolve two payment bugs. Please reach out if anything remains unclear. Best, Laura.",
                              "choices": ["To delay the campaign until Tuesday for bug fixes", "To cancel the client contract permanently", "To congratulate the QA team on finishing early", "To schedule a call for yesterday"]
                          },
                          "To delay the campaign until Tuesday for bug fixes", 4,
                          "Ключевой глагол «postpone» (перенести/отложить) ради исправления багов."),
                        q("listening", "Прослушайте фрагмент делового созвона и запишите его:",
                          {"mode": "dictation", "voice": VOICES[0], "translation_ru": "Давайте вернёмся к этому вопросу в понедельник, когда у нас будут точные цифры от аналитиков."},
                          "Let us revisit this topic on Monday once we have accurate figures from the analysts", 4,
                          "Союз «once» здесь выступает в значении «как только».",
                          "/static/audio/b2_l3_q7.mp3"),
                        q("listening", "Прослушайте отзыв руководителя и выберите его позицию:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[2],
                              "audio_script": "Although the new interface looks sleek, we simply cannot afford to overlook accessibility for keyboard users.",
                              "choices": ["Несмотря на красивый интерфейс, нельзя игнорировать доступность с клавиатуры", "Интерфейс выглядит устаревшим и некрасивым", "Пользователям клавиатуры не нужна поддержка", "Дизайн уже полностью готов к релизу"]
                          },
                          "Несмотря на красивый интерфейс, нельзя игнорировать доступность с клавиатуры", 5,
                          "Глагол «overlook» означает «упустить из виду, проигнорировать».",
                          "/static/audio/b2_l3_q8.mp3"),
                        q("translation", "Переведите на английский: «Я буду признателен, если вы рассмотрите наше предложение в ближайшее время»",
                          {"direction": "RU -> EN"},
                          "I would appreciate it if you could consider our proposal at your earliest convenience", 5,
                          "Классическая деловая формула «at your earliest convenience» (в ближайшее удобное время)."),
                    ],
                },
                {
                    "title": "Академическое чтение, косвенная речь и модальные догадки",
                    "description": "Модальные глаголы вероятности в прошлом (must have been, can't have done), согласование времён в Reported Speech и аргументация.",
                    "theory_text": (
                        "Уверенность в прошлом (**Modal + have + V3**):\n"
                        "- **must have V3** — наверняка / должно быть (95% уверенности)\n"
                        "- **can't / couldn't have V3** — не может быть, чтобы...\n"
                        "- **might / could have V3** — возможно, произошло.\n\n"
                        "В косвенной речи при глаголе в прошлом (*He said...*) время сдвигается на шаг назад."
                    ),
                    "questions": [
                        q("choice", "Сделайте логический вывод о прошлом: The streets are completely flooded — it ___ heavily all night!",
                          ["must have rained", "can't have rained", "should rain", "must rain"], "must have rained", 2,
                          "Улицы затоплены сейчас -> логический вывод о прошлом: «must have rained»."),
                        q("match", "Сопоставьте фразы косвенной речи и логических выводов:",
                          {"He must have forgotten": "Он наверняка забыл", "She can't have said that": "Не может быть, чтобы она это сказала", "They might have left early": "Возможно, они ушли рано", "You shouldn't have worried": "Тебе не стоило волноваться"},
                          "He must have forgotten:Он наверняка забыл,She can't have said that:Не может быть, чтобы она это сказала,They might have left early:Возможно, они ушли рано,You shouldn't have worried:Тебе не стоило волноваться", 3,
                          "Модель «modal + have + V3» всегда обращена в прошлое."),
                        q("choice", "Переведите прямую речь в косвенную: «I will finish the report tomorrow,» Clara promised. -> Clara promised that she ___ the report the next day.",
                          ["would finish", "will finish", "finished", "had finish"], "would finish", 3,
                          "По правилу согласования времён «will» в косвенной речи превращается в «would»."),
                        q("builder", "Соберите предложение (дистракторы отбросьте): «Преподаватель спросил меня, читал ли я ту научную статью»",
                          ["The", "professor", "asked", "me", "whether", "I", "had", "read", "that", "research", "paper", "did", "have", "what"], "The professor asked me whether I had read that research paper", 4,
                          "Косвенный общий вопрос вводится союзом «if / whether» с прямым порядком слов."),
                        q("translation", "Переведите на английский: «Не может быть, чтобы он потерял ключи в собственном доме»",
                          {"direction": "RU -> EN", "hint": "Используйте can't have + V3"},
                          "He cannot have lost the keys inside his own house", 4,
                          "Уверенное отрицание предположения о прошлом — только «can't have / cannot have + V3» (НЕ mustn't have!)."),
                        q("qa", "Прочитайте научный абзац и выберите верный тезис: «What does the author conclude about bilingualism?»",
                          {
                              "passage": "Academic Abstract: Early studies claimed that learning two languages simultaneously might confuse young children. However, modern neuroimaging indicates that bilingual speakers consistently outperform monolinguals in tasks requiring cognitive flexibility and rapid attention switching.",
                              "choices": ["Bilinguals tend to excel at cognitive flexibility and switching attention", "Learning two languages confuses young children", "Monolinguals have better neuroimaging results", "Modern studies agree with early claims"]
                          },
                          "Bilinguals tend to excel at cognitive flexibility and switching attention", 4,
                          "Слово «However» вводит опровержение старой теории и современный вывод."),
                        q("listening", "Прослушайте высказывание и запишите его дословно:",
                          {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Курьер, должно быть, оставил посылку у соседа, потому что в офисе никого не было."},
                          "The courier must have left the parcel with a neighbor because nobody was in the office", 5,
                          "Логическое предположение о прошлом («must have left»).",
                          "/static/audio/b2_l4_q7.mp3"),
                        q("listening", "Прослушайте фрагмент лекции и определите её ключевой вывод:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[3],
                              "audio_script": "Critics argued that remote learning would isolate students, yet data demonstrates that well-designed interactive platforms actually increase peer collaboration.",
                              "choices": ["Хорошо спроектированные платформы усиливают сотрудничество студентов", "Дистанционное обучение всегда изолирует студентов", "Критики оказались полностью правы", "Данные опровергают эффективность интерактивных платформ"]
                          },
                          "Хорошо спроектированные платформы усиливают сотрудничество студентов", 5,
                          "Союз «yet» противопоставляет мнение критиков фактическим данным.",
                          "/static/audio/b2_l4_q8.mp3"),
                        q("translation", "Контрольный перевод B2: «Тебе не следовало отправлять письмо, не перечитав его дважды»",
                          {"direction": "RU -> EN", "hint": "Используйте shouldn't have + V3"},
                          "You should not have sent the email without reading it twice", 5,
                          "Упрёк о прошлом: «should not have sent» + предлог «without» + герундий «reading»."),
                    ],
                },
            ],
            "comic": {
                "title": "📖 Глава IV: Тронный Зал и Хроно-Дракон",
                "frames": [
                    {"art": "👑🕰️", "bg": "#451a03", "speaker": "Архивариус", "speakerIcon": "📜", "text": "Had you arrived an hour earlier, you would have met the Council before the storm!", "bubblePos": "bubble-left"},
                    {"art": "💼✨", "bg": "#1e1b4b", "speaker": "Вы", "speakerIcon": "⚔️", "text": "Never have I seen a finer hall. Let's make sure we're on the same page before facing the dragon!", "bubblePos": "bubble-right"},
                    {"art": "🐉🔥", "bg": "#450a0a", "speaker": "Хроно-Дракон", "speakerIcon": "🐉", "text": "Show me your Mixed Conditionals and Business Idioms, mortal!", "bubblePos": "bubble-left"},
                ],
            },
            "boss": {
                "boss_name": "Chrono Dragon",
                "boss_title": "Повелитель Тронного Зала (B2)",
                "boss_emoji": "🐉",
                "hp_max": 3,
                "rounds": [
                    {"round": 1, "type": "choice", "prompt": "Огненная атака! Never ___ such an intricate clockwork!", "target_word": "Inversion", "options": ["have I seen", "I have seen", "did I saw", "seen I have"], "correct_answer": "have I seen", "time_limit": 5.5},
                    {"round": 2, "type": "builder", "prompt": "Щит! «Если бы я знал, я бы помог тебе»", "target_word": "3rd Conditional", "options": ["If", "I", "had", "known", "I", "would", "have", "helped", "you", "knew", "will"], "correct_answer": "If I had known I would have helped you", "time_limit": 7.5},
                    {"round": 3, "type": "choice", "prompt": "Финальный удар! She ___ have forgotten — she wrote it down twice!", "target_word": "Modal deduction", "options": ["can't", "mustn't", "won't", "didn't"], "correct_answer": "can't", "time_limit": 5.5},
                ],
            },
        },

        # ==================================================================
        # LEVEL C1 — ADVANCED
        # ==================================================================
        "C1": {
            "lessons": [
                {
                    "title": "Cleft Sentences & Эмфатические конструкции",
                    "description": "Расщеплённые предложения (It was ... who/that, What I really appreciate is...), перефразирование и акцентирование смысла.",
                    "theory_text": (
                        "**Cleft sentences** выделяют ключевую часть мысли:\n"
                        "- **It-cleft**: *It was her calm attitude that saved the negotiation.*\n"
                        "- **Wh-cleft**: *What truly matters is consistency, not speed.*\n"
                        "- **All (that)**: *All we need is a reliable connection.*"
                    ),
                    "questions": [
                        q("choice", "Выберите грамматически точную расщеплённую конструкцию: ___ really struck me was how effortlessly she handled the critique.",
                          ["What", "That", "Which", "It"], "What", 3,
                          "В Wh-cleft в начале предложения используется местоимение «What» (= то, что)."),
                        q("match", "Сопоставьте продвинутые конструкции акцента с их функцией:",
                          {"It was John who called": "Выделение субъекта", "What I need is rest": "Фокус на потребности", "All she did was smile": "Подчёркивание простоты действия", "The reason why I left": "Акцент на причине"},
                          "It was John who called:Выделение субъекта,What I need is rest:Фокус на потребности,All she did was smile:Подчёркивание простоты действия,The reason why I left:Акцент на причине", 3,
                          "После «All she did was...» инфинитив может употребляться без «to»."),
                        q("choice", "Выберите верное продолжение эмфазы: It wasn't until midnight ___ the deployment finally succeeded.",
                          ["that", "when", "which", "what"], "that", 3,
                          "В структуре «It wasn't until ...» всегда используется союз «that», а не «when»!"),
                        q("builder", "Соберите предложение (4 дистрактора!): «Что действительно отличает профессионала, так это внимание к деталям»",
                          ["What", "truly", "sets", "a", "professional", "apart", "is", "attention", "to", "detail", "that", "which", "are", "for"], "What truly sets a professional apart is attention to detail", 4,
                          "Коллокация «set someone apart» (выделять среди других) + «attention to detail»."),
                        q("translation", "Переведите с использованием Cleft-конструкции: «Именно прозрачность кода позволила нам найти ошибку за минуты»",
                          {"direction": "RU -> EN", "hint": "Начните с It was code clarity that..."},
                          "It was the clarity of the code that allowed us to spot the bug in minutes", 4,
                          "It-cleft конструкция фокусирует внимание на причине успеха."),
                        q("qa", "Прочитайте эссе и определите, что автор считает решающим фактором: «What does the essay identify as the decisive factor?»",
                          {
                              "passage": "Editorial: Many attribute the city's revival to tax incentives alone. Yet, it was the sustained investment in public transit and neighborhood libraries that ultimately transformed civic engagement.",
                              "choices": ["Sustained investment in public transit and libraries", "Tax incentives alone", "New highway construction", "Private banking reforms"]
                          },
                          "Sustained investment in public transit and libraries", 4,
                          "Конструкция «it was ... that» прямо указывает на подлинную причину изменений."),
                        q("listening", "Прослушайте фразу с расщеплённым акцентом и запишите её:",
                          {"mode": "dictation", "voice": VOICES[1], "translation_ru": "Всё, что нам требуется для завершения этого этапа, — это немного больше терпения и слаженности."},
                          "All we need to complete this stage is a little more patience and coordination", 4,
                          "Обратите внимание на единственное число связки «is» после «All we need».",
                          "/static/audio/c1_l1_q7.mp3"),
                        q("listening", "Прослушайте интервью и выберите точный смысл высказывания:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[3],
                              "audio_script": "What frustrated the research panel wasn't the lack of funding, but rather the sheer inconsistency of the submitted datasets.",
                              "choices": ["Комиссию расстроила противоречивость данных, а не нехватка средств", "Комиссия отклонила проект из-за дефицита бюджета", "Все наборы данных были идеально согласованы", "Финансирование прекратили до начала работы"]
                          },
                          "Комиссию расстроила противоречивость данных, а не нехватка средств", 5,
                          "Слово «sheer» усиливает существительное «inconsistency» (вопиющая непоследовательность).",
                          "/static/audio/c1_l1_q8.mp3"),
                        q("translation", "Переведите на английский (через It wasn't until...): «Лишь услышав запись во второй раз, он уловил скрытую иронию»",
                          {"direction": "RU -> EN"},
                          "It was not until he heard the recording a second time that he caught the subtle irony", 5,
                          "Связка «It was not until ... that ...» — классический маркер уровня C1."),
                    ],
                },
                {
                    "title": "Subjunctive, причастные обороты и каузатив",
                    "description": "Сослагательное наклонение (insist that he be...), Participle Clauses (Having finished...), каузатив (have something done).",
                    "theory_text": (
                        "- **Subjunctive** после *insist, demand, recommend, vital*: голый инфинитив (*The board insisted that the policy **be** reviewed immediately.*)\n"
                        "- **Participle Clause**: *Having analyzed the risks, we adjusted the schedule.*\n"
                        "- **Causative**: *I had my car serviced* (мне обслужили машину)."
                    ),
                    "questions": [
                        q("choice", "Выберите форму Subjunctive: The committee recommended that every applicant ___ a written sample beforehand.",
                          ["submit", "submits", "submitted", "to submit"], "submit", 3,
                          "После глаголов рекомендации (recommend, insist, suggest) в формальном стиле идёт голый инфинитив (submit без -s)."),
                        q("match", "Сопоставьте причастные и каузативные обороты со смыслом:",
                          {"Having signed the contract": "Подписав контракт", "Written in haste": "Написанный в спешке", "Had my portrait painted": "Заказал свой портрет", "Were it not for you": "Если бы не вы"},
                          "Having signed the contract:Подписав контракт,Written in haste:Написанный в спешке,Had my portrait painted:Заказал свой портрет,Were it not for you:Если бы не вы", 3,
                          "Перфектное причастие (Having + V3) показывает действие, предшествующее основному."),
                        q("choice", "Выберите верное начало с причастным оборотом: ___ from the summit, the valley looks like a miniature painting.",
                          ["Viewed", "Viewing", "Having view", "To viewing"], "Viewed", 3,
                          "Долина (the valley) сама не смотрит, на неё смотрят — требуется пассивное причастие «Viewed»."),
                        q("builder", "Соберите предложение (4 лишних токена!): «Крайне важно, чтобы сервер оставался доступным во время миграции»",
                          ["It", "is", "vital", "that", "the", "server", "remain", "accessible", "during", "the", "migration", "remains", "to", "staying", "for"], "It is vital that the server remain accessible during the migration", 4,
                          "Формальное Subjunctive после «It is vital that» использует «remain» без окончания -s."),
                        q("translation", "Переведите на английский (используя каузатив): «Мы недавно отремонтировали крышу таверны (наняли мастеров)»",
                          {"direction": "RU -> EN", "hint": "We recently had the tavern roof..."},
                          "We recently had the tavern roof repaired", 4,
                          "Каузативная конструкция «have + объект + V3» показывает, что услугу выполнили специалисты."),
                        q("qa", "Прочитайте фрагмент регламента и ответьте: «What must happen before the release?»",
                          {
                              "passage": "Release Protocol: Having passed all integration checks, the candidate build is staged for audit. Management insists that a security specialist approve the changelog prior to public rollout.",
                              "choices": ["A security specialist must approve the changelog", "Management writes the integration checks", "The public tests the staged build", "Audits happen after rollout"]
                          },
                          "A security specialist must approve the changelog", 4,
                          "«Insists that a security specialist approve» — требование перед публичным релизом."),
                        q("listening", "Прослушайте академическую фразу и запишите её точно:",
                          {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Тщательно изучив архивные документы, историки пересмотрели первоначальную датировку рукописи."},
                          "Having carefully examined the archival records historians revised the original dating of the manuscript", 5,
                          "Перфектный причастный оборот «Having carefully examined...».",
                          "/static/audio/c1_l2_q7.mp3"),
                        q("listening", "Прослушайте диалог и выберите точное толкование:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[0],
                              "audio_script": "Were it not for the automated monitoring alerts, the memory leak would have gone unnoticed until Monday morning.",
                              "choices": ["Утечку памяти вовремя заметили благодаря автоматическим уведомлениям", "Утечку памяти обнаружили только в понедельник утром", "Мониторинг не сработал вовремя", "Ошибку устранили вручную без уведомлений"]
                          },
                          "Утечку памяти вовремя заметили благодаря автоматическим уведомлениям", 5,
                          "«Were it not for...» — формальная инверсия 2/3 типа (= If it hadn't been for...).",
                          "/static/audio/c1_l2_q8.mp3"),
                        q("translation", "Переведите на английский: «Настоятель потребовал, чтобы древняя книга была возвращена на алтарь немедленно»",
                          {"direction": "RU -> EN", "hint": "demanded that ... be returned"},
                          "The prior demanded that the ancient book be returned to the altar immediately", 5,
                          "Пассивное Subjunctive: «demand that + subject + be + V3»."),
                    ],
                },
                {
                    "title": "Продвинутые коллокации и нюансы значений",
                    "description": "Устойчивые сочетания (mitigate risks, pose a threat, stark contrast, plausible explanation), различение близких синонимов.",
                    "theory_text": (
                        "На уровне C1 точность определяется **коллокациями** — естественной сочетаемостью слов:\n"
                        "- *mitigate a risk* (смягчить риск), а не *soften a risk*\n"
                        "- *spark a debate* (вызвать дискуссию)\n"
                        "- *draw a distinction* (провести различие)\n"
                        "- *utterly exhausted / deeply concerned / bitterly disappointed*."
                    ),
                    "questions": [
                        q("choice", "Выберите естественную коллокацию: The new encryption layer was introduced primarily to ___ potential security risks.",
                          ["mitigate", "soften", "cure", "repair"], "mitigate", 3,
                          "С рисками и последствиями в деловом и техническом английском сочетается глагол «mitigate»."),
                        q("match", "Сопоставьте наречия-интенсификаторы с их устойчивыми парами:",
                          {"Bitterly": "Disappointed", "Deeply": "Concerned", "Heavily": "Reliant", "Widely": "Acknowledged"},
                          "Bitterly:Disappointed,Deeply:Concerned,Heavily:Reliant,Widely:Acknowledged", 3,
                          "Эти пары звучат максимально естественно для носителей языка уровня C1."),
                        q("choice", "Различение синонимов: Although his theory sounded ___, none of the field measurements supported it.",
                          ["plausible", "gullible", "negligible", "obsolete"], "plausible", 3,
                          "«Plausible» означает «правдоподобный на первый взгляд», в отличие от «gullible» (доверчивый)."),
                        q("builder", "Соберите предложение (4 лишних слова): «Существует разительный контраст между официальным отчётом и реальными показателями»",
                          ["There", "is", "a", "stark", "contrast", "between", "the", "official", "report", "and", "actual", "metrics", "heavy", "among", "are", "realistically"], "There is a stark contrast between the official report and actual metrics", 4,
                          "Устойчивая коллокация уровня C1 — «a stark contrast between...»."),
                        q("translation", "Переведите на английский: «Недавнее исследование вызвало оживлённую дискуссию среди лингвистов»",
                          {"direction": "RU -> EN", "hint": "Используйте sparked a lively debate"},
                          "The recent study sparked a lively debate among linguists", 4,
                          "Коллокация «spark a debate» и предлог «among» для группы более двух человек."),
                        q("qa", "Прочитайте комментарий эксперта и ответьте: «What is the speaker's stance on the proposal?»",
                          {
                              "passage": "Panel Critique: While the proposal is undeniably ambitious, its timeline rests on overly optimistic assumptions and fails to account for regulatory bottlenecks that could derail implementation.",
                              "choices": ["Skeptical due to unrealistic timelines and regulatory hurdles", "Fully enthusiastic about immediate rollout", "Concerned only about visual design", "Convinced there are no bottlenecks"]
                          },
                          "Skeptical due to unrealistic timelines and regulatory hurdles", 4,
                          "«Overly optimistic assumptions» и «regulatory bottlenecks» указывают на скептицизм."),
                        q("listening", "Прослушайте аудиофрагмент и запишите предложение:",
                          {"mode": "dictation", "voice": VOICES[1], "translation_ru": "Общепризнано, что последовательная обратная связь играет ключевую роль в формировании устойчивых языковых навыков."},
                          "It is widely acknowledged that consistent feedback plays a pivotal role in building lasting language skills", 5,
                          "Коллокации «widely acknowledged» и «plays a pivotal role».",
                          "/static/audio/c1_l3_q7.mp3"),
                        q("listening", "Прослушайте реплику аналитика и определите его главный аргумент:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[2],
                              "audio_script": "Rather than treating symptoms in isolation, policymakers must address the underlying structural causes of urban congestion.",
                              "choices": ["Нужно устранять глубинные структурные причины пробок, а не симптомы", "Достаточно временно перекрыть центр города", "Симптомы не имеют значения для планирования", "Политикам не следует вмешиваться в транспорт"]
                          },
                          "Нужно устранять глубинные структурные причины пробок, а не симптомы", 5,
                          "«Address the underlying structural causes» = воздействовать на первопричины.",
                          "/static/audio/c1_l3_q8.mp3"),
                        q("translation", "Переведите на английский: «Нам необходимо провести чёткое различие между конструктивной критикой и предвзятостью»",
                          {"direction": "RU -> EN", "hint": "draw a clear distinction between..."},
                          "We must draw a clear distinction between constructive criticism and bias", 5,
                          "Коллокация «draw a distinction between A and B»."),
                    ],
                },
                {
                    "title": "Перефразирование, модальность и риторика (C1 Финал)",
                    "description": "Уступка (Notwithstanding, Albeit, Even so), точное перефразирование, длинные предложения на слух и академическая риторика.",
                    "theory_text": (
                        "Связки уступки и контраста на уровне C1:\n"
                        "- **albeit** = хотя и, пусть даже (*a concise, albeit demanding, assignment*)\n"
                        "- **notwithstanding** = несмотря на (формально)\n"
                        "- **be that as it may** = как бы то ни было\n"
                        "- **paradoxically / ostensibly** = парадоксально / на первый взгляд."
                    ),
                    "questions": [
                        q("choice", "Выберите точное слово-связку: The summit produced a promising, ___ somewhat vague, agreement on emissions.",
                          ["albeit", "despite", "nevertheless", "whereas"], "albeit", 3,
                          "«Albeit» ставится перед прилагательным или короткой фразой без глагола («хотя и несколько расплывчатое»)."),
                        q("match", "Сопоставьте союзы уступки и академические наречия:",
                          {"Albeit": "Хотя и (перед фразой)", "Ostensibly": "На первый взгляд / внешне", "Notwithstanding": "Несмотря на (официально)", "Nevertheless": "Тем не менее"},
                          "Albeit:Хотя и (перед фразой),Ostensibly:На первый взгляд / внешне,Notwithstanding:Несмотря на (официально),Nevertheless:Тем не менее", 3,
                          "Умение использовать albeit и ostensibly отличает письменную речь C1."),
                        q("choice", "Какой вариант точнее перефразирует: «It is highly unlikely that the archive survived the fire»? ",
                          ["In all likelihood, the archive perished in the fire.", "The archive must certainly have survived the fire.", "There is every chance the archive remained intact.", "The fire could barely touch the archive."], "In all likelihood, the archive perished in the fire.", 4,
                          "«Highly unlikely that it survived» = по всей вероятности, он погиб («perished»)."),
                        q("builder", "Соберите предложение (4 дистрактора): «Независимо от того, насколько сложной кажется задача, отступать нельзя»",
                          ["No", "matter", "how", "daunting", "the", "task", "may", "seem", "we", "cannot", "retreat", "what", "seems", "retreating", "much"], "No matter how daunting the task may seem we cannot retreat", 4,
                          "После «No matter how + прилагательное» порядок слов прямой: «the task may seem»."),
                        q("translation", "Переведите на английский: «Несмотря на первоначальный скептицизм, новая методика полностью оправдала себя»",
                          {"direction": "RU -> EN", "hint": "Despite initial skepticism... proved its worth"},
                          "Despite initial skepticism the new methodology completely proved its worth", 4,
                          "Обратите внимание: после «Despite» предлог «of» не ставится!"),
                        q("qa", "Прочитайте фрагмент эссе и выберите верную интерпретацию: «What does 'ostensibly' imply about the reform?»",
                          {
                              "passage": "Commentary: The 19th-century decree was ostensibly designed to simplify taxation for small artisans; in practice, however, its complex reporting clauses disproportionately burdened rural workshops.",
                              "choices": ["It claimed to help artisans, though its real effect harmed rural workshops", "It succeeded completely in simplifying taxes for everyone", "It was never officially enacted", "Rural workshops wrote the decree themselves"]
                          },
                          "It claimed to help artisans, though its real effect harmed rural workshops", 5,
                          "«Ostensibly» подчёркивает разрыв между заявленной целью и реальным эффектом."),
                        q("listening", "Прослушайте длинное аналитическое предложение и запишите его дословно:",
                          {"mode": "dictation", "voice": VOICES[3], "translation_ru": "Хотя предложенный план выглядит убедительным на бумаге, его долгосрочная жизнеспособность зависит от дисциплины."},
                          "While the proposed blueprint appears compelling on paper its long-term viability hinges on discipline", 5,
                          "Обратите внимание на глагол «hinges on» (зависит целиком от).",
                          "/static/audio/c1_l4_q7.mp3"),
                        q("listening", "Прослушайте комментарий и выберите лучший заголовок:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[1],
                              "audio_script": "Far from rendering human translators obsolete, neural engines have shifted the profession toward nuanced cultural editing and ethical oversight.",
                              "choices": ["ИИ не уничтожил профессию переводчика, а сместил её к культурной редактуре", "Нейросети полностью заменили переводчиков-людей", "Переводчики больше не занимаются редактурой", "Этический контроль больше не требуется"]
                          },
                          "ИИ не уничтожил профессию переводчика, а сместил её к культурной редактуре", 5,
                          "Конструкция «Far from + V-ing» означает «далеко не... / вовсе не...».",
                          "/static/audio/c1_l4_q8.mp3"),
                        q("translation", "Контрольный перевод C1: «Как бы ни было трудно сохранить объективность, факты нельзя искажать»",
                          {"direction": "RU -> EN", "hint": "However difficult it may be..."},
                          "However difficult it may be to remain objective facts must not be distorted", 5,
                          "«However + прилагательное + subject + may be» = «как бы ни было...»."),
                    ],
                },
            ],
            "comic": {
                "title": "📖 Глава V: Цитадель Архимага",
                "frames": [
                    {"art": "🔮📚", "bg": "#1e1b4b", "speaker": "Архимаг", "speakerIcon": "🧙‍♂️", "text": "It is vital that every scholar master cleft sentences and formal collocations before ascending!", "bubblePos": "bubble-left"},
                    {"art": "⚡📜", "bg": "#0f172a", "speaker": "Вы", "speakerIcon": "⚔️", "text": "Having analyzed the ancient syntax, I am ready to mitigate every linguistic risk!", "bubblePos": "bubble-right"},
                    {"art": "👑🔥", "bg": "#3b0764", "speaker": "Архидемон", "speakerIcon": "👑", "text": "Impressive! Let us test whether your C1 command holds under pressure!", "bubblePos": "bubble-left"},
                ],
            },
            "boss": {
                "boss_name": "Archdemon Lexicon",
                "boss_title": "Хранитель Цитадели Архимага (C1)",
                "boss_emoji": "🔮",
                "hp_max": 3,
                "rounds": [
                    {"round": 1, "type": "choice", "prompt": "Удар! It wasn't until dawn ___ the storm finally subsided.", "target_word": "Cleft", "options": ["that", "when", "which", "what"], "correct_answer": "that", "time_limit": 5.5},
                    {"round": 2, "type": "builder", "prompt": "Щит! «Он настоял, чтобы отчёт был пересмотрен»", "target_word": "Subjunctive", "options": ["He", "insisted", "that", "the", "report", "be", "revised", "is", "to"], "correct_answer": "He insisted that the report be revised", "time_limit": 7.5},
                    {"round": 3, "type": "choice", "prompt": "Финальный удар! A concise, ___ demanding, thesis.", "target_word": "Concession", "options": ["albeit", "despite", "although", "whereas"], "correct_answer": "albeit", "time_limit": 5.0},
                ],
            },
        },

        # ==================================================================
        # LEVEL C2 — PROFICIENCY
        # ==================================================================
        "C2": {
            "lessons": [
                {
                    "title": "Тонкая стилистика, метафоры и регистр речи",
                    "description": "Различение книжного, нейтрального и разговорного регистров, устойчивые метафоры, точная лексика (ubiquitous, ephemeral, panacea).",
                    "theory_text": (
                        "Уровень **C2** требует безошибочного чувства регистра:\n"
                        "- **panacea** — универсальное лекарство (часто в отрицании: *not a panacea*)\n"
                        "- **ephemeral** — недолговечный, мимолетный\n"
                        "- **ubiquitous** — вездесущий\n"
                        "- **double-edged sword** — палка о двух концах."
                    ),
                    "questions": [
                        q("choice", "Выберите наиболее точное слово для академического регистра: While algorithmic curation brings convenience, it is by no means a ___ for genuine critical inquiry.",
                          ["panacea", "trinket", "pretext", "fallacy"], "panacea", 3,
                          "Устойчивая книжная связка: «by no means a panacea for...» (вовсе не панацея от...)."),
                        q("match", "Сопоставьте высокую книжную лексику с точным значением:",
                          {"Ephemeral": "Мимолётный, недолговечный", "Ubiquitous": "Вездесущий", "Equivocal": "Двусмысленный, уклончивый", "Inexorable": "Неумолимый, неизбежный"},
                          "Ephemeral:Мимолётный, недолговечный,Ubiquitous:Вездесущий,Equivocal:Двусмысленный, уклончивый,Inexorable:Неумолимый, неизбежный", 3,
                          "Эта лексика типична для элитной публицистики (The Economist, Nature) и экзамена CPE."),
                        q("choice", "Определите стилистически точный глагол: The historian refused to ___ the monarch's motives without corroborating letters.",
                          ["ascribe", "pin", "throw", "glue"], "ascribe", 4,
                          "Формальный глагол «ascribe motives to someone» (приписывать мотивы)."),
                        q("builder", "Соберите предложение (4 отвлекающих слова): «Повсеместное распространение быстрой информации оказалось палкой о двух концах»",
                          ["The", "ubiquitous", "spread", "of", "instant", "news", "has", "proven", "a", "double-edged", "sword", "knife", "ephemeral", "prove", "into"], "The ubiquitous spread of instant news has proven a double-edged sword", 4,
                          "Идиома «double-edged sword» точно передаёт «палку о двух концах»."),
                        q("translation", "Переведите на английский: «Мимолётная слава редко приносит длительное удовлетворение»",
                          {"direction": "RU -> EN", "hint": "Ephemeral fame rarely yields..."},
                          "Ephemeral fame rarely yields lasting fulfillment", 4,
                          "Коллокация «yield fulfillment» звучит значительно богаче, чем простое «give»."),
                        q("qa", "Прочитайте литературный отрывок и ответьте: «What does the narrator's tone convey?»",
                          {
                              "passage": "Excerpt: For decades the council spoke of 'streamlining' the curriculum, yet beneath that polished euphemism lay an inexorable erosion of curiosity—trading wonder for sterile checklists.",
                              "choices": ["Sorrowful critique of bureaucratic reductionism", "Enthusiasm for standardized checklists", "Neutral indifference toward education", "Praise for the council's transparency"]
                          },
                          "Sorrowful critique of bureaucratic reductionism", 5,
                          "Метафоры «polished euphemism», «inexorable erosion» и «sterile checklists» выражают горькую критику."),
                        q("listening", "Прослушайте фрагмент эссе и запишите его с абсолютной точностью:",
                          {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Восприятие языка лишь как сухой механики упускает саму поэзию, придающую словам резонанс."},
                          "To treat language merely as dry mechanics is to miss the very poetry that gives words resonance", 5,
                          "Параллелизм инфинитивов «To treat ... is to miss...» придаёт фразе афористичность.",
                          "/static/audio/c2_l1_q7.mp3"),
                        q("listening", "Прослушайте реплику критика и определите подтекст:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[3],
                              "audio_script": "The minister offered an impressively eloquent reply that somehow managed to leave every single substantive question untouched.",
                              "choices": ["Речь была красивой, но министр уклонился от всех важных вопросов", "Министр дал исчерпывающие ответы на все вопросы", "Выступление показалось слушателям косноязычным", "Вопросы касались только поэзии"]
                          },
                          "Речь была красивой, но министр уклонился от всех важных вопросов", 5,
                          "Тонкая ирония: «eloquent» (красноречивый), но «leave every substantive question untouched».",
                          "/static/audio/c2_l1_q8.mp3"),
                        q("translation", "Переведите на английский: «Какими бы убедительными ни казались эти доводы, они строятся на ложной предпосылке»",
                          {"direction": "RU -> EN", "hint": "Compelling as these arguments may seem..."},
                          "Compelling as these arguments may seem they rest upon a flawed premise", 5,
                          "Инверсия уступки «Adjective + as + subject + may seem» — изысканный приём уровня C2."),
                    ],
                },
                {
                    "title": "Редкие идиомы и образные выражения",
                    "description": "Идиомы культурного контекста (bite the bullet, Pyrrhic victory, take with a pinch of salt, play devil's advocate, read between the lines).",
                    "theory_text": (
                        "Идиомы высокого уровня владения языком:\n"
                        "- **a Pyrrhic victory** — пиррова победа (победа слишком высокой ценой)\n"
                        "- **take something with a pinch of salt** — относиться с долей скепсиса\n"
                        "- **bite the bullet** — стиснуть зубы и решиться на трудное дело\n"
                        "- **throw caution to the wind** — отбросить осторожность."
                    ),
                    "questions": [
                        q("choice", "Выберите верную идиому: Winning that lawsuit cost the company twice what it recovered — it was truly ___.",
                          ["a Pyrrhic victory", "a silver lining", "a blessing in disguise", "a piece of cake"], "a Pyrrhic victory", 3,
                          "Победа, цена которой превышает саму выгоду, называется «a Pyrrhic victory»."),
                        q("match", "Сопоставьте редкие идиомы с их точным смыслом:",
                          {"Play devil's advocate": "Спорить ради проверки аргументов", "Take with a pinch of salt": "Воспринимать с долей скепсиса", "Bite the bullet": "Стиснув зубы, сделать трудное", "Leave no stone unturned": "Перевернуть всё, не упустить ничего"},
                          "Play devil's advocate:Спорить ради проверки аргументов,Take with a pinch of salt:Воспринимать с долей скепсиса,Bite the bullet:Стиснув зубы, сделать трудное,Leave no stone unturned:Перевернуть всё, не упустить ничего", 3,
                          "Точное употребление этих идиом обогащает аргументацию в дебатах и эссе."),
                        q("choice", "Выберите идиоматически верное завершение: Given his tendency to exaggerate, I would take his travel stories with ___.",
                          ["a pinch of salt", "a cup of tea", "a grain of sand", "a drop of ink"], "a pinch of salt", 3,
                          "Устойчивая форма: «a pinch of salt» (или «a grain of salt», но НЕ sand/ink)."),
                        q("builder", "Соберите предложение (4 лишних слова): «Чтобы найти редкое издание, архивариус не оставил камня на камне»",
                          ["To", "locate", "the", "rare", "edition", "the", "archivist", "left", "no", "stone", "unturned", "turned", "rocks", "for", "every"], "To locate the rare edition the archivist left no stone unturned", 4,
                          "Идиома «leave no stone unturned» означает приложить все мыслимые усилия."),
                        q("translation", "Переведите на английский (с идиомой): «Если читать между строк, в его письме чувствуется глубокая тревога»",
                          {"direction": "RU -> EN"},
                          "Reading between the lines one can sense deep anxiety in his letter", 4,
                          "Обезличенное подлежащее «one» в формальном C2-контексте."),
                        q("qa", "Прочитайте диалог и ответьте: «Why does Maya say she is playing devil's advocate?»",
                          {
                              "passage": "Liam: Everyone agrees the architecture is flawless! Maya: Let me play devil's advocate for a moment — what happens to latency if traffic spikes tenfold during holidays?",
                              "choices": ["To intentionally test potential weaknesses in an idea everyone likes", "Because she dislikes Liam personally", "Because she wants to cancel the project", "To prove the architecture has zero flaws"]
                          },
                          "To intentionally test potential weaknesses in an idea everyone likes", 4,
                          "Выступать «адвокатом дьявола» — намеренно искать слабые места в общепринятой идее."),
                        q("listening", "Прослушайте фразу и запишите её точно:",
                          {"mode": "dictation", "voice": VOICES[0], "translation_ru": "После месяцев колебаний совет директоров наконец решился и профинансировал полную переработку."},
                          "After months of hesitation the board finally bit the bullet and funded a complete overhaul", 5,
                          "Прошедшее время от «bite the bullet» -> «bit the bullet».",
                          "/static/audio/c2_l2_q7.mp3"),
                        q("listening", "Прослушайте комментарий и выберите его смысл:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[2],
                              "audio_script": "What initially seemed a devastating setback turned out to be a blessing in disguise, forcing us to rethink our fragile supply chain.",
                              "choices": ["Неудача обернулась скрытым благом, заставив укрепить цепочку поставок", "Проблема уничтожила бизнес безвозвратно", "Цепочка поставок и так была безупречной", "Компания отказалась менять стратегию"]
                          },
                          "Неудача обернулась скрытым благом, заставив укрепить цепочку поставок", 5,
                          "«A blessing in disguise» = не было бы счастья, да несчастье помогло.",
                          "/static/audio/c2_l2_q8.mp3"),
                        q("translation", "Переведите на английский: «Не стоит сжигать мосты с теми, кто поддерживал тебя в начале пути»",
                          {"direction": "RU -> EN"},
                          "One should never burn bridges with those who supported them early on", 5,
                          "Идиома «burn bridges» (или «burn one's bridges»)."),
                    ],
                },
                {
                    "title": "Юридический, научный и литературный дискурс",
                    "description": "Сложный синтаксис, союзы высокой речи (whereby, insofar as, lest), точность формулировок и анализ подтекста.",
                    "theory_text": (
                        "Синтаксис уровня C2:\n"
                        "- **lest (+ should / голый инфинитив)** = чтобы не (*Verify the seal, lest the scroll crumble.*)\n"
                        "- **whereby** = посредством чего / согласно которому (*a mechanism whereby errors are logged*)\n"
                        "- **insofar as** = постольку, поскольку."
                    ),
                    "questions": [
                        q("choice", "Выберите архаично-книжный союз «чтобы не»: Archive every draft regularly, ___ months of meticulous research be lost in a power outage.",
                          ["lest", "whereas", "provided", "whereby"], "lest", 4,
                          "Союз «lest» требует после себя сослагательного наклонения («be lost») и означает «дабы не / чтобы не»."),
                        q("match", "Сопоставьте союзы высокой аналитической речи с их значением:",
                          {"Whereby": "Посредством чего / согласно которому", "Insofar as": "Постольку, поскольку", "Lest": "Чтобы не, опасаясь что", "Albeit": "Пусть и, хотя и"},
                          "Whereby:Посредством чего / согласно которому,Insofar as:Постольку, поскольку,Lest:Чтобы не, опасаясь что,Albeit:Пусть и, хотя и", 3,
                          "Эти союзы характерны для договоров, научных трудов и философских эссе."),
                        q("choice", "Выберите верный союз для определения механизма: Peer review is a process ___ independent scholars evaluate the validity of a manuscript.",
                          ["whereby", "lest", "unless", "notwithstanding"], "whereby", 4,
                          "«A process whereby...» — классическая научная связка (процесс, посредством которого...)."),
                        q("builder", "Соберите предложение (4 лишних токена): «Модель верна постольку, поскольку её исходные допущения соответствуют реальности»",
                          ["The", "model", "holds", "true", "insofar", "as", "its", "underlying", "assumptions", "align", "with", "reality", "whereby", "for", "aligning", "lest"], "The model holds true insofar as its underlying assumptions align with reality", 5,
                          "Устойчивая связка «holds true insofar as...»."),
                        q("translation", "Переведите на английский: «Прежде чем выносить суждение, следует взвесить все нюансы контекста»",
                          {"direction": "RU -> EN", "hint": "Before passing judgment, one ought to weigh..."},
                          "Before passing judgment one ought to weigh every nuance of context", 4,
                          "«Pass judgment» (выносить суждение) и модальное «ought to»."),
                        q("qa", "Прочитайте юридическую оговорку и ответьте: «Under what condition can the license be revoked?»",
                          {
                              "passage": "Clause 14: The guild grants perpetual access to the archives, provided no proprietary manuscript is redistributed commercially; any breach thereof shall render this license void forthwith.",
                              "choices": ["If a proprietary manuscript is redistributed commercially", "After one year automatically", "Only with the student's written request", "Never under any circumstances"]
                          },
                          "If a proprietary manuscript is redistributed commercially", 5,
                          "«Render this license void forthwith» означает немедленное аннулирование при нарушении условия."),
                        q("listening", "Прослушайте фрагмент научной речи и запишите его дословно (16 слов):",
                          {"mode": "dictation", "voice": VOICES[3], "translation_ru": "Научная достоверность требует, чтобы мы подвергали сомнению даже самые удобные гипотезы при появлении новых данных."},
                          "Scientific integrity demands that we scrutinize even our most comforting assumptions whenever new evidence emerges", 5,
                          "Глагол «scrutinize» (пристально проверять) и формальное Subjunctive после «demands that».",
                          "/static/audio/c2_l3_q7.mp3"),
                        q("listening", "Прослушайте реплику философа и выберите точный вывод:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[1],
                              "audio_script": "To mistake fluency for wisdom is a perennial hazard; true mastery reveals itself in knowing precisely when silence carries more weight than eloquence.",
                              "choices": ["Беглость речи не равна мудрости; мастерство проявляется и в умении промолчать", "Красноречие всегда ценнее молчания", "Беглость гарантирует глубокую мудрость", "Молчание означает незнание языка"]
                          },
                          "Беглость речи не равна мудрости; мастерство проявляется и в умении промолчать", 5,
                          "«Perennial hazard» — вечная опасность/ловушка.",
                          "/static/audio/c2_l3_q8.mp3"),
                        q("translation", "Переведите на английский: «Мы ввели двойную проверку, чтобы ни одна тонкая ошибка не ускользнула от внимания»",
                          {"direction": "RU -> EN", "hint": "Используйте lest any subtle error slip past..."},
                          "We introduced a double check lest any subtle error slip past unnoticed", 5,
                          "«Lest + subject + bare infinitive (slip)» — вершина синтаксиса C2."),
                    ],
                },
                {
                    "title": "Мастерство C2: Диктанты, ирония и риторика",
                    "description": "Финальное испытание уровня носителя: тонкая ирония, сложнейшие диктанты, инверсия, эллипсис и синтез смысла.",
                    "theory_text": (
                        "Финальные штрихи уровня **C2 Mastery**:\n"
                        "- **Сокращённые инверсионные условия**: *Should you require assistance...*, *Were the council to reject...*\n"
                        "- **Litotes (литота)**: утверждение через двойное отрицание (*not inconsequential*, *hardly negligible*)\n"
                        "- **Тонкая ирония** и имплицитный смысл между строк."
                    ),
                    "questions": [
                        q("choice", "Выберите верную условную инверсию без if: ___ the committee to reconsider its verdict, the entire project could be revived.",
                          ["Were", "Should", "Had", "Would"], "Were", 4,
                          "С инфинитивом «to reconsider» (маловероятное будущее) используется конструкция «Were + subject + to V1»."),
                        q("match", "Сопоставьте приёмы риторики C2 с примерами:",
                          {"Should you need help": "Если вам понадобится помощь", "Not inconsequential": "Весьма существенный (литота)", "Were they to decline": "Случись им отказать", "Be that as it may": "Как бы то ни было"},
                          "Should you need help:Если вам понадобится помощь,Not inconsequential:Весьма существенный (литота),Were they to decline:Случись им отказать,Be that as it may:Как бы то ни было", 4,
                          "Литота «not inconsequential» звучит сдержаннее и изысканнее, чем прямое «important»."),
                        q("choice", "Определите значение литоты: The delay caused by the migration was by no means negligible.",
                          ["The delay was genuinely significant.", "The delay was tiny and irrelevant.", "There was no delay at all.", "Nobody noticed the delay."], "The delay was genuinely significant.", 4,
                          "«By no means negligible» (отнюдь не пренебрежимая) означает «весьма ощутимая»."),
                        q("builder", "Соберите предложение с эллиптической инверсией (4 дистрактора): «Если вам потребуется разъяснение, не стесняйтесь обратиться»",
                          ["Should", "you", "require", "further", "clarification", "do", "not", "hesitate", "to", "reach", "out", "if", "requiring", "requires", "ask"], "Should you require further clarification do not hesitate to reach out", 5,
                          "Конструкция «Should you + V1» заменяет «If you happen to...» в безупречном деловом стиле."),
                        q("translation", "Переведите на английский: «Как бы ни был заманчив лёгкий путь, подлинное мастерство не терпит спешки»",
                          {"direction": "RU -> EN", "hint": "Tempting as the shortcut may be..."},
                          "Tempting as the shortcut may be genuine mastery brooks no haste", 5,
                          "Идиоматичный книжный глагол «brook no haste / delay» (не терпеть спешки)."),
                        q("qa", "Прочитайте рецензию и определите скрытый вердикт: «How did the reviewer truly feel about the novel?»",
                          {
                              "passage": "Book Review: The author displays an admirable devotion to historical furniture, describing every oak chair in exquisite detail; one only wishes a fraction of that vitality had been spared for the characters.",
                              "choices": ["He felt the characters were lifeless despite detailed descriptions", "He loved the characters more than the setting", "He thought descriptions of chairs were too brief", "He declared it the best psychological novel of the decade"]
                          },
                          "He felt the characters were lifeless despite detailed descriptions", 5,
                          "Ироничная похвала второстепенным деталям («historical furniture») подчёркивает пустоту персонажей."),
                        q("listening", "Сложнейший диктант C2: прослушайте речь носителя и запишите дословно:",
                          {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Оглядываясь назад, становится очевидно, что именно эти тихие часы упорной практики незаметно изменили наш голос."},
                          "In retrospect it is abundantly clear that those quiet hours of deliberate practice imperceptibly reshaped our voice", 5,
                          "Лексика высокого уровня: «in retrospect», «abundantly clear», «deliberate practice», «imperceptibly».",
                          "/static/audio/c2_l4_q7.mp3"),
                        q("listening", "Финальное аудирование C2: прослушайте рассуждение и определите главный парадокс:",
                          {
                              "mode": "comprehension",
                              "voice": VOICES[0],
                              "audio_script": "Paradoxically, the more rigid a system becomes in trying to eliminate every minor error, the more brittle it grows when confronted with an unforeseen crisis.",
                              "choices": ["Избыточная жёсткость ради устранения мелких сбоев делает систему хрупкой перед кризисом", "Жёсткие системы абсолютно неуязвимы в кризис", "Ошибки никогда не влияют на устойчивость", "Непредвиденные кризисы укрепляют хрупкие системы"]
                          },
                          "Избыточная жёсткость ради устранения мелких сбоев делает систему хрупкой перед кризисом", 5,
                          "«Brittle» (хрупкий, ломкий) противопоставляется «unforeseen crisis».",
                          "/static/audio/c2_l4_q8.mp3"),
                        q("translation", "Абсолютный финал C2: «Если бы не твоё настойчивое любопытство, эти врата знаний так и остались бы заперты»",
                          {"direction": "RU -> EN", "hint": "Were it not for / Had it not been for..."},
                          "Had it not been for your persistent curiosity these gates of knowledge would have remained locked", 5,
                          "Безупречная инверсия 3-го типа «Had it not been for...»!"),
                    ],
                },
            ],
            "comic": {
                "title": "📖 Глава VI: Трон Древних (Уровень C2)",
                "frames": [
                    {"art": "🌌🏛️", "bg": "#090514", "speaker": "Хранитель Языка", "speakerIcon": "👑", "text": "Few travelers ascend this far. In retrospect, your deliberate practice has been nothing short of remarkable.", "bubblePos": "bubble-left"},
                    {"art": "📜✒️", "bg": "#1e1b4b", "speaker": "Вы", "speakerIcon": "⚔️", "text": "Compelling as the final riddle may seem, I will leave no stone unturned!", "bubblePos": "bubble-right"},
                    {"art": "🐉💎", "bg": "#3b0764", "speaker": "Повелитель Стиля", "speakerIcon": "🐉", "text": "Should your mastery endure this final duel, the Crown of C2 Proficiency is yours!", "bubblePos": "bubble-left"},
                ],
            },
            "boss": {
                "boss_name": "Sovereign of Nuance",
                "boss_title": "Хранитель Трона Древних (C2)",
                "boss_emoji": "👑",
                "hp_max": 3,
                "rounds": [
                    {"round": 1, "type": "choice", "prompt": "Вердикт! Archive it regularly, ___ crucial context be lost.", "target_word": "Lest", "options": ["lest", "whereby", "albeit", "insofar"], "correct_answer": "lest", "time_limit": 5.5},
                    {"round": 2, "type": "builder", "prompt": "Щит! «Если вам потребуется помощь, обращайтесь»", "target_word": "Inversion", "options": ["Should", "you", "need", "help", "reach", "out", "if", "needing"], "correct_answer": "Should you need help reach out", "time_limit": 7.0},
                    {"round": 3, "type": "choice", "prompt": "Финальный удар! ___ the proposal to pass, funding would double.", "target_word": "Subjunctive C2", "options": ["Were", "Should", "Had", "Was"], "correct_answer": "Were", "time_limit": 5.0},
                ],
            },
        },
    }


def build_full_10_lessons_curriculum():
    """Собирает полную программу из ровно 10 уроков на каждый из 6 уровней CEFR (A1–C2 = 60 уроков)."""
    base = build_curriculum()
    extra = get_extra_lessons_by_level()

    return {
        "A1": [
            base["A1"]["lessons"][0],
            extra["A1"]["articles_numbers"],
            extra["A1"]["family_appearance"],
            extra["A1"]["daily_routine"],
            base["A1"]["lessons"][3],
            base["A1"]["lessons"][1],
            extra["A1"]["home_prepositions"],
            extra["A1"]["hobbies_can"],
            base["A1"]["lessons"][2],
            extra["A1"]["a1_final_exam"],
        ],
        "A2": [
            extra["A2"]["past_regular"],
            base["A2"]["lessons"][0],
            base["A2"]["lessons"][3],
            base["A2"]["lessons"][1],
            extra["A2"]["travel_transport"],
            base["A2"]["lessons"][2],
            extra["A2"]["health_advice"],
            extra["A2"]["shopping_money"],
            extra["A2"]["past_continuous"],
            extra["A2"]["a2_final_exam"],
        ],
        "B1": [
            base["B1"]["lessons"][0],
            extra["B1"]["life_experience"],
            extra["B1"]["zero_first_conditionals"],
            base["B1"]["lessons"][1],
            base["B1"]["lessons"][2],
            extra["B1"]["reported_speech"],
            base["B1"]["lessons"][3],
            extra["B1"]["work_career"],
            extra["B1"]["modals_deduction"],
            extra["B1"]["b1_final_exam"],
        ],
        "B2": [
            extra["B2"]["past_perfect_chronology"],
            base["B2"]["lessons"][0],
            base["B2"]["lessons"][1],
            base["B2"]["lessons"][2],
            base["B2"]["lessons"][3],
            extra["B2"]["idioms_expressions"],
            extra["B2"]["modal_passive_complex"],
            extra["B2"]["critical_reading"],
            extra["B2"]["gerund_infinitive"],
            extra["B2"]["b2_final_exam"],
        ],
        "C1": [
            base["C1"]["lessons"][2],
            base["C1"]["lessons"][0],
            base["C1"]["lessons"][1],
            base["C1"]["lessons"][3],
            extra["C1"]["synonyms_connotations"],
            extra["C1"]["advanced_phrasal_verbs"],
            extra["C1"]["participle_clauses"],
            extra["C1"]["diplomatic_criticism"],
            extra["C1"]["translation_paraphrasing"],
            extra["C1"]["c1_final_exam"],
        ],
        "C2": [
            extra["C2"]["stylistic_inversion_ellipsis"],
            base["C2"]["lessons"][1],
            base["C2"]["lessons"][0],
            base["C2"]["lessons"][3],
            base["C2"]["lessons"][2],
            extra["C2"]["archaisms_high_lexis"],
            extra["C2"]["multilayer_syntax"],
            extra["C2"]["subtext_analysis"],
            extra["C2"]["simultaneous_listening"],
            extra["C2"]["c2_final_exam"],
        ],
    }


def seed_database():
    print(f"\n{BOLD}{CYAN}{'='*70}{RESET}")
    print(f"{BOLD}{CYAN}  EngTruck: Идемпотентный Seed БД (CEFR A1–C2, 60 уроков по 10 на курс){RESET}")
    print(f"{BOLD}{CYAN}{'='*70}{RESET}\n")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 1. Тестовые аккаунты (student@mkp.by, teacher@mkp.by, admin@mkp.by)
        seed_users = [
            ("student@mkp.by", "Студент Михаил", "student123", "student", 240, 5, 3),
            ("teacher@mkp.by", "Наставник Шаповалов", "teacher123", "teacher", 1500, 5, 14),
            ("admin@mkp.by", "Архимагистр Админ", "admin123", "admin", 3000, 5, 30),
        ]
        user_map = {}
        for email, username, raw_pwd, role, xp, lives, streak in seed_users:
            u = db.query(User).filter(User.email == email).first()
            if not u:
                u = User(
                    email=email,
                    username=username,
                    password_hash=get_password_hash(raw_pwd),
                    role=role,
                    xp=xp,
                    lives=lives,
                    streak_days=streak,
                    last_active_date=datetime.now(timezone.utc).date().isoformat(),
                )
                db.add(u)
                db.flush()
            else:
                if not u.username:
                    u.username = username
                u.role = role
                u.password_hash = get_password_hash(raw_pwd)
            user_map[email] = u

        # 2. Достижения (идемпотентно)
        achievements_data = [
            ("first_step", "Первые шаги", "Завершите свой первый урок на платформе."),
            ("perfect_streak", "Огонь знаний", "Поддерживайте ударный режим 3 дня подряд."),
            ("sniper", "Снайпер", "Пройдите урок от начала до конца без единой ошибки."),
            ("erudite_100", "Эрудит", "Накопите 100 и более очков опыта (XP)."),
            ("vocab_collector", "Хранитель Гримуара", "Добавьте 5+ слов в персональный словарь."),
            ("boss_slayer_a1", "Победитель Гоблина (A1)", "Одолейте босса уровня A1."),
            ("boss_slayer_a2", "Покоритель Тракта (A2)", "Одолейте босса уровня A2."),
            ("boss_slayer_b1", "Сокрушитель Тени (B1)", "Одолейте босса уровня B1."),
            ("boss_slayer_b2", "Укротитель Дракона (B2)", "Одолейте босса уровня B2."),
            ("boss_slayer_c1", "Магистр Цитадели (C1)", "Одолейте босса уровня C1."),
            ("boss_slayer_c2", "Властелин Трона Древних (C2)", "Одолейте босса уровня C2."),
        ]
        for code, title, desc in achievements_data:
            ach = db.query(Achievement).filter_by(code=code).first()
            if not ach:
                db.add(Achievement(code=code, title=title, description=desc))
            else:
                ach.title = title
                ach.description = desc

        # 3. Очистка устаревших/лишних опубликованных уроков (синхронизируем ровно 10 уроков на уровень A1–C2 = 60 уроков)
        curriculum = build_full_10_lessons_curriculum()
        # Оставляем кастомные черновики преподавателя (is_published == False), обновляем базовую сетку
        existing_lessons = db.query(Lesson).all()
        valid_pairs = set()
        for lvl, lvl_lessons in curriculum.items():
            for idx in range(1, len(lvl_lessons) + 1):
                valid_pairs.add((lvl, idx, "lesson"))

        for old_l in existing_lessons:
            if not old_l.is_published:
                continue  # Не трогаем черновики учителя
            key = (old_l.level, old_l.order_index, old_l.node_type or "lesson")
            if key not in valid_pairs:
                db.delete(old_l)
        db.flush()

        total_lessons = 0
        total_questions = 0
        listening_questions = 0

        for level_code, lvl_lessons in curriculum.items():
            base_xp = LEVEL_XP.get(level_code, 100)

            # Уроки (1..10)
            for idx, l_info in enumerate(lvl_lessons, start=1):
                lesson = (
                    db.query(Lesson)
                    .filter(
                        Lesson.level == level_code,
                        Lesson.order_index == idx,
                        Lesson.node_type == "lesson",
                        Lesson.is_published == True,
                    )
                    .first()
                )
                if not lesson:
                    lesson = Lesson(
                        level=level_code,
                        order_index=idx,
                        node_type="lesson",
                        is_published=True,
                        title=l_info["title"],
                    )
                    db.add(lesson)

                lesson.title = l_info["title"]
                lesson.description = l_info["description"]
                lesson.theory_text = l_info["theory_text"]
                lesson.xp_reward = base_xp + (idx - 1) * 15
                db.flush()

                # Пересоздаем вопросы урока по нарастающей сложности, сохраняя порядок
                db.query(Question).filter(Question.lesson_id == lesson.id).delete()
                for q_idx, q_item in enumerate(l_info["questions"], start=1):
                    opts = q_item["options"]
                    opts_json = json.dumps(opts, ensure_ascii=False) if not isinstance(opts, str) else opts
                    audio_url = q_item.get("audio_url") or ""
                    if isinstance(opts, dict) and opts.get("audio_url"):
                        audio_url = opts["audio_url"]
                    if q_item["question_type"] == "listening":
                        listening_questions += 1

                    new_q = Question(
                        lesson_id=lesson.id,
                        question_type=q_item["question_type"],
                        prompt=q_item["prompt"],
                        options_json=opts_json,
                        correct_answer=q_item["correct_answer"],
                        difficulty=q_item["difficulty"],
                        order_index=q_idx,
                        explanation=q_item["explanation"],
                        audio_url=audio_url,
                    )
                    db.add(new_q)
                    total_questions += 1
                total_lessons += 1

        # 4. Начальные слова в словаре студента (если пусто)
        student = user_map["student@mkp.by"]
        if db.query(DictionaryWord).filter_by(user_id=student.id).count() == 0:
            starter_words = [
                ("Persistent", "Настойчивый, упорный", "He is persistent in mastering English grammar."),
                ("Thoroughly", "Тщательно, основательно", "Review the code thoroughly before deployment."),
                ("Ubiquitous", "Вездесущий", "Cloud services have become ubiquitous in modern IT."),
            ]
            for w, tr, ctx in starter_words:
                db.add(
                    DictionaryWord(
                        user_id=student.id,
                        word=w,
                        translation=tr,
                        context_sentence=ctx,
                        created_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
                    )
                )

        # 5. Начальное объявление таверны (или обновление устаревшего текста про 4 испытания)
        ann_msg = "Открыты все 6 уровней CEFR от A1 до C2! Завершите 10 испытаний уровня от базовой грамматики до итогового экзамена."
        if db.query(Announcement).count() == 0:
            db.add(
                Announcement(
                    title="Весть от трактирщика Гримтока",
                    message=ann_msg,
                    is_active=True,
                    author_id=user_map["teacher@mkp.by"].id,
                    updated_at=datetime.now(timezone.utc).isoformat(),
                )
            )
        else:
            for existing_ann in db.query(Announcement).all():
                if existing_ann.message and "4 испытан" in existing_ann.message:
                    existing_ann.message = ann_msg
                    existing_ann.updated_at = datetime.now(timezone.utc).isoformat()

        db.commit()
        print(f"{GREEN}✓ Успешно синхронизированы уроки (A1–C2): {total_lessons} узлов, {total_questions} вопросов ({listening_questions} аудирований).{RESET}")
        print(f"{YELLOW}✓ Тестовые аккаунты:{RESET}")
        print("  - student@mkp.by / student123 (student)")
        print("  - teacher@mkp.by / teacher123 (teacher)")
        print("  - admin@mkp.by   / admin123   (admin)")

    except Exception as exc:
        db.rollback()
        print(f"Ошибка при заполнении БД: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
