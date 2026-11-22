import json
import sys

# Ensure UTF-8 output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from database import engine, SessionLocal, Base
from models import User, Lesson, Question, Progress, Achievement, DictionaryWord
from auth import get_password_hash

GREEN = "\033[92m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
MAGENTA = "\033[95m"
RESET = "\033[0m"
BOLD = "\033[1m"


def build_curriculum_data():
    """Возвращает полную базу 50 уроков (A1-C1) + 5 комиксов + 5 эпических боссов."""

    curriculum = {}

    # ======================================================================
    # УРОВЕНЬ A1 (10 уроков + Comic + Boss)
    # ======================================================================
    curriculum["A1"] = {
        "boss": {
            "boss_name": "Grammar Goblin",
            "boss_title": "Хранитель базовых слов",
            "boss_emoji": "👹",
            "hp_max": 3,
            "rounds": [
                {
                    "round": 1,
                    "type": "choice",
                    "prompt": "Быстрый удар! Как переводится глагол «to run»?",
                    "target_word": "to run",
                    "options": ["бежать", "прыгать", "спать", "плыть"],
                    "correct_answer": "бежать",
                    "time_limit": 4.5
                },
                {
                    "round": 2,
                    "type": "builder",
                    "prompt": "Соберите заклинание щита: [I / am / not / afraid]",
                    "target_word": "Shield spell",
                    "options": ["I", "am", "not", "afraid", "scared"],
                    "correct_answer": "I am not afraid",
                    "time_limit": 5.0
                },
                {
                    "round": 3,
                    "type": "choice",
                    "prompt": "Добивающий удар! Вставьте to be: They ___ victorious!",
                    "target_word": "They ___ victorious",
                    "options": ["are", "is", "am", "be"],
                    "correct_answer": "are",
                    "time_limit": 4.0
                }
            ]
        },
        "comic": {
            "title": "📖 Приключения Алекса: Первое утро в Лондоне",
            "frames": [
                {"art": "🌍✈️", "bg": "#0f3460", "speaker": "Alex", "speakerIcon": "👨‍🎓", "text": "Hello, London! I arrived at Heathrow Airport early this morning.", "bubblePos": "bubble-right"},
                {"art": "🚕🇬🇧", "bg": "#16213e", "speaker": "Cab Driver", "speakerIcon": "👨‍✈️", "text": "Welcome to Great Britain! Where are you headed today, mate?", "bubblePos": "bubble-left"},
                {"art": "🏨🗺️", "bg": "#1a1a2e", "speaker": "Alex", "speakerIcon": "👨‍🎓", "text": "To the central hotel near Trafalgar Square, please. I love speaking English!", "bubblePos": "bubble-right"},
                {"art": "⚔️👹", "bg": "#1f1224", "speaker": "Narrator", "speakerIcon": "✨", "text": "A dark shadow emerges from the underground! Prepare for the Boss Fight!", "bubblePos": "bubble-left"}
            ]
        },
        "lessons": [
            {
                "title": "Greetings & First Introductions",
                "questions": [
                    ("choice", "Как переводится фраза «Nice to meet you»?", ["Приятно познакомиться", "До свидания", "Доброе утро", "Как дела?"], "Приятно познакомиться"),
                    ("builder", "Соберите фразу приветствия: [Hello, / name / My / is / Alex]", ["Hello,", "My", "name", "is", "Alex"], "Hello, My name is Alex"),
                    ("match", "Сопоставьте фразы приветствия и вежливости:", {"Hello": "Привет", "Goodbye": "До свидания", "Thank you": "Спасибо", "Please": "Пожалуйста"}, "Hello:Привет,Goodbye:До свидания,Thank you:Спасибо,Please:Пожалуйста")
                ]
            },
            {
                "title": "The Verb To Be & Personal Pronouns",
                "questions": [
                    ("choice", "Выберите верную форму глагола: She ___ a talented student.", ["is", "am", "are", "be"], "is"),
                    ("builder", "Соберите предложение: [We / are / ready / to / learn / English]", ["We", "are", "ready", "to", "learn", "English"], "We are ready to learn English"),
                    ("match", "Сопоставьте местоимения и формы глагола to be:", {"I": "am", "He": "is", "We": "are", "They": "are"}, "I:am,He:is,We:are,They:are")
                ]
            },
            {
                "title": "Family Members & Relatives",
                "questions": [
                    ("choice", "Кто такой «brother»?", ["Брат", "Сестра", "Отец", "Дедушка"], "Брат"),
                    ("builder", "Соберите предложение: [This / is / my / friendly / family]", ["This", "is", "my", "friendly", "family"], "This is my friendly family"),
                    ("match", "Сопоставьте членов семьи:", {"Mother": "Мама", "Father": "Папа", "Sister": "Сестра", "Son": "Сын"}, "Mother:Мама,Father:Папа,Sister:Сестра,Son:Сын")
                ]
            },
            {
                "title": "Numbers, Counting & Prices",
                "questions": [
                    ("choice", "Какое число означает слово «twelve»?", ["12", "20", "2", "15"], "12"),
                    ("builder", "Соберите фразу: [This / coffee / costs / three / pounds]", ["This", "coffee", "costs", "three", "pounds"], "This coffee costs three pounds"),
                    ("match", "Сопоставьте числа словом и цифрой:", {"Five": "5", "Eight": "8", "Ten": "10", "Twelve": "12"}, "Five:5,Eight:8,Ten:10,Twelve:12")
                ]
            },
            {
                "title": "Colors & Everyday Objects",
                "questions": [
                    ("choice", "Какой цвет означает слово «purple»?", ["Фиолетовый", "Розовый", "Оранжевый", "Коричневый"], "Фиолетовый"),
                    ("builder", "Соберите фразу: [I / have / a / red / notebook]", ["I", "have", "a", "red", "notebook"], "I have a red notebook"),
                    ("match", "Сопоставьте цвета:", {"Red": "Красный", "Blue": "Синий", "Green": "Зеленый", "Yellow": "Желтый"}, "Red:Красный,Blue:Синий,Green:Зеленый,Yellow:Желтый")
                ]
            },
            {
                "title": "Daily Routine & Morning Habits",
                "questions": [
                    ("choice", "Что означает слово «breakfast»?", ["Завтрак", "Обед", "Ужин", "Полдник"], "Завтрак"),
                    ("builder", "Соберите предложение: [I / wake / up / early / every / morning]", ["I", "wake", "up", "early", "every", "morning"], "I wake up early every morning"),
                    ("match", "Сопоставьте повседневные действия:", {"Wake up": "Просыпаться", "Go to bed": "Ложиться спать", "Drink tea": "Пить чай", "Brush teeth": "Чистить зубы"}, "Wake up:Просыпаться,Go to bed:Ложиться спать,Drink tea:Пить чай,Brush teeth:Чистить зубы")
                ]
            },
            {
                "title": "Food, Meals & Preferences",
                "questions": [
                    ("choice", "Как перевести «I like fresh fruit»?", ["Я люблю свежие фрукты", "Я покупаю фрукты", "Фрукты дорогие", "Я не ем фрукты"], "Я люблю свежие фрукты"),
                    ("builder", "Соберите предложение: [She / prefers / green / tea / with / lemon]", ["She", "prefers", "green", "tea", "with", "lemon"], "She prefers green tea with lemon"),
                    ("match", "Сопоставьте продукты питания:", {"Bread": "Хлеб", "Cheese": "Сыр", "Milk": "Молоко", "Apple": "Яблоко"}, "Bread:Хлеб,Cheese:Сыр,Milk:Молоко,Apple:Яблоко")
                ]
            },
            {
                "title": "In the Classroom & Studying",
                "questions": [
                    ("choice", "Как переводится «open your books»?", ["Откройте ваши книги", "Закройте книги", "Читайте вслух", "Напишите слово"], "Откройте ваши книги"),
                    ("builder", "Соберите указание: [Please / write / this / word / down]", ["Please", "write", "this", "word", "down"], "Please write this word down"),
                    ("match", "Сопоставьте школьные принадлежности:", {"Pen": "Ручка", "Pencil": "Карандаш", "Eraser": "Ластик", "Desk": "Парта"}, "Pen:Ручка,Pencil:Карандаш,Eraser:Ластик,Desk:Парта")
                ]
            },
            {
                "title": "Weather & Four Seasons",
                "questions": [
                    ("choice", "Какая погода, если на улице «rainy»?", ["Дождливая", "Солнечная", "Ветреная", "Снежная"], "Дождливая"),
                    ("builder", "Соберите фразу: [It / is / very / cold / in / winter]", ["It", "is", "very", "cold", "in", "winter"], "It is very cold in winter"),
                    ("match", "Сопоставьте времена года:", {"Spring": "Весна", "Summer": "Лето", "Autumn": "Осень", "Winter": "Зима"}, "Spring:Весна,Summer:Лето,Autumn:Осень,Winter:Зима")
                ]
            },
            {
                "title": "Telling Time & Days of the Week",
                "questions": [
                    ("choice", "Какой день недели идет после среды (Wednesday)?", ["Thursday", "Tuesday", "Friday", "Monday"], "Thursday"),
                    ("builder", "Соберите фразу о времени: [It / is / half / past / five / now]", ["It", "is", "half", "past", "five", "now"], "It is half past five now"),
                    ("match", "Сопоставьте дни недели:", {"Monday": "Понедельник", "Friday": "Пятница", "Saturday": "Суббота", "Sunday": "Воскресенье"}, "Monday:Понедельник,Friday:Пятница,Saturday:Суббота,Sunday:Воскресенье")
                ]
            }
        ]
    }

    # ======================================================================
    # УРОВЕНЬ A2 (10 уроков + Comic + Boss)
    # ======================================================================
    curriculum["A2"] = {
        "boss": {
            "boss_name": "Tense Titan",
            "boss_title": "Повелитель прошедшего и будущего",
            "boss_emoji": "🗿",
            "hp_max": 3,
            "rounds": [
                {
                    "round": 1,
                    "type": "choice",
                    "prompt": "Удар 1! Какая вторая форма глагола «to build»?",
                    "target_word": "to build",
                    "options": ["built", "builded", "building", "builts"],
                    "correct_answer": "built",
                    "time_limit": 4.5
                },
                {
                    "round": 2,
                    "type": "builder",
                    "prompt": "Удар 2! Соберите фразу: [We / visited / the / ancient / castle]",
                    "target_word": "Past travel",
                    "options": ["We", "visited", "the", "ancient", "castle", "went"],
                    "correct_answer": "We visited the ancient castle",
                    "time_limit": 5.0
                },
                {
                    "round": 3,
                    "type": "choice",
                    "prompt": "Финальный сокрушительный удар! Конструкция планов: I am ___ travel tomorrow.",
                    "target_word": "I am ___ travel",
                    "options": ["going to", "will", "go to", "went"],
                    "correct_answer": "going to",
                    "time_limit": 4.0
                }
            ]
        },
        "comic": {
            "title": "📖 Приключения Алекса: Загадка на Трафальгарской площади",
            "frames": [
                {"art": "🗺️🏛️", "bg": "#1e1b4b", "speaker": "Alex", "speakerIcon": "👨‍🎓", "text": "I found the lions at Trafalgar Square! Now I need to find the secret cipher.", "bubblePos": "bubble-right"},
                {"art": "👮‍♂️🇬🇧", "bg": "#312e81", "speaker": "Officer", "speakerIcon": "👮‍♂️", "text": "Go straight past the National Gallery and turn right at the red phone booth.", "bubblePos": "bubble-left"},
                {"art": "📜✨", "bg": "#1e293b", "speaker": "Alex", "speakerIcon": "👨‍🎓", "text": "I found the parchment! My English skills helped me solve the puzzle.", "bubblePos": "bubble-right"},
                {"art": "🗿⚔️", "bg": "#0f172a", "speaker": "Narrator", "speakerIcon": "✨", "text": "The ground rumbles! Tense Titan awakens to challenge your grammar!", "bubblePos": "bubble-left"}
            ]
        },
        "lessons": [
            {
                "title": "Past Simple: Regular Verbs & Endings",
                "questions": [
                    ("choice", "Какая форма прошедшего времени у правильного глагола «play»?", ["played", "play", "playing", "plays"], "played"),
                    ("builder", "Соберите предложение: [Yesterday / I / watched / an / interesting / film]", ["Yesterday", "I", "watched", "an", "interesting", "film"], "Yesterday I watched an interesting film"),
                    ("match", "Сопоставьте правильные глаголы в Present и Past:", {"Work": "Worked", "Visit": "Visited", "Clean": "Cleaned", "Listen": "Listened"}, "Work:Worked,Visit:Visited,Clean:Cleaned,Listen:Listened")
                ]
            },
            {
                "title": "Past Simple: Irregular Verbs Mastery",
                "questions": [
                    ("choice", "Какая форма прошедшего времени глагола «go»?", ["went", "goed", "gone", "goes"], "went"),
                    ("builder", "Соберите фразу: [We / bought / delicious / pizza / yesterday]", ["We", "bought", "delicious", "pizza", "yesterday"], "We bought delicious pizza yesterday"),
                    ("match", "Сопоставьте формы неправильных глаголов:", {"See": "Saw", "Eat": "Ate", "Have": "Had", "Make": "Made"}, "See:Saw,Eat:Ate,Have:Had,Make:Made")
                ]
            },
            {
                "title": "Food, Drinks & Ordering at a Cafe",
                "questions": [
                    ("choice", "Как вежливо заказать напиток?", ["Can I have a cup of tea, please?", "Give me tea now", "I take tea", "Tea here quickly"], "Can I have a cup of tea, please?"),
                    ("builder", "Соберите заказ: [I / would / like / a / hot / tomato / soup]", ["I", "would", "like", "a", "hot", "tomato", "soup"], "I would like a hot tomato soup"),
                    ("match", "Сопоставьте блюда и напитки с переводом:", {"Apple juice": "Яблочный сок", "Cheese sandwich": "Бутерброд с сыром", "Green salad": "Зеленый салат", "Still water": "Вода без газа"}, "Apple juice:Яблочный сок,Cheese sandwich:Бутерброд с сыром,Green salad:Зеленый салат,Still water:Вода без газа")
                ]
            },
            {
                "title": "Directions, City Navigation & Transport",
                "questions": [
                    ("choice", "В каком заведении покупают лекарства?", ["Pharmacy", "Bakery", "Cinema", "Library"], "Pharmacy"),
                    ("builder", "Соберите указание маршрута: [Turn / left / at / the / traffic / lights]", ["Turn", "left", "at", "the", "traffic", "lights"], "Turn left at the traffic lights"),
                    ("match", "Сопоставьте городские здания:", {"Hospital": "Больница", "Supermarket": "Супермаркет", "Airport": "Аэропорт", "Railway station": "Вокзал"}, "Hospital:Больница,Supermarket:Супермаркет,Airport:Аэропорт,Railway station:Вокзал")
                ]
            },
            {
                "title": "Future Plans: 'Going to' vs 'Will'",
                "questions": [
                    ("choice", "Выберите верный вариант: I am ___ visit my friend tomorrow.", ["going to", "will", "go", "went to"], "going to"),
                    ("builder", "Соберите предложение о планах: [She / is / going / to / travel / next / summer]", ["She", "is", "going", "to", "travel", "next", "summer"], "She is going to travel next summer"),
                    ("match", "Сопоставьте маркеры будущего времени:", {"Tomorrow": "Завтра", "Next week": "На следующей неделе", "Soon": "Скоро", "In the future": "В будущем"}, "Tomorrow:Завтра,Next week:На следующей неделе,Soon:Скоро,In the future:В будущем")
                ]
            },
            {
                "title": "Comparatives & Superlatives",
                "questions": [
                    ("choice", "Какая сравнительная степень у прилагательного «fast»?", ["faster", "fastest", "more fast", "most fast"], "faster"),
                    ("builder", "Соберите фразу: [London / is / bigger / than / Oxford]", ["London", "is", "bigger", "than", "Oxford"], "London is bigger than Oxford"),
                    ("match", "Сопоставьте степени сравнения:", {"Good": "Better", "Bad": "Worse", "Big": "Bigger", "Hot": "Hotter"}, "Good:Better,Bad:Worse,Big:Bigger,Hot:Hotter")
                ]
            },
            {
                "title": "Jobs, Professions & Workplace",
                "questions": [
                    ("choice", "Кто проектирует здания и мосты?", ["An engineer", "A waiter", "A driver", "A barber"], "An engineer"),
                    ("builder", "Соберите фразу: [He / works / as / a / software / developer]", ["He", "works", "as", "a", "software", "developer"], "He works as a software developer"),
                    ("match", "Сопоставьте профессии:", {"Doctor": "Врач", "Lawyer": "Юрист", "Teacher": "Учитель", "Chef": "Шеф-повар"}, "Doctor:Врач,Lawyer:Юрист,Teacher:Учитель,Chef:Шеф-повар")
                ]
            },
            {
                "title": "Health, Illnesses & At the Doctor",
                "questions": [
                    ("choice", "Что болит, если у человека «headache»?", ["Голова", "Живот", "Горло", "Зуб"], "Голова"),
                    ("builder", "Соберите совет врача: [You / should / drink / plenty / of / water]", ["You", "should", "drink", "plenty", "of", "water"], "You should drink plenty of water"),
                    ("match", "Сопоставьте симптомы:", {"Fever": "Жар", "Cough": "Кашель", "Sore throat": "Больное горло", "Stomachache": "Боль в животе"}, "Fever:Жар,Cough:Кашель,Sore throat:Больное горло,Stomachache:Боль в животе")
                ]
            },
            {
                "title": "Shopping, Clothes & Sizing",
                "questions": [
                    ("choice", "Как спросить размер одежды?", ["What size is this?", "How much color?", "Is this long cloth?", "Where to wear?"], "What size is this?"),
                    ("builder", "Соберите фразу: [Can / I / try / this / jacket / on]", ["Can", "I", "try", "this", "jacket", "on"], "Can I try this jacket on"),
                    ("match", "Сопоставьте предметы гардероба:", {"Jacket": "Куртка", "Shoes": "Обувь", "Shirt": "Рубашка", "Trousers": "Брюки"}, "Jacket:Куртка,Shoes:Обувь,Shirt:Рубашка,Trousers:Брюки")
                ]
            },
            {
                "title": "Hobbies, Sports & Leisure Activities",
                "questions": [
                    ("choice", "С каким спортом используется глагол «play»?", ["Football", "Swimming", "Athletics", "Running"], "Football"),
                    ("builder", "Соберите фразу о досуге: [I / enjoy / playing / the / acoustic / guitar]", ["I", "enjoy", "playing", "the", "acoustic", "guitar"], "I enjoy playing the acoustic guitar"),
                    ("match", "Сопоставьте глаголы с видами активности:", {"Play": "Tennis", "Go": "Swimming", "Do": "Gymnastics", "Read": "Novels"}, "Play:Tennis,Go:Swimming,Do:Gymnastics,Read:Novels")
                ]
            }
        ]
    }

    # ======================================================================
    # УРОВЕНЬ B1 (10 уроков + Comic + Boss)
    # ======================================================================
    curriculum["B1"] = {
        "boss": {
            "boss_name": "Shadow Overlord",
            "boss_title": "Повелитель модальных призраков",
            "boss_emoji": "👻",
            "hp_max": 3,
            "rounds": [
                {
                    "round": 1,
                    "type": "choice",
                    "prompt": "Удар 1! Present Perfect: I have never ___ such a stunning view.",
                    "target_word": "have never ___",
                    "options": ["seen", "saw", "see", "seeing"],
                    "correct_answer": "seen",
                    "time_limit": 4.5
                },
                {
                    "round": 2,
                    "type": "builder",
                    "prompt": "Удар 2! Соберите условие: [If / it / rains / we / will / stay / inside]",
                    "target_word": "First Conditional",
                    "options": ["If", "it", "rains", "we", "will", "stay", "inside", "would"],
                    "correct_answer": "If it rains we will stay inside",
                    "time_limit": 5.0
                },
                {
                    "round": 3,
                    "type": "choice",
                    "prompt": "Добивающий удар! Строгий запрет: You ___ enter this forbidden chamber!",
                    "target_word": "Prohibition",
                    "options": ["mustn't", "don't have to", "might", "should"],
                    "correct_answer": "mustn't",
                    "time_limit": 4.0
                }
            ]
        },
        "comic": {
            "title": "📖 Приключения Алекса: Встреча в Британском музее",
            "frames": [
                {"art": "🏛️🏺", "bg": "#1e293b", "speaker": "Alex", "speakerIcon": "👨‍🎓", "text": "The Rosetta Stone is right before my eyes. Ancient languages tell eternal stories.", "bubblePos": "bubble-right"},
                {"art": "🧙‍♂️📜", "bg": "#334155", "speaker": "Curator", "speakerIcon": "🧙‍♂️", "text": "Few students speak with such precision. You have mastered B1 grammar well.", "bubblePos": "bubble-left"},
                {"art": "✨🔮", "bg": "#0f172a", "speaker": "Alex", "speakerIcon": "👨‍🎓", "text": "I have learned to express nuance and experience without hesitation.", "bubblePos": "bubble-right"},
                {"art": "👻⚔️", "bg": "#1c1917", "speaker": "Narrator", "speakerIcon": "✨", "text": "The Shadow Overlord descends from the vaulted ceiling! Steel your resolve!", "bubblePos": "bubble-left"}
            ]
        },
        "lessons": [
            {
                "title": "Present Perfect: Life Experience",
                "questions": [
                    ("choice", "Выберите верную форму: Have you ever ___ to London?", ["been", "went", "be", "was"], "been"),
                    ("builder", "Соберите предложение: [I / have / visited / three / European / countries]", ["I", "have", "visited", "three", "European", "countries"], "I have visited three European countries"),
                    ("match", "Сопоставьте маркеры времени:", {"Already": "Уже", "Yet": "Еще не", "Just": "Только что", "Never": "Никогда"}, "Already:Уже,Yet:Еще не,Just:Только что,Never:Никогда")
                ]
            },
            {
                "title": "Present Perfect vs Past Simple",
                "questions": [
                    ("choice", "Какой вариант верный, если указано точное время 'yesterday'?", ["I saw him yesterday", "I have seen him yesterday", "I see him yesterday", "I had seen him yesterday"], "I saw him yesterday"),
                    ("builder", "Соберите предложение: [She / moved / to / London / two / years / ago]", ["She", "moved", "to", "London", "two", "years", "ago"], "She moved to London two years ago"),
                    ("match", "Сопоставьте маркеры с грамматическими временами:", {"In 2020": "Past Simple", "Since morning": "Present Perfect", "Last week": "Past Simple", "So far": "Present Perfect"}, "In 2020:Past Simple,Since morning:Present Perfect,Last week:Past Simple,So far:Present Perfect")
                ]
            },
            {
                "title": "Modal Verbs: Obligation & Advice",
                "questions": [
                    ("choice", "Какой глагол выражает дружеский совет?", ["should", "must", "can't", "have to"], "should"),
                    ("builder", "Соберите фразу о правиле: [You / must / fasten / your / seat / belt]", ["You", "must", "fasten", "your", "seat", "belt"], "You must fasten your seat belt"),
                    ("match", "Сопоставьте модальные глаголы со значением:", {"Must": "Строгая обязанность", "Should": "Рекомендация", "Mustn't": "Категорический запрет", "Don't have to": "Отсутствие необходимости"}, "Must:Строгая обязанность,Should:Рекомендация,Mustn't:Категорический запрет,Don't have to:Отсутствие необходимости")
                ]
            },
            {
                "title": "First & Second Conditionals",
                "questions": [
                    ("choice", "Вставьте глагол: If I won a million dollars, I ___ buy a yacht.", ["would", "will", "can", "am"], "would"),
                    ("builder", "Соберите нереальное условие: [If / I / were / you / I / would / apologize]", ["If", "I", "were", "you", "I", "would", "apologize"], "If I were you I would apologize"),
                    ("match", "Сопоставьте части условных предложений:", {"If it freezes": "water turns to ice", "If you study hard": "you will pass", "If I had time": "I would help", "If she called": "he would answer"}, "If it freezes:water turns to ice,If you study hard:you will pass,If I had time:I would help,If she called:he would answer")
                ]
            },
            {
                "title": "Passive Voice in Real Life",
                "questions": [
                    ("choice", "Преобразуйте в пассив: They built this bridge in 1890.", ["This bridge was built in 1890", "This bridge is built in 1890", "This bridge has built in 1890", "This bridge built in 1890"], "This bridge was built in 1890"),
                    ("builder", "Соберите фразу: [English / is / spoken / all / over / the / world]", ["English", "is", "spoken", "all", "over", "the", "world"], "English is spoken all over the world"),
                    ("match", "Сопоставьте активный и пассивный залог:", {"He writes books": "Books are written", "He wrote a letter": "A letter was written", "He will make tea": "Tea will be made", "He has repaired cars": "Cars have been repaired"}, "He writes books:Books are written,He wrote a letter:A letter was written,He will make tea:Tea will be made,He has repaired cars:Cars have been repaired")
                ]
            },
            {
                "title": "Travel, Airports & International Bookings",
                "questions": [
                    ("choice", "Что означает фраза «boarding pass»?", ["Посадочный талон", "Загранпаспорт", "Багажная бирка", "Таможенная декларация"], "Посадочный талон"),
                    ("builder", "Соберите фразу: [Flight / BA204 / is / now / boarding / at / gate / five]", ["Flight", "BA204", "is", "now", "boarding", "at", "gate", "five"], "Flight BA204 is now boarding at gate five"),
                    ("match", "Сопоставьте термины аэропорта:", {"Departure": "Вылет", "Arrival": "Прибытие", "Luggage claim": "Выдача багажа", "Customs": "Таможня"}, "Departure:Вылет,Arrival:Прибытие,Luggage claim:Выдача багажа,Customs:Таможня")
                ]
            },
            {
                "title": "Technology & Digital Communication",
                "questions": [
                    ("choice", "Как перевести «upload a file»?", ["Загрузить файл в сеть", "Удалить файл", "Распечатать файл", "Переименовать файл"], "Загрузить файл в сеть"),
                    ("builder", "Соберите предложение: [Please / enter / your / secure / password / here]", ["Please", "enter", "your", "secure", "password", "here"], "Please enter your secure password here"),
                    ("match", "Сопоставьте IT термины:", {"Download": "Скачать", "Browse": "Просматривать веб", "Attachment": "Вложенный файл", "Account": "Учетная запись"}, "Download:Скачать,Browse:Просматривать веб,Attachment:Вложенный файл,Account:Учетная запись")
                ]
            },
            {
                "title": "Essential Phrasal Verbs in Context",
                "questions": [
                    ("choice", "Что означает фразовый глагол «give up»?", ["Сдаваться, бросать привычку", "Отдавать долг", "Подниматься вверх", "Продолжать делать"], "Сдаваться, бросать привычку"),
                    ("builder", "Соберите фразу: [Do / not / give / up / your / dreams]", ["Do", "not", "give", "up", "your", "dreams"], "Do not give up your dreams"),
                    ("match", "Сопоставьте фразовые глаголы:", {"Look for": "Искать", "Look after": "Присматривать, заботиться", "Turn on": "Включать", "Turn off": "Выключать"}, "Look for:Искать,Look after:Присматривать, заботиться,Turn on:Включать,Turn off:Выключать")
                ]
            },
            {
                "title": "Emotions, Personality & Psychology",
                "questions": [
                    ("choice", "Кто такой «reliable person»?", ["Надежный человек", "Застенчивый человек", "Вспыльчивый человек", "Ленивый человек"], "Надежный человек"),
                    ("builder", "Соберите фразу: [She / is / very / confident / and / ambitious]", ["She", "is", "very", "confident", "and", "ambitious"], "She is very confident and ambitious"),
                    ("match", "Сопоставьте черты характера:", {"Generous": "Щедрый", "Honest": "Честный", "Curious": "Любознательный", "Polite": "Вежливый"}, "Generous:Щедрый,Honest:Честный,Curious:Любознательный,Polite:Вежливый")
                ]
            },
            {
                "title": "Ecology, Climate & Sustainable Living",
                "questions": [
                    ("choice", "Что означает термин «renewable energy»?", ["Возобновляемая энергия", "Ядерная энергия", "Ископаемое топливо", "Потребление энергии"], "Возобновляемая энергия"),
                    ("builder", "Соберите призыв: [We / must / protect / our / fragile / planet]", ["We", "must", "protect", "our", "fragile", "planet"], "We must protect our fragile planet"),
                    ("match", "Сопоставьте экологические термины:", {"Pollution": "Загрязнение", "Recycle": "Перерабатывать", "Deforestation": "Вырубка лесов", "Global warming": "Глобальное потепление"}, "Pollution:Загрязнение,Recycle:Перерабатывать,Deforestation:Вырубка лесов,Global warming:Глобальное потепление")
                ]
            }
        ]
    }

    # ======================================================================
    # УРОВЕНЬ B2 (10 уроков + Comic + Boss)
    # ======================================================================
    curriculum["B2"] = {
        "boss": {
            "boss_name": "Chrono Dragon",
            "boss_title": "Дракон временных парадоксов",
            "boss_emoji": "🐉",
            "hp_max": 3,
            "rounds": [
                {
                    "round": 1,
                    "type": "choice",
                    "prompt": "Удар 1! Third Conditional: If we had known the truth, we ___ differently.",
                    "target_word": "had known -> ___",
                    "options": ["would have acted", "will act", "acted", "had acted"],
                    "correct_answer": "would have acted",
                    "time_limit": 4.5
                },
                {
                    "round": 2,
                    "type": "builder",
                    "prompt": "Удар 2! Соберите сожаление: [I / wish / I / had / taken / that / opportunity]",
                    "target_word": "Past Regret",
                    "options": ["I", "wish", "I", "had", "taken", "that", "opportunity", "would"],
                    "correct_answer": "I wish I had taken that opportunity",
                    "time_limit": 5.0
                },
                {
                    "round": 3,
                    "type": "choice",
                    "prompt": "Финальный удар! Дедукция прошлого: The lights are on; he ___ left the building.",
                    "target_word": "Past deduction",
                    "options": ["can't have", "must have", "should have", "might not"],
                    "correct_answer": "can't have",
                    "time_limit": 4.0
                }
            ]
        },
        "comic": {
            "title": "📖 Приключения Алекса: Тайна старинной библиотеки",
            "frames": [
                {"art": "📚🕯️", "bg": "#1c1917", "speaker": "Alex", "speakerIcon": "👨‍🎓", "text": "Had I not pursued this scholarly quest, I would never have uncovered this hidden manuscript.", "bubblePos": "bubble-right"},
                {"art": "🧙‍♀️✨", "bg": "#292524", "speaker": "Archivist", "speakerIcon": "🧙‍♀️", "text": "Your grasp of intricate structures and idiomatic English is truly remarkable.", "bubblePos": "bubble-left"},
                {"art": "📜🔮", "bg": "#0c0a09", "speaker": "Alex", "speakerIcon": "👨‍🎓", "text": "Language is not merely rules; it is an instrument of persuasion and art.", "bubblePos": "bubble-right"},
                {"art": "🐉⚔️", "bg": "#1f1224", "speaker": "Narrator", "speakerIcon": "✨", "text": "Flames erupt from ancient pages! Chrono Dragon tests your mastery!", "bubblePos": "bubble-left"}
            ]
        },
        "lessons": [
            {
                "title": "Third & Mixed Conditionals in Argumentation",
                "questions": [
                    ("choice", "Выберите форму Third Conditional: If she had studied, she ___ the bar exam.", ["would have passed", "will pass", "passed", "would pass"], "would have passed"),
                    ("builder", "Соберите гипотетическую фразу: [Had / you / told / me / I / would / have / helped]", ["Had", "you", "told", "me", "I", "would", "have", "helped"], "Had you told me I would have helped"),
                    ("match", "Сопоставьте условия с грамматикой:", {"Past cause + Past result": "Third Conditional", "Past cause + Present result": "Mixed Conditional", "Real future condition": "First Conditional", "Hypothetical present": "Second Conditional"}, "Past cause + Past result:Third Conditional,Past cause + Present result:Mixed Conditional,Real future condition:First Conditional,Hypothetical present:Second Conditional")
                ]
            },
            {
                "title": "Past Modals of Deduction & Probability",
                "questions": [
                    ("choice", "Какая фраза выражает уверенность в прошлом событии?", ["He must have known", "He might have known", "He couldn't know", "He should know"], "He must have known"),
                    ("builder", "Соберите предположение: [They / must / have / missed / the / connecting / flight]", ["They", "must", "have", "missed", "the", "connecting", "flight"], "They must have missed the connecting flight"),
                    ("match", "Сопоставьте модальные конструкции:", {"Must have done": "Уверенность (наверняка сделал)", "Can't have done": "Уверенность в невозможности", "Might have done": "Вероятность (возможно сделал)", "Should have done": "Сожаление (следовало сделать)"}, "Must have done:Уверенность (наверняка сделал),Can't have done:Уверенность в невозможности,Might have done:Вероятность (возможно сделал),Should have done:Сожаление (следовало сделать)")
                ]
            },
            {
                "title": "Gerunds vs Infinitives Nuances",
                "questions": [
                    ("choice", "В чем разница: 'remember to do' vs 'remember doing'?", ["помнить сделать vs помнить о содеянном", "забыть сделать vs помнить", "сделать сейчас vs сделать вчера", "нет разницы"], "помнить сделать vs помнить о содеянном"),
                    ("builder", "Соберите фразу: [I / clearly / remember / locking / the / front / door]", ["I", "clearly", "remember", "locking", "the", "front", "door"], "I clearly remember locking the front door"),
                    ("match", "Сопоставьте глаголы с формами:", {"Avoid": "+ Gerund (doing)", "Afford": "+ Infinitive (to do)", "Enjoy": "+ Gerund (doing)", "Decide": "+ Infinitive (to do)"}, "Avoid:+ Gerund (doing),Afford:+ Infinitive (to do),Enjoy:+ Gerund (doing),Decide:+ Infinitive (to do)")
                ]
            },
            {
                "title": "Advanced Passive Structures & Impersonal Reporting",
                "questions": [
                    ("choice", "Как перевести «It is believed that the market will recover»?", ["Считается, что рынок восстановится", "Рынок верит в восстановление", "Мы верим рынку", "Рынок уже восстановился"], "Считается, что рынок восстановится"),
                    ("builder", "Соберите официальное сообщение: [The / suspect / is / thought / to / have / fled / abroad]", ["The", "suspect", "is", "thought", "to", "have", "fled", "abroad"], "The suspect is thought to have fled abroad"),
                    ("match", "Сопоставьте речевые клише:", {"It is alleged that": "Утверждается, что", "He is reported to be": "Сообщается, что он", "It is widely acknowledged": "Широко признано", "It was claimed that": "Заявлялось, что"}, "It is alleged that:Утверждается, что,He is reported to be:Сообщается, что он,It is widely acknowledged:Широко признано,It was claimed that:Заявлялось, что")
                ]
            },
            {
                "title": "Business English & High-Stakes Negotiations",
                "questions": [
                    ("choice", "Что означает термин «win-win situation»?", ["Взаимовыгодное решение", "Односторонняя победа", "Убыточная сделка", "Срыв переговоров"], "Взаимовыгодное решение"),
                    ("builder", "Соберите деловое предложение: [We / propose / a / mutually / beneficial / partnership]", ["We", "propose", "a", "mutually", "beneficial", "partnership"], "We propose a mutually beneficial partnership"),
                    ("match", "Сопоставьте деловые понятия:", {"Revenue": "Выручка", "Stakeholder": "Заинтересованная сторона", "Deadline": "Крайний срок", "Benchmark": "Эталон сравнения"}, "Revenue:Выручка,Stakeholder:Заинтересованная сторона,Deadline:Крайний срок,Benchmark:Эталон сравнения")
                ]
            },
            {
                "title": "Idiomatic Expressions & Figurative Speech",
                "questions": [
                    ("choice", "Что означает идиома «bite the bullet»?", ["Стиснуть зубы и преодолеть трудность", "Укусить пулю", "Начать конфликт", "Быстро сдаться"], "Стиснуть зубы и преодолеть трудность"),
                    ("builder", "Соберите идиому: [It / is / time / to / break / the / ice]", ["It", "is", "time", "to", "break", "the", "ice"], "It is time to break the ice"),
                    ("match", "Сопоставьте идиомы с переводами:", {"Burn the midnight oil": "Засиживаться допоздна за работой", "Hit the nail on the head": "Попасть не в бровь, а в глаз", "Once in a blue moon": "Крайне редко", "Under the weather": "Неважно себя чувствовать"}, "Burn the midnight oil:Засиживаться допоздна за работой,Hit the nail on the head:Попасть не в бровь, а в глаз,Once in a blue moon:Крайне редко,Under the weather:Неважно себя чувствовать")
                ]
            },
            {
                "title": "Relative Clauses: Defining & Non-defining",
                "questions": [
                    ("choice", "В каких придаточных предложениях запятые ОБЯЗАТЕЛЬНЫ?", ["Non-defining (дополнительная информация)", "Defining (определяющая информация)", "Во всех предложениях", "Ни в каких"], "Non-defining (дополнительная информация)"),
                    ("builder", "Соберите сложноподчиненное предложение: [My / brother / who / lives / in / Paris / is / an / architect]", ["My", "brother", "who", "lives", "in", "Paris", "is", "an", "architect"], "My brother who lives in Paris is an architect"),
                    ("match", "Сопоставьте относительные местоимения:", {"Which": "Для неодушевленных предметов", "Who": "Для людей", "Where": "Для мест", "Whose": "Для обозначения принадлежности"}, "Which:Для неодушевленных предметов,Who:Для людей,Where:Для мест,Whose:Для обозначения принадлежности")
                ]
            },
            {
                "title": "Media Literacy & Critical Discourse",
                "questions": [
                    ("choice", "Что такое «clickbait»?", ["Крикливый заголовок-приманка", "Академическая статья", "Достоверная новость", "Видеоинтервью"], "Крикливый заголовок-приманка"),
                    ("builder", "Соберите тезис: [Critical / thinking / prevents / falling / for / disinformation]", ["Critical", "thinking", "prevents", "falling", "for", "disinformation"], "Critical thinking prevents falling for disinformation"),
                    ("match", "Сопоставьте термины медиа:", {"Bias": "Предвзятость", "Source verification": "Проверка источников", "Sensationalism": "Погоня за сенсацией", "Fact-checking": "Проверка фактов"}, "Bias:Предвзятость,Source verification:Проверка источников,Sensationalism:Погоня за сенсацией,Fact-checking:Проверка фактов")
                ]
            },
            {
                "title": "Expressing Regrets & Wishes (Wish / If Only)",
                "questions": [
                    ("choice", "Какая форма глагола нужна после 'I wish' для сожаления о прошлом?", ["Past Perfect (had done)", "Present Simple", "Future Simple", "Past Continuous"], "Past Perfect (had done)"),
                    ("builder", "Соберите фразу сожаления: [If / only / we / had / listened / to / his / advice]", ["If", "only", "we", "had", "listened", "to", "his", "advice"], "If only we had listened to his advice"),
                    ("match", "Сопоставьте конструкции желаний:", {"I wish I knew": "Жаль, что не знаю (настоящее)", "I wish I had known": "Жаль, что не знал (прошлое)", "I wish it would stop": "Хочу, чтобы прекратилось (раздражение)", "If only I were taller": "Если бы я только был выше"}, "I wish I knew:Жаль, что не знаю (настоящее),I wish I had known:Жаль, что не знал (прошлое),I wish it would stop:Хочу, чтобы прекратилось (раздражение),If only I were taller:Если бы я только был выше")
                ]
            },
            {
                "title": "Art, Literature & Aesthetic Critique",
                "questions": [
                    ("choice", "Как описать произведение искусства, вызывающее сильный отклик?", ["Thought-provoking", "Boring", "Plain", "Monotonous"], "Thought-provoking"),
                    ("builder", "Соберите рецензию: [The / masterpiece / captures / human / vulnerability / profoundly]", ["The", "masterpiece", "captures", "human", "vulnerability", "profoundly"], "The masterpiece captures human vulnerability profoundly"),
                    ("match", "Сопоставьте термины критики:", {"Masterpiece": "Шедевр", "Protagonist": "Главный герой", "Metaphor": "Метафора", "Foreshadowing": "Художественное предвестие"}, "Masterpiece:Шедевр,Protagonist:Главный герой,Metaphor:Метафора,Foreshadowing:Художественное предвестие")
                ]
            }
        ]
    }

    # ======================================================================
    # УРОВЕНЬ C1 (10 уроков + Comic + Boss)
    # ======================================================================
    curriculum["C1"] = {
        "boss": {
            "boss_name": "Archdemon Lexicon",
            "boss_title": "Владыка абсолютной инверсии",
            "boss_emoji": "👑",
            "hp_max": 3,
            "rounds": [
                {
                    "round": 1,
                    "type": "choice",
                    "prompt": "Удар 1! Отрицательная инверсия: Rarely ___ such eloquence in public debate.",
                    "target_word": "Rarely ___",
                    "options": ["have I witnessed", "I have witnessed", "witnessed I", "I had witnessed"],
                    "correct_answer": "have I witnessed",
                    "time_limit": 4.5
                },
                {
                    "round": 2,
                    "type": "builder",
                    "prompt": "Удар 2! Соберите инверсию с союзом: [Not / only / did / he / speak / but / he / convinced / all]",
                    "target_word": "Not only did he...",
                    "options": ["Not", "only", "did", "he", "speak", "but", "he", "convinced", "all", "was"],
                    "correct_answer": "Not only did he speak but he convinced all",
                    "time_limit": 5.0
                },
                {
                    "round": 3,
                    "type": "choice",
                    "prompt": "Финальный абсолютный удар! Cleft sentence: What astonished the assembly ___ his composure.",
                    "target_word": "What astonished ___",
                    "options": ["was", "were", "is", "being"],
                    "correct_answer": "was",
                    "time_limit": 4.0
                }
            ]
        },
        "comic": {
            "title": "📖 Приключения Алекса: Триумф дипломата",
            "frames": [
                {"art": "🏛️👑", "bg": "#09090b", "speaker": "Alex", "speakerIcon": "👨‍🎓", "text": "Seldom have I felt such intellectual exhilaration. Every nuance of thought is now articulated effortlessly.", "bubblePos": "bubble-right"},
                {"art": "🎓📜", "bg": "#18181b", "speaker": "High Chancellor", "speakerIcon": "👨‍💼", "text": "Your rhetorical mastery exceeds all expectations. You stand among the elite linguists.", "bubblePos": "bubble-left"},
                {"art": "🏆🌟", "bg": "#27272a", "speaker": "Alex", "speakerIcon": "👨‍🎓", "text": "From greeting phrases to philosophical synthesis — the journey was profound and transformative.", "bubblePos": "bubble-right"},
                {"art": "👑⚔️", "bg": "#3b0764", "speaker": "Narrator", "speakerIcon": "✨", "text": "Archdemon Lexicon ascends for the final battle! Conquer the summit of English mastery!", "bubblePos": "bubble-left"}
            ]
        },
        "lessons": [
            {
                "title": "Negative Inversion & Dramatic Fronting",
                "questions": [
                    ("choice", "Выберите правильный порядок слов: Under no circumstances ___ reveal the classified code.", ["should you", "you should", "you ought", "did you should"], "should you"),
                    ("builder", "Соберите эмфатическую фразу: [Little / did / they / know / what / lay / ahead]", ["Little", "did", "they", "know", "what", "lay", "ahead"], "Little did they know what lay ahead"),
                    ("match", "Сопоставьте маркеры инверсии:", {"Hardly had I arrived": "when the storm broke", "No sooner had he left": "than the phone rang", "Seldom do we see": "such dedication", "Only then did I realize": "the full gravity"}, "Hardly had I arrived:when the storm broke,No sooner had he left:than the phone rang,Seldom do we see:such dedication,Only then did I realize:the full gravity")
                ]
            },
            {
                "title": "Cleft Sentences for Precision & Focus",
                "questions": [
                    ("choice", "Вставьте союз в расщепленное предложение: It was Sarah ___ brought up the issue.", ["who", "which", "whose", "whom"], "who"),
                    ("builder", "Соберите фокусную конструкцию: [All / I / need / is / peace / of / mind]", ["All", "I", "need", "is", "peace", "of", "mind"], "All I need is peace of mind"),
                    ("match", "Сопоставьте типы Cleft sentences:", {"It-cleft": "It was your integrity that inspired us", "Wh-cleft": "What matters most is relentless effort", "Reverse wh-cleft": "Relentless effort is what matters most", "All-cleft": "All he asked for was a fair trial"}, "It-cleft:It was your integrity that inspired us,Wh-cleft:What matters most is relentless effort,Reverse wh-cleft:Relentless effort is what matters most,All-cleft:All he asked for was a fair trial")
                ]
            },
            {
                "title": "The Subjunctive Mood & Formal Mandates",
                "questions": [
                    ("choice", "Какая форма глагола требуется: The committee insisted that he ___ present.", ["be", "is", "was", "will be"], "be"),
                    ("builder", "Соберите официальное требование: [It / is / vital / that / every / citizen / vote]", ["It", "is", "vital", "that", "every", "citizen", "vote"], "It is vital that every citizen vote"),
                    ("match", "Сопоставьте сослагательные фразы:", {"Come what may": "Будь что будет", "Be that as it may": "Как бы то ни было", "Lest we forget": "Дабы нам не забыть", "God forbid": "Не дай Бог"}, "Come what may:Будь что будет,Be that as it may:Как бы то ни было,Lest we forget:Дабы нам не забыть,God forbid:Не дай Бог")
                ]
            },
            {
                "title": "Academic Discourse & Rhetorical Synthesis",
                "questions": [
                    ("choice", "Что выражает вводная конструкция «Notwithstanding the aforementioned findings»?", ["Несмотря на вышеупомянутые выводы", "В согласии с выводами", "Благодаря результатам", "Вместо упомянутого"], "Несмотря на вышеупомянутые выводы"),
                    ("builder", "Соберите научный тезис: [The / empirical / evidence / corroborates / our / initial / hypothesis]", ["The", "empirical", "evidence", "corroborates", "our", "initial", "hypothesis"], "The empirical evidence corroborates our initial hypothesis"),
                    ("match", "Сопоставьте академические коннекторы:", {"Furthermore": "Более того", "Conversely": "Напротив / с другой стороны", "Hitherto": "До настоящего времени", "Albeit": "Хотя и / пусть даже"}, "Furthermore:Более того,Conversely:Напротив / с другой стороны,Hitherto:До настоящего времени,Albeit:Хотя и / пусть даже")
                ]
            },
            {
                "title": "Advanced Collocations & Fixed Lexical Bundles",
                "questions": [
                    ("choice", "Какое прилагательное образует устойчивую пару со словом «denial»?", ["plausible", "likely", "probable", "believable"], "plausible"),
                    ("builder", "Соберите устойчивое сочетание: [He / cast / doubt / on / the / credibility / of / the / report]", ["He", "cast", "doubt", "on", "the", "credibility", "of", "the", "report"], "He cast doubt on the credibility of the report"),
                    ("match", "Сопоставьте коллокации уровня C1:", {"Blatant lie": "Вопиющая ложь", "Vigorous debate": "Ожесточенные дебаты", "Unprecedented scale": "Беспрецедентный масштаб", "Mounting pressure": "Нарастающее давление"}, "Blatant lie:Вопиющая ложь,Vigorous debate:Ожесточенные дебаты,Unprecedented scale:Беспрецедентный масштаб,Mounting pressure:Нарастающее давление")
                ]
            },
            {
                "title": "Diplomatic Language & Nuances of Hedging",
                "questions": [
                    ("choice", "Какое высказывание наиболее дипломатично и смягчено (hedged)?", ["It would appear that there has been an oversight", "You made a stupid mistake", "You are totally wrong", "This is completely flawed"], "It would appear that there has been an oversight"),
                    ("builder", "Соберите дипломатичное возражение: [With / all / due / respect / I / beg / to / differ]", ["With", "all", "due", "respect", "I", "beg", "to", "differ"], "With all due respect I beg to differ"),
                    ("match", "Сопоставьте техники хеджирования:", {"Tentative verbs": "suggest, indicate, imply", "Modal adverbs": "presumably, conceivably, arguably", "Approximators": "broadly, substantially, virtually", "Distance phrases": "It is widely claimed that"}, "Tentative verbs:suggest, indicate, imply,Modal adverbs:presumably, conceivably, arguably,Approximators:broadly, substantially, virtually,Distance phrases:It is widely claimed that")
                ]
            },
            {
                "title": "Ellipsis, Substitution & Cohesion",
                "questions": [
                    ("choice", "Как избежать повторения глагола в предложении: 'She can play the violin and he can ___'?", ["do so too", "play too", "also play it", "make it"], "do so too"),
                    ("builder", "Соберите лаконичную конструкцию: [Many / applied / but / only / few / were / accepted]", ["Many", "applied", "but", "only", "few", "were", "accepted"], "Many applied but only few were accepted"),
                    ("match", "Сопоставьте средства когезии:", {"Nominal substitution": "one / ones", "Verbal substitution": "do so / did so", "Clausal substitution": "so / not", "Ellipsis": "Опущение понятного элемента"}, "Nominal substitution:one / ones,Verbal substitution:do so / did so,Clausal substitution:so / not,Ellipsis:Опущение понятного элемента")
                ]
            },
            {
                "title": "Compound Adjectives & Evocative Lexis",
                "questions": [
                    ("choice", "Как перевести составное прилагательное «far-reaching consequences»?", ["Далеко идущие последствия", "Далекие расстояния", "Незначительные последствия", "Трудные выводы"], "Далеко идущие последствия"),
                    ("builder", "Соберите экспрессивное высказывание: [The / presentation / was / truly / awe / inspiring]", ["The", "presentation", "was", "truly", "awe", "inspiring"], "The presentation was truly awe inspiring"),
                    ("match", "Сопоставьте составные эпитеты:", {"Short-sighted": "Близорукий / недальновидный", "Heart-wrenching": "Душераздирающий", "Mind-boggling": "Ошеломляющий", "Self-explanatory": "Говорящий сам за себя"}, "Short-sighted:Близорукий / недальновидный,Heart-wrenching:Душераздирающий,Mind-boggling:Ошеломляющий,Self-explanatory:Говорящий сам за себя")
                ]
            },
            {
                "title": "Philosophy, Ethics & Existential Dilemmas",
                "questions": [
                    ("choice", "Что лежит в основе утилитаризма (utilitarian ethics)?", ["The greatest happiness for the greatest number", "Individual wealth alone", "Strict obedience to kings", "Random chance"], "The greatest happiness for the greatest number"),
                    ("builder", "Соберите философский парадокс: [The / only / constant / in / life / is / change]", ["The", "only", "constant", "in", "life", "is", "change"], "The only constant in life is change"),
                    ("match", "Сопоставьте этические категории:", {"Altruism": "Бескорыстная забота о благе других", "Pragmatism": "Оценка по практическим результатам", "Determinism": "Учение о всеобщей причинности", "Epistemology": "Теория познания"}, "Altruism:Бескорыстная забота о благе других,Pragmatism:Оценка по практическим результатам,Determinism:Учение о всеобщей причинности,Epistemology:Теория познания")
                ]
            },
            {
                "title": "Stylistic Mastery & The Art of Public Oratory",
                "questions": [
                    ("choice", "Какой риторический прием использует повтор фразы в начале смежных предложений?", ["Anaphora", "Alliteration", "Oxymoron", "Hyperbole"], "Anaphora"),
                    ("builder", "Соберите афоризм оратора: [Speech / is / silver / but / silence / is / golden]", ["Speech", "is", "silver", "but", "silence", "is", "golden"], "Speech is silver but silence is golden"),
                    ("match", "Сопоставьте стилистические фигуры:", {"Chiasmus": "Перекрестный повтор (инверсия мысли)", "Tricolon": "Риторическая триада из трех элементов", "Litotes": "Преуменьшение через двойное отрицание", "Antithesis": "Резкое смысловое противопоставление"}, "Chiasmus:Перекрестный повтор (инверсия мысли),Tricolon:Риторическая триада из трех элементов,Litotes:Преуменьшение через двойное отрицание,Antithesis:Резкое смысловое противопоставление")
                ]
            }
        ]
    }

    return curriculum


def seed_database():
    print(f"{CYAN}--- Инициализация структуры базы данных ---{RESET}")
    Base.metadata.create_all(bind=engine)
    print(f"{GREEN}✓ Все таблицы успешно созданы/проверены в SQLite/PostgreSQL!{RESET}")

    db = SessionLocal()
    try:
        print(f"{CYAN}--- Полная перезапись базы данных: Масштаб 50 уроков + 5 комиксов + 5 эпических боссов ---{RESET}")

        # Полная очистка сущностей дорожки для чистого и согласованного наполнения
        db.query(Question).delete()
        db.query(Progress).delete()
        db.query(Lesson).delete()
        db.commit()

        # 1. Пользователи
        teacher = db.query(User).filter_by(email="teacher@mkp.by").first()
        if not teacher:
            teacher = User(
                email="teacher@mkp.by",
                password_hash=get_password_hash("teacher123"),
                role="teacher",
                xp=3500,
                lives=5,
                streak_days=21,
                last_active_date="2026-10-15"
            )
            db.add(teacher)
        else:
            teacher.password_hash = get_password_hash("teacher123")

        student = db.query(User).filter_by(email="student@mkp.by").first()
        if not student:
            student = User(
                email="student@mkp.by",
                password_hash=get_password_hash("student123"),
                role="student",
                xp=250,
                lives=5,
                streak_days=5,
                last_active_date="2026-10-15"
            )
            db.add(student)
        else:
            student.password_hash = get_password_hash("student123")
            student.lives = 5

        db.flush()

        # 2. Достижения
        ach_definitions = [
            ("first_step", "Первые шаги", "Пройдите свой самый первый интерактивный урок на платформе."),
            ("perfect_streak", "Огонь знаний", "Поддерживайте непрерывную серию занятий в течение 3 дней подряд."),
            ("sniper", "Снайпер", "Завершите интерактивный урок без единой допущенной ошибки."),
            ("erudite_100", "Эрудит", "Наберите суммарно 100 очков опыта (XP) на платформе."),
            ("comic_reader", "Знаток историй", "Прочитайте интерактивный комикс в конце учебного модуля."),
            ("boss_slayer_a1", "Победитель Гоблина", "Одолейте босса уровня A1: Grammar Goblin в 3 раундах!"),
            ("boss_slayer_a2", "Сокрушитель Титана", "Одолейте босса уровня A2: Tense Titan в 3 раундах!"),
            ("boss_slayer_b1", "Охотник на призраков", "Одолейте босса уровня B1: Shadow Overlord!"),
            ("boss_slayer_b2", "Истребитель Драконов", "Одолейте босса уровня B2: Chrono Dragon!"),
            ("boss_slayer_c1", "Владыка Лексикона", "Одолейте финального архидемона C1: Archdemon Lexicon!"),
        ]
        for code, title, desc in ach_definitions:
            if not db.query(Achievement).filter_by(code=code).first():
                db.add(Achievement(code=code, title=title, description=desc))
        db.flush()

        # 3. Наполнение уровней A1, A2, B1, B2, C1
        data = build_curriculum_data()
        total_lessons_count = 0
        total_questions_count = 0
        first_lesson_obj = None

        for level_code in ["A1", "A2", "B1", "B2", "C1"]:
            lvl_info = data[level_code]
            print(f"{YELLOW}► Заполнение уровня {level_code}: 10 уроков + Comic + Boss...{RESET}")

            # 10 регулярных уроков
            for idx, lesson_raw in enumerate(lvl_info["lessons"], start=1):
                lesson = Lesson(
                    level=level_code,
                    title=lesson_raw["title"],
                    order_index=idx,
                    is_published=True,
                    node_type="lesson"
                )
                db.add(lesson)
                db.flush()
                total_lessons_count += 1
                if level_code == "A1" and idx == 1:
                    first_lesson_obj = lesson

                # 3 упражнения: choice, builder, match
                for q_type, prompt, options, correct in lesson_raw["questions"]:
                    opts_json = json.dumps(options, ensure_ascii=False) if isinstance(options, (list, dict)) else options
                    q = Question(
                        lesson_id=lesson.id,
                        question_type=q_type,
                        prompt=prompt,
                        options_json=opts_json,
                        correct_answer=correct
                    )
                    db.add(q)
                    total_questions_count += 1

            # 11-й узел: Comic Node
            comic_data = lvl_info["comic"]
            comic_lesson = Lesson(
                level=level_code,
                title=comic_data["title"],
                order_index=11,
                is_published=True,
                node_type="comic_node",
                content_data=json.dumps(comic_data["frames"], ensure_ascii=False)
            )
            db.add(comic_lesson)
            total_lessons_count += 1

            # 12-й узел: Boss Node (3 раунда)
            boss_data = lvl_info["boss"]
            boss_lesson = Lesson(
                level=level_code,
                title=f"⚔️ БОСС {level_code}: {boss_data['boss_name']}",
                order_index=12,
                is_published=True,
                node_type="boss_node",
                content_data=json.dumps(boss_data, ensure_ascii=False)
            )
            db.add(boss_lesson)
            db.flush()
            total_lessons_count += 1

            # Добавляем вопросы раундов босса
            for r in boss_data["rounds"]:
                q_opts = json.dumps(r["options"], ensure_ascii=False)
                db.add(Question(
                    lesson_id=boss_lesson.id,
                    question_type=r.get("type", "choice"),
                    prompt=f"[Раунд {r['round']}/3] {r['prompt']}",
                    options_json=q_opts,
                    correct_answer=r["correct_answer"]
                ))
                total_questions_count += 1

        # Отметим первый урок A1 пройденным для комфортного старта демонстрации
        if first_lesson_obj:
            prog1 = Progress(
                user_id=student.id,
                lesson_id=first_lesson_obj.id,
                errors_count=0,
                earned_xp=100,
                is_completed=True
            )
            db.add(prog1)

        # Начальный словарь
        sample_words = [
            ("persistent", "настойчивый, упорный", "A CCG master remains persistent even against brutal bosses."),
            ("artifact", "артефакт, реликвия", "Ancient cards hold mystical artifacts of English grammar."),
            ("resilience", "стойкость, жизнестойкость", "Your hearts reflect your linguistic resilience."),
            ("mastery", "мастерство, превосходство", "Through rigorous practice, language mastery is attained.")
        ]
        for w, tr, ctx in sample_words:
            if not db.query(DictionaryWord).filter_by(user_id=student.id, word=w).first():
                db.add(DictionaryWord(user_id=student.id, word=w, translation=tr, context_sentence=ctx, created_at="2026-10-15 02:00:00"))

        db.commit()
        print(f"\n{BOLD}{GREEN}======================================================{RESET}")
        print(f"{BOLD}{GREEN}✓ БАЗА ДАННЫХ УСПЕШНО МАСШТАБИРОВАНА НА 50 УРОКОВ!{RESET}")
        print(f"{GREEN}✓ Уровней сформировано: 5 (A1, A2, B1, B2, C1)")
        print(f"✓ Всего узлов на карте: {total_lessons_count} (50 уроков + 5 комиксов + 5 эпических боссов)")
        print(f"✓ Всего интерактивных заданий в базе: {total_questions_count}")
        print(f"{BOLD}{GREEN}======================================================{RESET}\n")

    except Exception as e:
        db.rollback()
        print(f"\033[91m[ОШИБКА] Не удалось наполнить базу данных: {e}{RESET}")
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
