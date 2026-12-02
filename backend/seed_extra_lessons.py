"""
Дополнительный каталог из 36 уроков (по 6 новых уроков на каждый уровень A1–C2)
для расширения учебной программы EngTruck ровно до 10 уроков на курс (60 уроков в БД).
"""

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


def get_extra_lessons_by_level():
    """Возвращает 6 новых тематических уроков (с 7 вопросами каждый) для A1, A2, B1, B2, C1, C2."""
    return {
        # ==================================================================
        # A1 (дополнительные 6 уроков -> вместе с 4 базовыми = 10 уроков)
        # ==================================================================
        "A1": {
            "articles_numbers": {
                "title": "Артикли a/an/the и числительные",
                "description": "Неопределённый и определённый артикли, единственное и множественное число существительных, счёт от 1 до 100.",
                "theory_text": (
                    "Артикль **a** ставится перед согласным звуком (*a book, a university*), **an** — перед гласным (*an apple, an hour*).\n"
                    "**the** указывает на конкретный, уже известный предмет (*Open the door!*).\n"
                    "Множественное число обычно образуется через **-s / -es**: *one coin → two coins, box → boxes*."
                ),
                "questions": [
                    q("choice", "Выберите верный артикль: I have ___ umbrella and ___ warm coat.",
                      ["an / a", "a / an", "a / a", "the / an"], "an / a", 1,
                      "Слово «umbrella» начинается с гласного звука [ʌ] → «an», «warm» с согласного → «a»."),
                    q("match", "Сопоставьте числительные и существительные с переводом:",
                      {"Twelve coins": "Двенадцать монет", "Twenty pages": "Двадцать страниц", "An old key": "Старый ключ", "The red door": "Красная дверь"},
                      "Twelve coins:Двенадцать монет,Twenty pages:Двадцать страниц,An old key:Старый ключ,The red door:Красная дверь", 1,
                      "Перед гласным звуком (old) используется артикль «an»."),
                    q("choice", "Выберите верное множественное число: There are five ___ on the shelf.",
                      ["boxes", "boxs", "box", "boxeses"], "boxes", 2,
                      "Существительные на -s, -x, -ch, -sh во множественном числе получают окончание «-es»."),
                    q("builder", "Соберите фразу, отбросив лишнее: «Откройте, пожалуйста, большое окно»",
                      ["Please", "open", "the", "big", "window", "an", "are"], "Please open the big window", 2,
                      "Мы просим открыть конкретное окно в комнате, поэтому ставим определённый артикль «the»."),
                    q("translation", "Переведите на английский: «У меня есть три интересные книги»",
                      {"direction": "RU -> EN", "hint": "interesting books"},
                      "I have three interesting books", 3,
                      "После числительных «three» неопределённый артикль не ставится, а к существительному добавляется «-s»."),
                    q("qa", "Прочитайте записку лавочника и ответьте: «How many silver rings are left?»",
                      {
                          "passage": "Shop note: Yesterday I had fifteen silver rings and ten gold coins. Today a traveler bought five silver rings.",
                          "choices": ["Ten silver rings", "Fifteen silver rings", "Five gold coins", "Twenty rings"]
                      },
                      "Ten silver rings", 3,
                      "Было 15 колец, путник купил 5: 15 − 5 = 10 (ten silver rings)."),
                    q("listening", "Прослушайте фразу и запишите её точно на английском:",
                      {"mode": "dictation", "voice": VOICES[0], "translation_ru": "На столе лежат два яблока и старая карта."},
                      "There are two apples and an old map on the table", 4,
                      "Обратите внимание на «an old map» перед гласным звуком и «There are» для множественного числа.",
                      "/static/audio/a1_x2_q7.mp3"),
                ],
            },
            "family_appearance": {
                "title": "Семья, люди и внешность",
                "description": "Члены семьи, притяжательный падеж 's, притяжательные местоимения и описание внешности.",
                "theory_text": (
                    "Притяжательный падеж **'s** показывает принадлежность: *my sister's bag* (сумка моей сестры).\n"
                    "Для описания внешности используют глагол **have got / has got**: *She has got green eyes and long dark hair.*"
                ),
                "questions": [
                    q("choice", "Выберите верную форму: My brother ___ tall and ___ short dark hair.",
                      ["is / has", "are / have", "has / is", "am / has"], "is / has", 1,
                      "Рост описывается через глагол «to be» (is tall), а волосы и глаза — через «has»."),
                    q("match", "Сопоставьте родственников и слова внешности с переводом:",
                      {"Cousin": "Двоюродный брат или сестра", "Daughter": "Дочь", "Curly hair": "Кудрявые волосы", "Kind eyes": "Добрые глаза"},
                      "Cousin:Двоюродный брат или сестра,Daughter:Дочь,Curly hair:Кудрявые волосы,Kind eyes:Добрые глаза", 1,
                      "Слово «cousin» универсально обозначает как кузена, так и кузину."),
                    q("choice", "Как правильно сказать «дом моего дяди»?",
                      ["my uncle's house", "my house uncle", "my uncles house's", "house of uncle's"], "my uncle's house", 2,
                      "Для одного владельца в конце слова ставится апостроф и -s: «my uncle's house»."),
                    q("builder", "Соберите предложение (лишние слова не берите): «У нашей бабушки очень добрая улыбка»",
                      ["Our", "grandmother", "has", "a", "very", "kind", "smile", "have", "are"], "Our grandmother has a very kind smile", 2,
                      "«Our grandmother» — 3-е лицо единственного числа, поэтому нужен глагол «has»."),
                    q("translation", "Переведите на английский: «Моего младшего брата зовут Павел»",
                      {"direction": "RU -> EN", "hint": "My younger brother's name..."},
                      "My younger brother's name is Pavel", 3,
                      "Конструкция «my younger brother's name is...» естественно передаёт принадлежность."),
                    q("qa", "Прочитайте описание и ответьте: «Who wears glasses in the family?»",
                      {
                          "passage": "My family photo: My father is a doctor with short grey hair. My mother has long blonde hair and wears round glasses. My sister is ten and loves painting.",
                          "choices": ["The mother", "The father", "The sister", "Everyone"]
                      },
                      "The mother", 3,
                      "В описании указано: «My mother has long blonde hair and wears round glasses»."),
                    q("listening", "Прослушайте описание и запишите фразу целиком:",
                      {"mode": "dictation", "voice": VOICES[1], "translation_ru": "У моей старшей сестры голубые глаза и светлые волосы."},
                      "My elder sister has blue eyes and fair hair", 4,
                      "Слово «hair» (волосы) в английском неисчисляемое, артикль перед ним не ставится.",
                      "/static/audio/a1_x3_q7.mp3"),
                ],
            },
            "daily_routine": {
                "title": "Повседневная рутина (Present Simple)",
                "description": "Привычки, распорядок дня, наречия частоты (always, usually, often, never) и вопросы с Do / Does.",
                "theory_text": (
                    "Наречия частоты (**always, usually, often, sometimes, never**) ставятся **перед** смысловым глаголом, но **после** глагола *to be*: *I usually wake up at 7. She is always on time.*"
                ),
                "questions": [
                    q("choice", "Выберите верное место для наречия: Tom ___ his homework after dinner.",
                      ["usually does", "does usually", "usually do", "is usually do"], "usually does", 1,
                      "Наречие «usually» ставится перед смысловым глаголом «does»."),
                    q("match", "Сопоставьте действия распорядка дня с переводом:",
                      {"Wake up": "Просыпаться", "Brush teeth": "Чистить зубы", "Go to work": "Идти на работу", "Fall asleep": "Засыпать"},
                      "Wake up:Просыпаться,Brush teeth:Чистить зубы,Go to work:Идти на работу,Fall asleep:Засыпать", 1,
                      "Обратите внимание на беспредложный устойчивый оборот «go to work»."),
                    q("choice", "Выберите верный вопрос о распорядке: ___ your father read newspapers in the morning?",
                      ["Does", "Do", "Is", "Has"], "Does", 2,
                      "Для подлежащего «your father» (he) в Present Simple вопросах нужен вспомогательный глагол «Does»."),
                    q("builder", "Соберите предложение, отбросив ловушки: «Мы никогда не опаздываем на утренние уроки»",
                      ["We", "are", "never", "late", "for", "morning", "lessons", "do", "always"], "We are never late for morning lessons", 3,
                      "При глаголе «are» наречие «never» ставится сразу после него: «We are never late»."),
                    q("translation", "Переведите на английский: «Она обычно встаёт в семь часов и готовит завтрак»",
                      {"direction": "RU -> EN"},
                      "She usually gets up at seven o'clock and makes breakfast", 3,
                      "В 3-м лице глаголы получают окончание -s: «gets up», «makes»."),
                    q("qa", "Прочитайте дневник и ответьте: «What does Leo do immediately after breakfast?»",
                      {
                          "passage": "Leo's routine: He wakes up at 6:45, takes a cold shower, and eats breakfast at 7:15. Right after breakfast, he walks his dog in the park before catching the bus.",
                          "choices": ["He walks his dog in the park", "He takes a cold shower", "He wakes up", "He catches a train"]
                      },
                      "He walks his dog in the park", 4,
                      "В тексте чётко сказано: «Right after breakfast, he walks his dog in the park»."),
                    q("listening", "Прослушайте фразу о распорядке дня и запишите её:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Каждый вечер я читаю книгу перед сном."},
                      "Every evening I read a book before bed", 4,
                      "Устойчивое выражение «перед сном» — «before bed» (без артикля).",
                      "/static/audio/a1_x4_q7.mp3"),
                ],
            },
            "home_prepositions": {
                "title": "Дом, комнаты и предлоги места",
                "description": "Названия комнат и мебели, конструкция There is / There are, детальные предлоги under, above, behind, in front of.",
                "theory_text": (
                    "**There is** используется для единственного числа (*There is a fireplace in the hall*).\n"
                    "**There are** — для множественного (*There are two armchairs near the window*).\n"
                    "Предлоги: **under** (под), **above** (над), **in front of** (перед), **behind** (позади)."
                ),
                "questions": [
                    q("choice", "Выберите верный предлог: The warm carpet is ___ the wooden table.",
                      ["under", "between", "into", "among"], "under", 1,
                      "Ковёр лежит на полу под столом — для этого используется «under»."),
                    q("match", "Сопоставьте комнаты и предметы мебели с переводом:",
                      {"Kitchen": "Кухня", "Armchair": "Кресло", "Bookshelf": "Книжная полка", "Fireplace": "Камин"},
                      "Kitchen:Кухня,Armchair:Кресло,Bookshelf:Книжная полка,Fireplace:Камин", 1,
                      "Слово «bookshelf» образовано сложением «book» + «shelf»."),
                    q("choice", "Заполните пропуск: ___ a large mirror above the fireplace in our living room.",
                      ["There is", "There are", "It have", "Here are"], "There is", 2,
                      "Подлежащее «a large mirror» в единственном числе требует «There is»."),
                    q("builder", "Соберите предложение, исключив лишние слова: «Перед нашим домом есть маленький зелёный сад»",
                      ["There", "is", "a", "small", "green", "garden", "in", "front", "of", "our", "house", "are", "behind"], "There is a small green garden in front of our house", 3,
                      "Предлог «перед» состоит из трёх слов: «in front of»."),
                    q("translation", "Переведите на английский: «На стене над диваном висят две картины»",
                      {"direction": "RU -> EN", "hint": "There are two paintings..."},
                      "There are two paintings on the wall above the sofa", 3,
                      "Не забывайте: на поверхности стены — «on the wall», над диваном — «above the sofa»."),
                    q("qa", "Прочитайте объявление об аренде и ответьте: «Where is the balcony?»",
                      {
                          "passage": "Cozy cottage for rent: Downstairs there is a bright kitchen and a dining room. Upstairs you will find two bedrooms and a quiet study with a sunny balcony facing the lake.",
                          "choices": ["In the upstairs study", "Next to the kitchen", "In the dining room", "Behind the cottage"]
                      },
                      "In the upstairs study", 4,
                      "Кабинет с солнечным балконом («a quiet study with a sunny balcony») находится наверху (upstairs)."),
                    q("listening", "Прослушайте описание комнаты и запишите фразу:",
                      {"mode": "dictation", "voice": VOICES[3], "translation_ru": "Старый деревянный сундук стоит позади кресла."},
                      "An old wooden chest is behind the armchair", 4,
                      "Предлог «позади» переводится словом «behind» без дополнительных предлогов.",
                      "/static/audio/a1_x7_q7.mp3"),
                ],
            },
            "hobbies_can": {
                "title": "Хобби, умения и модальный глагол Can",
                "description": "Увлечения, спорт, музыкальные инструменты, выражение способностей и просьб через can / can't.",
                "theory_text": (
                    "Модальный глагол **can** не изменяется по лицам (никаких *-s*) и требует инфинитива **без to**: *He can swim well. Can you play the guitar?*\n"
                    "После *like / love / enjoy* для хобби ставится **-ing**: *I enjoy reading.*"
                ),
                "questions": [
                    q("choice", "Найдите верную фразу: My friend ___ the piano very well, and he ___ sing too.",
                      ["can play / can", "can to play / cans", "cans play / can", "play can / can"], "can play / can", 1,
                      "После модального глагола «can» частица «to» и окончание «-s» не употребляются."),
                    q("match", "Сопоставьте хобби и увлечения с переводом:",
                      {"Swimming": "Плавание", "Gardening": "Садоводство", "Chess": "Шахматы", "Photography": "Фотография"},
                      "Swimming:Плавание,Gardening:Садоводство,Chess:Шахматы,Photography:Фотография", 1,
                      "С названиями игр (chess) артикль не употребляется: «play chess»."),
                    q("choice", "Какой вариант грамматически верный для увлечений?",
                      ["She enjoys painting landscapes.", "She enjoys to paint landscapes.", "She enjoy painting landscapes.", "She is enjoy paint landscapes."], "She enjoys painting landscapes.", 2,
                      "После глагола «enjoy» используется форма с окончанием «-ing» (герундий), а для She нужно «enjoys»."),
                    q("builder", "Соберите вопрос (лишнее отбросьте): «Умеешь ли ты кататься на велосипеде?»",
                      ["Can", "you", "ride", "a", "bicycle", "to", "does"], "Can you ride a bicycle", 2,
                      "В вопросе с «Can» он сразу выносится на первое место без вспомогательного «do/does»."),
                    q("translation", "Переведите на английский: «Я не умею готовить пиццу, но люблю рисовать»",
                      {"direction": "RU -> EN"},
                      "I cannot cook pizza but I love drawing", 3,
                      "«cannot» (или «can't») + инфинитив без to, а после «love» естественно звучит «drawing»."),
                    q("qa", "Прочитайте анкету и ответьте: «Which activity can Oliver NOT do yet?»",
                      {
                          "passage": "Club profile — Oliver: I love outdoor sports. I can swim across the lake and play tennis quite well, but I can't ski because there is rarely snow in my town.",
                          "choices": ["Ski", "Swim", "Play tennis", "Run"]
                      },
                      "Ski", 3,
                      "Оливер прямо признаётся: «but I can't ski»."),
                    q("listening", "Прослушайте реплику о талантах и запишите её:",
                      {"mode": "dictation", "voice": VOICES[0], "translation_ru": "Она умеет бегло говорить на двух иностранных языках."},
                      "She can speak two foreign languages fluently", 4,
                      "Наречие «fluently» (бегло) ставится в конце фразы после дополнения.",
                      "/static/audio/a1_x8_q7.mp3"),
                ],
            },
            "a1_final_exam": {
                "title": "Итоговое испытание уровня A1",
                "description": "Комплексная проверка всей базы A1: To Be, Present Simple, Present Continuous, артикли, предлоги и модальный can.",
                "theory_text": (
                    "На итоговом рубеже A1 важно не путать:\n"
                    "- **Факты и привычки** (*Present Simple*: *He works every day*)\n"
                    "- **Действия сейчас** (*Present Continuous*: *He is working right now*)\n"
                    "- **Планы** (*be going to*) и **умения** (*can/can't*)."
                ),
                "questions": [
                    q("choice", "Выберите верное сочетание времён: Usually Nina ___ tea, but today she ___ coffee.",
                      ["drinks / is drinking", "is drinking / drinks", "drink / drinking", "drinks / drinks"], "drinks / is drinking", 2,
                      "Регулярное действие («usually») → Present Simple; исключение прямо сейчас («today») → Present Continuous."),
                    q("match", "Сопоставьте ключевые маркеры времени с их значением:",
                      {"Right now": "Прямо сейчас", "Every Monday": "Каждый понедельник", "Next weekend": "На следующих выходных", "At the moment": "В данный момент"},
                      "Right now:Прямо сейчас,Every Monday:Каждый понедельник,Next weekend:На следующих выходных,At the moment:В данный момент", 2,
                      "«Right now» и «At the moment» — сигналы Present Continuous."),
                    q("choice", "Выберите правильный вариант: How many brothers ___ your best friend ___?",
                      ["does / have", "do / has", "is / have", "does / has"], "does / have", 3,
                      "При наличии вспомогательного «does» смысловой глагол возвращается в начальную форму «have»."),
                    q("builder", "Соберите предложение без лишних слов: «В субботу утром мы собираемся испечь вкусный торт»",
                      ["On", "Saturday", "morning", "we", "are", "going", "to", "bake", "a", "tasty", "cake", "in", "will"], "On Saturday morning we are going to bake a tasty cake", 4,
                      "С днём недели («Saturday morning») всегда используется предлог «on»."),
                    q("translation", "Переведите на английский: «Под деревянным столом сидит маленький белый кот»",
                      {"direction": "RU -> EN", "hint": "Используйте There is или прямое подлежащее"},
                      "There is a small white cat sitting under the wooden table", 4,
                      "Комбинация оборота наличия «There is» и предлога места «under»."),
                    q("qa", "Прочитайте историю дня и ответьте: «Why is Martin wearing a warm jacket today?»",
                      {
                          "passage": "Martin usually rides his bike to college in a light T-shirt. However, it is cold and windy this morning, so he is waiting for the bus and wearing a thick jacket.",
                          "choices": ["Because it is cold and windy", "Because his bike is broken", "Because he goes to the mountains", "Because it is Sunday"]
                      },
                      "Because it is cold and windy", 4,
                      "Причина указана в предложении: «However, it is cold and windy this morning...»."),
                    q("listening", "Контрольный диктант A1 — запишите услышанную фразу:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Мои друзья сейчас играют в шахматы в гостиной."},
                      "My friends are playing chess in the living room now", 5,
                      "Проверьте окончание множественного числа «friends», связку «are playing» и «in the living room».",
                      "/static/audio/a1_x10_q7.mp3"),
                ],
            },
        },

        # ==================================================================
        # A2 (дополнительные 6 уроков -> вместе с 4 базовыми = 10 уроков)
        # ==================================================================
        "A2": {
            "past_regular": {
                "title": "Прошлое: правильные глаголы (Past Simple)",
                "description": "Окончание -ed, правописание удвоений и -ied, отрицания и вопросы с вспомогательным did / didn't.",
                "theory_text": (
                    "В **Past Simple** к правильным глаголам добавляется **-ed**: *worked, played, tried (y → ied), stopped*.\n"
                    "В вопросах и отрицаниях появляется **did / didn't**, и основной глагол теряет *-ed*: *Did you visit Minsk? I didn't watch TV.*"
                ),
                "questions": [
                    q("choice", "Выберите верное написание формы прошлого времени от «study» и «stop»:",
                      ["studied / stopped", "studyed / stoped", "studied / stoped", "studid / stopped"], "studied / stopped", 1,
                      "После согласной -y меняется на -ied (studied), а краткий ударный слог удваивает согласную (stopped)."),
                    q("match", "Сопоставьте маркеры прошлого времени с переводом:",
                      {"Yesterday": "Вчера", "Two days ago": "Два дня назад", "Last winter": "Прошлой зимой", "Earlier today": "Сегодня ранее"},
                      "Yesterday:Вчера,Two days ago:Два дня назад,Last winter:Прошлой зимой,Earlier today:Сегодня ранее", 1,
                      "Слово «ago» всегда ставится после указания периода: «two days ago»."),
                    q("choice", "Найдите грамматически верный вопрос:",
                      ["Did they arrive on time yesterday?", "Did they arrived on time yesterday?", "Were they arrive on time yesterday?", "Do they arrived yesterday?"], "Did they arrive on time yesterday?", 2,
                      "После «Did» глагол всегда остаётся в первой форме (arrive без -d)."),
                    q("builder", "Соберите предложение, отбросив лишнее: «Мы не открывали тяжелые ворота прошлой ночью»",
                      ["We", "did", "not", "open", "the", "heavy", "gates", "last", "night", "opened", "was"], "We did not open the heavy gates last night", 2,
                      "После «did not» глагол используется без окончания -ed."),
                    q("translation", "Переведите на английский: «Она усердно готовилась к экзамену всю неделю»",
                      {"direction": "RU -> EN", "hint": "prepare for"},
                      "She prepared hard for the exam all week", 3,
                      "В прошедшем времени «prepare» получает окончание -d, а предлог после него — «for»."),
                    q("qa", "Прочитайте запись стражника и ответьте: «What did the courier deliver?»",
                      {
                          "passage": "Gate log: A messenger arrived at 9 a.m. He did not carry weapons, only a sealed leather parcel for the Guildmaster, and departed five minutes later.",
                          "choices": ["A sealed leather parcel", "Old weapons", "Fresh bread", "Gold coins"]
                      },
                      "A sealed leather parcel", 3,
                      "Посыльный доставил запечатанный кожаный свёрток («a sealed leather parcel»)."),
                    q("listening", "Прослушайте фразу в Past Simple и запишите её:",
                      {"mode": "dictation", "voice": VOICES[1], "translation_ru": "Вчера они прогулялись по старому каменному мосту."},
                      "Yesterday they walked across the old stone bridge", 4,
                      "Для движения с одного берега на другой через мост используйте предлог «across».",
                      "/static/audio/a2_x1_q7.mp3"),
                ],
            },
            "travel_transport": {
                "title": "Путешествия, маршруты и транспорт",
                "description": "Аэропорт, вокзал, покупка билетов, глаголы движения get on/off, catch, miss и предлоги транспорта by/on.",
                "theory_text": (
                    "Способ передвижения без артикля вводится предлогом **by**: *by train, by plane, by car*, но пешком — **on foot**.\n"
                    "Для посадки в общественный транспорт говорят **get on**, для выхода — **get off**."
                ),
                "questions": [
                    q("choice", "Выберите верные предлоги: We decided to travel ___ train, and then explore the old center ___ foot.",
                      ["by / on", "on / by", "by / by", "in / on"], "by / on", 1,
                      "Транспорт без определителей — «by train», а «пешком» — строго «on foot»."),
                    q("match", "Сопоставьте дорожные термины с переводом:",
                      {"Boarding pass": "Посадочный талон", "Luggage claim": "Выдача багажа", "Return ticket": "Билет туда и обратно", "Delay": "Задержка рейса"},
                      "Boarding pass:Посадочный талон,Luggage claim:Выдача багажа,Return ticket:Билет туда и обратно,Delay:Задержка рейса", 1,
                      "В британском английском «обратный билет» — «return ticket», в американском — «round-trip»."),
                    q("choice", "Какой глагол подходит: Hurry up or we will ___ the last bus to the harbor!",
                      ["miss", "lose", "drop", "fail"], "miss", 2,
                      "Опоздать на транспорт по-английски — «miss the bus / train / flight»."),
                    q("builder", "Соберите фразу (исключите лишние слова): «Пассажиры должны выйти из поезда на следующей станции»",
                      ["Passengers", "must", "get", "off", "the", "train", "at", "the", "next", "station", "out", "by"], "Passengers must get off the train at the next station", 3,
                      "С поездами и автобусами выход обозначается фразовым глаголом «get off»."),
                    q("translation", "Переведите на английский: «Сколько времени занимает добраться до аэропорта на такси?»",
                      {"direction": "RU -> EN", "hint": "How long does it take to get to..."},
                      "How long does it take to get to the airport by taxi", 3,
                      "Стандартный вопрос о длительности пути: «How long does it take to get to...»."),
                    q("qa", "Прочитайте объявление на вокзале и ответьте: «From which platform does the express train leave?»",
                      {
                          "passage": "Attention travelers: The 10:30 express to Edinburgh is now boarding at Platform 4 instead of Platform 2 due to track maintenance.",
                          "choices": ["Platform 4", "Platform 2", "Platform 10", "The service is cancelled"]
                      },
                      "Platform 4", 3,
                      "Поезд перенесли со 2-й платформы на 4-ю («boarding at Platform 4 instead of Platform 2»)."),
                    q("listening", "Прослушайте сообщение путешественника и запишите его:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Наш поезд прибыл на центральный вокзал ровно в полдень."},
                      "Our train arrived at the central station right at noon", 4,
                      "Глагол «arrive» требует предлога «at» для небольших мест и вокзалов («arrived at the station»).",
                      "/static/audio/a2_x5_q7.mp3"),
                ],
            },
            "health_advice": {
                "title": "Здоровье, самочувствие и советы",
                "description": "Симптомы, визит к врачу, фразы боли и советы с конструкциями should / shouldn't, ought to.",
                "theory_text": (
                    "Советы дают через **should / shouldn't + V1**: *You look pale — you should rest and drink warm water.*\n"
                    "О боли говорят через **have a + ...ache** (*headache, toothache, stomachache*) или **My ... hurts**."
                ),
                "questions": [
                    q("choice", "Выберите правильную фразу для симптома: I think I have a fever and a terrible ___.",
                      ["headache", "head pain", "ache head", "hurting head"], "headache", 1,
                      "Головная боль обозначается сложным существительным «headache» с артиклем «a»."),
                    q("match", "Сопоставьте медицинские слова с переводом:",
                      {"Sore throat": "Боль в горле", "Prescription": "Рецепт врача", "High temperature": "Высокая температура", "Recover quickly": "Быстро выздороветь"},
                      "Sore throat:Боль в горле,Prescription:Рецепт врача,High temperature:Высокая температура,Recover quickly:Быстро выздороветь", 2,
                      "Запомните сочетание «have a sore throat» — болит горло."),
                    q("choice", "Дайте разумный совет другу с простудой: You ___ go outside without a scarf tonight.",
                      ["shouldn't", "must", "don't have", "aren't"], "shouldn't", 2,
                      "«shouldn't» (не следует) — естественный способ дать дружеский совет."),
                    q("builder", "Соберите рекомендацию врача (уберите лишнее): «Тебе следует принимать это лекарство дважды в день»",
                      ["You", "should", "take", "this", "medicine", "twice", "a", "day", "to", "drink"], "You should take this medicine twice a day", 3,
                      "Лекарства по-английски не «пьют», а «принимают» — «take medicine»."),
                    q("translation", "Переведите на английский: «У меня болит спина с вчерашнего вечера»",
                      {"direction": "RU -> EN", "hint": "My back hurts / I have had a backache..."},
                      "My back has hurt since yesterday evening", 4,
                      "Для длительности до настоящего момента используйте Present Perfect или «My back hurts»."),
                    q("qa", "Прочитайте записку лекаря и ответьте: «When should the patient return?»",
                      {
                          "passage": "Doctor's note: Drink plenty of herbal tea and stay in bed for two days. If your cough continues, come back for a check-up on Friday morning.",
                          "choices": ["On Friday morning if the cough continues", "Every evening at six", "Tomorrow afternoon", "Only next month"]
                      },
                      "On Friday morning if the cough continues", 4,
                      "В заметке прямо сказано: «If your cough continues, come back... on Friday morning»."),
                    q("listening", "Прослушайте совет целителя и запишите фразу:",
                      {"mode": "dictation", "voice": VOICES[3], "translation_ru": "Вы должны спать не менее восьми часов каждую ночь."},
                      "You should sleep at least eight hours every night", 4,
                      "Выражение «не менее» — устойчивый оборот «at least».",
                      "/static/audio/a2_x7_q7.mp3"),
                ],
            },
            "shopping_money": {
                "title": "Покупки, цены и деньги",
                "description": "Выбор размера и примерка, скидки, сравнение товаров, неисчисляемое money и much / many / a few / a little.",
                "theory_text": (
                    "Слово **money** в английском всегда **неисчисляемое** (единственное число): *How much money does it cost? The money is on the counter.*\n"
                    "**too** (слишком) ставится перед прилагательным (*too expensive*), а **enough** — после (*warm enough*)."
                ),
                "questions": [
                    q("choice", "Выберите верную пару: How ___ does this cloak cost, and how ___ pockets does it have?",
                      ["much / many", "many / much", "much / much", "few / little"], "much / many", 1,
                      "Цена / деньги — неисчисляемые (much), карманы можно посчитать (many)."),
                    q("match", "Сопоставьте фразы в магазине с переводом:",
                      {"Try it on": "Примерить это", "Discount": "Скидка", "Pay by card": "Оплатить картой", "Receipt": "Чек об оплате"},
                      "Try it on:Примерить это,Discount:Скидка,Pay by card:Оплатить картой,Receipt:Чек об оплате", 2,
                      "Слово «receipt» читается с немой буквой p: [rɪˈsiːt]."),
                    q("choice", "Заполните пропуск правильно: These leather boots are nice, but they aren't ___ for winter.",
                      ["warm enough", "enough warm", "too warm enough", "very much warm"], "warm enough", 2,
                      "Наречие «enough» (достаточно) всегда ставится ПОСЛЕ прилагательного («warm enough»)."),
                    q("builder", "Соберите вопрос покупателя (уберите лишнее): «Могу ли я оплатить эти покупки картой?»",
                      ["Can", "I", "pay", "for", "these", "items", "by", "card", "with", "on"], "Can I pay for these items by card", 3,
                      "«Платить за что-то» → «pay for», способ оплаты → «by card» или «in cash»."),
                    q("translation", "Переведите на английский: «Эта куртка слишком дорогая, поищем скидку»",
                      {"direction": "RU -> EN"},
                      "This jacket is too expensive let us look for a discount", 4,
                      "Конструкция «too + прилагательное» и предложение совместного действия «let us / let's»."),
                    q("qa", "Прочитайте диалог на рынке и ответьте: «How much did Elena pay in the end?»",
                      {
                          "passage": "Merchant: The wool scarf is 40 coins. Elena: That is too steep! What if I buy two? Merchant: For two scarves, I can offer a 25 percent discount on the total.",
                          "choices": ["60 coins for two scarves", "80 coins for two scarves", "30 coins for one scarf", "50 coins for two"]
                      },
                      "60 coins for two scarves", 4,
                      "Два шарфа без скидки = 80 монет; скидка 25% равна 20 монетам; итог: 80 − 20 = 60 монет."),
                    q("listening", "Прослушайте фразу продавца и запишите её:",
                      {"mode": "dictation", "voice": VOICES[1], "translation_ru": "Примерочная находится слева рядом с выходом."},
                      "The fitting room is on the left near the exit", 4,
                      "Примерочная — «fitting room», направление «слева» — «on the left».",
                      "/static/audio/a2_x8_q7.mp3"),
                ],
            },
            "past_continuous": {
                "title": "Действия в прошлом (Past Continuous)",
                "description": "Длительное действие в прошлом (was/were + V-ing), фон истории и прерывание коротким действием (when / while).",
                "theory_text": (
                    "**Past Continuous** (*was / were + V-ing*) описывает процесс в конкретный момент прошлого.\n"
                    "Фоновое длительное действие прерывается коротким **Past Simple**: *I was reading (длительно) when the bell rang (кратко).*"
                ),
                "questions": [
                    q("choice", "Выберите верную комбинацию: While we ___ dinner, the lights suddenly ___ out.",
                      ["were having / went", "had / were going", "was having / go", "were having / gone"], "were having / went", 2,
                      "Длительный фон с «While» → Past Continuous (were having); внезапное событие → Past Simple (went out)."),
                    q("match", "Сопоставьте связки времени с переводом:",
                      {"At 8 p.m. yesterday": "Вчера в 8 вечера", "While she waited": "Пока она ждала", "When it started": "Когда это началось", "All evening": "Весь вечер"},
                      "At 8 p.m. yesterday:Вчера в 8 вечера,While she waited:Пока она ждала,When it started:Когда это началось,All evening:Весь вечер", 2,
                      "Точный час в прошлом и «all evening» часто требуют Past Continuous."),
                    q("choice", "Найдите верный вариант: What ___ at midnight when the clock struck twelve?",
                      ["were you doing", "did you doing", "was you doing", "you were doing"], "were you doing", 2,
                      "С местоимением «you» употребляется «were», которое в вопросе выносится перед подлежащим."),
                    q("builder", "Соберите предложение, отбросив лишнее: «Шёл сильный дождь, когда мы вышли из таверны»",
                      ["It", "was", "raining", "heavily", "when", "we", "left", "the", "tavern", "rained", "were"], "It was raining heavily when we left the tavern", 3,
                      "Погода как фон событий передаётся через «It was raining heavily»."),
                    q("translation", "Переведите на английский: «Пока Гримток готовил чай, гости обсуждали карту»",
                      {"direction": "RU -> EN", "hint": "While Grimtok was making tea..."},
                      "While Grimtok was making tea the guests were discussing the map", 4,
                      "Два параллельных длительных действия в прошлом оба стоят в Past Continuous."),
                    q("qa", "Прочитайте рапорт и ответьте: «What was the night guard doing at 2 a.m.?»",
                      {
                          "passage": "Incident report: At 2:00 a.m. the guard was not sleeping; he was checking the courtyard lanterns when a stray cat knocked over an empty barrel.",
                          "choices": ["He was checking the courtyard lanterns", "He was sleeping by the gate", "He was chasing a cat", "He was moving barrels"]
                      },
                      "He was checking the courtyard lanterns", 4,
                      "В отчёте указано: «he was checking the courtyard lanterns»."),
                    q("listening", "Прослушайте историю и запишите услышанную фразу:",
                      {"mode": "dictation", "voice": VOICES[0], "translation_ru": "В то время я писал письмо и не слышал стука."},
                      "At that moment I was writing a letter and did not hear the knock", 5,
                      "Первая часть — процесс в прошлом («was writing»), вторая — разовое восприятие («did not hear»).",
                      "/static/audio/a2_x9_q7.mp3"),
                ],
            },
            "a2_final_exam": {
                "title": "Итоговое испытание уровня A2",
                "description": "Финальный тест A2: Past Simple, Past Continuous, модальные must/should/have to, степени сравнения и планы на будущее.",
                "theory_text": (
                    "Проверьте уверенное владение разницей между:\n"
                    "- завершёнными фактами прошлого (**Past Simple**) и фоном (**Past Continuous**),\n"
                    "- долгом (**must / have to**) и советом (**should**),\n"
                    "- сравнением (**more interesting than / the most interesting**)."
                ),
                "questions": [
                    q("choice", "Выберите верное слово: Traveling by train is much ___ than driving in heavy snow.",
                      ["safer", "more safe", "safest", "the safer"], "safer", 2,
                      "Короткое прилагательное «safe» образует сравнительную степень суффиксом «-r» → «safer»."),
                    q("match", "Сопоставьте конструкции A2 с их значением:",
                      {"Had to stay": "Пришлось остаться", "Used to walk": "Раньше гулял", "As fast as": "Такой же быстрый, как", "Ought to check": "Следует проверить"},
                      "Had to stay:Пришлось остаться,Used to walk:Раньше гулял,As fast as:Такой же быстрый, как,Ought to check:Следует проверить", 2,
                      "Прошедшее время от «must» в значении вынужденности — «had to»."),
                    q("choice", "Выберите лучший вариант: Tomorrow we ___ visit the ancient fortress if the weather stays clear.",
                      ["will", "did", "was going", "had to"], "will", 3,
                      "В условии 1-го типа основная часть стоит в будущем времени («will visit»)."),
                    q("builder", "Соберите предложение, исключив лишние слова: «Пока я искал билет, автобус уже уехал»",
                      ["While", "I", "was", "looking", "for", "my", "ticket", "the", "bus", "left", "looked", "am"], "While I was looking for my ticket the bus left", 4,
                      "«Искать» по-английски — фразовый глагол «look for»."),
                    q("translation", "Переведите на английский: «Это было самое незабываемое путешествие в моей жизни»",
                      {"direction": "RU -> EN", "hint": "the most unforgettable"},
                      "It was the most unforgettable journey of my life", 4,
                      "Превосходная степень длинных прилагательных строится через «the most + adj»."),
                    q("qa", "Прочитайте заметку и ответьте: «Why did Claire have to take a taxi?»",
                      {
                          "passage": "Claire's trip: She woke up early to catch the 7 a.m. coach, but heavy rain flooded the main road near her street, so the bus service stopped and she had to share a taxi.",
                          "choices": ["Because heavy rain flooded the road and buses stopped", "Because she overslept", "Because she forgot her wallet", "Because taxis were free"]
                      },
                      "Because heavy rain flooded the road and buses stopped", 4,
                      "Из-за затопления дороги автобусы перестали ходить («the bus service stopped»)."),
                    q("listening", "Контрольный диктант A2 — запишите услышанную фразу:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Вчера мне пришлось вернуться домой раньше, потому что пошёл снег."},
                      "Yesterday I had to go back home earlier because it started snowing", 5,
                      "Обратите внимание на модальную форму прошлого «had to» и «go back home» без предлога «to» перед «home».",
                      "/static/audio/a2_x10_q7.mp3"),
                ],
            },
        },

        # ==================================================================
        # B1 (дополнительные 6 уроков -> вместе с 4 базовыми = 10 уроков)
        # ==================================================================
        "B1": {
            "life_experience": {
                "title": "Жизненный опыт (ever / never / since / for)",
                "description": "Повествование о жизненном опыте, разница between gone to и been to, маркеры yet, already, just, since, for.",
                "theory_text": (
                    "**been to** = съездил и уже вернулся (*I have been to Rome twice*).\n"
                    "**gone to** = уехал и всё ещё там.\n"
                    "**since** + точка начала (*since 2022*); **for** + отрезок времени (*for three years*)."
                ),
                "questions": [
                    q("choice", "Выберите верное слово: Where is Mark? — He has ___ to the bank and will return in twenty minutes.",
                      ["gone", "been", "went", "going"], "gone", 2,
                      "Марка сейчас нет на месте — он ушёл и ещё не вернулся, поэтому используется «has gone»."),
                    q("match", "Сопоставьте маркеры Present Perfect с их употреблением:",
                      {"Since May": "С мая (точка отсчёта)", "For six months": "На протяжении шести месяцев", "Just arrived": "Только что прибыл", "Not finished yet": "Ещё не закончил"},
                      "Since May:С мая (точка отсчёта),For six months:На протяжении шести месяцев,Just arrived:Только что прибыл,Not finished yet:Ещё не закончил", 2,
                      "Наречие «yet» в вопросах и отрицаниях ставится в самом конце предложения."),
                    q("choice", "Заполните пропуск: Have you ___ tried translating poetry from Old English?",
                      ["ever", "never", "since", "yet"], "ever", 2,
                      "В вопросе о жизненном опыте «когда-либо» передаётся наречием «ever»."),
                    q("builder", "Соберите предложение, отбросив лишнее: «Мы знаем друг друга с тех пор, как поступили в колледж»",
                      ["We", "have", "known", "each", "other", "since", "we", "entered", "college", "for", "knowing"], "We have known each other since we entered college", 3,
                      "После «since» в придаточном времени стоит Past Simple («entered»), в главном — Present Perfect («have known»)."),
                    q("translation", "Переведите на английский: «Она ещё не ответила на наше приглашение»",
                      {"direction": "RU -> EN"},
                      "She has not replied to our invitation yet", 3,
                      "Глагол «reply» требует предлога «to» («reply to an invitation»), а «yet» уходит в конец."),
                    q("qa", "Прочитайте диалог и ответьте: «How long has Victor lived in Prague?»",
                      {
                          "passage": "Interviewer: Victor, you know Prague so well! When did you move here? Victor: Actually, I came here for a summer internship in 2021 and never left, so it has been five years now.",
                          "choices": ["For five years (since 2021)", "Only one summer", "Since last month", "For two years"]
                      },
                      "For five years (since 2021)", 4,
                      "Виктор приехал в 2021 и говорит: «it has been five years now»."),
                    q("listening", "Прослушайте реплику об опыте и запишите её:",
                      {"mode": "dictation", "voice": VOICES[0], "translation_ru": "Я никогда раньше не видел такого яркого северного сияния."},
                      "I have never seen such a bright northern sky before", 4,
                      "Конструкция «such a + прилагательное + существительное» усиливает впечатление.",
                      "/static/audio/b1_x2_q7.mp3"),
                ],
            },
            "zero_first_conditionals": {
                "title": "Условные предложения 0 и 1 типа",
                "description": "Научные закономерности (Zero Conditional) и реальные планы с условиями if, unless, as soon as, when (First Conditional).",
                "theory_text": (
                    "**Zero Conditional** (факты всегда): *If + Present Simple, Present Simple*.\n"
                    "**First Conditional** (реальное будущее): *If / Unless + Present Simple, will + V1*.\n"
                    "Запомните: **после if / when / as soon as в будущем времени WILL НЕ СТАВИТСЯ!**"
                ),
                "questions": [
                    q("choice", "Выберите верную форму: As soon as the rain ___, we ___ the mountain path.",
                      ["stops / will climb", "will stop / climb", "stopped / will climb", "stops / climbing"], "stops / will climb", 2,
                      "После «as soon as» будущее действие выражается через Present Simple («stops»), а в главной части ставится «will»."),
                    q("match", "Сопоставьте условные союзы с переводом:",
                      {"Unless": "Если не", "As soon as": "Как только", "Provided that": "При условии что", "In case": "На случай если"},
                      "Unless:Если не,As soon as:Как только,Provided that:При условии что,In case:На случай если", 2,
                      "«Unless» уже содержит отрицание (= if not), поэтому глагол после него стоит в утверждении."),
                    q("choice", "Найдите правильный Zero Conditional: If you heat ice above zero degrees, it ___.",
                      ["melts", "would melt", "is melted", "melted"], "melts", 2,
                      "Физический закон природы всегда описывается через Present Simple в обеих частях."),
                    q("builder", "Соберите предложение, отбросив ловушки: «Мы не успеем на паром, если ты не поторопишься»",
                      ["We", "will", "miss", "the", "ferry", "unless", "you", "hurry", "up", "don't", "will"], "We will miss the ferry unless you hurry up", 3,
                      "При использовании «unless» отрицание «don't» не добавляется: «unless you hurry up»."),
                    q("translation", "Переведите на английский: «Возьми с собой тёплый плащ на случай, если вечером похолодает»",
                      {"direction": "RU -> EN", "hint": "in case it gets cold"},
                      "Take a warm cloak with you in case it gets cold in the evening", 4,
                      "После союза «in case» также используется Present Simple («gets cold»)."),
                    q("qa", "Прочитайте правило таверны и ответьте: «When do guests receive a free dessert?»",
                      {
                          "passage": "Tavern Promotion: If a table orders three main courses on Tuesday, the kitchen adds a honey pie for free, unless the order is placed after 10 p.m.",
                          "choices": ["When ordering three main courses before 10 p.m. on Tuesday", "Every day after midnight", "Only with one cup of tea", "Never on Tuesdays"]
                      },
                      "When ordering three main courses before 10 p.m. on Tuesday", 4,
                      "Условие: три горячих блюда во вторник, кроме заказов после 22:00 («unless ... after 10 p.m.»)."),
                    q("listening", "Прослушайте условие и запишите услышанную фразу:",
                      {"mode": "dictation", "voice": VOICES[1], "translation_ru": "Если он закончит проект вовремя, команда отпразднует успех."},
                      "If he finishes the project on time the team will celebrate", 4,
                      "Проверьте окончание «-es» в «finishes» (Present Simple) после «if».",
                      "/static/audio/b1_x3_q7.mp3"),
                ],
            },
            "reported_speech": {
                "title": "Косвенная речь (Reported Speech)",
                "description": "Согласование времён при передаче чужих слов (backshift), разница say vs tell, пересказ вопросов и просьб.",
                "theory_text": (
                    "Если глагол автора стоит в прошлом (*He said / told me*), время сдвигается на шаг назад:\n"
                    "- *am/is → was*, *V1 → V2*, *will → would*, *can → could*.\n"
                    "**say** (без адресата или *say to smb*), **tell + адресат** (*She told me that...*)."
                ),
                "questions": [
                    q("choice", "Выберите верное согласование: «I will send the report tomorrow» → Paul said he ___ the report the next day.",
                      ["would send", "will send", "sent", "is sending"], "would send", 2,
                      "При вводе «said» в прошлом глагол «will» сдвигается в «would»."),
                    q("match", "Сопоставьте сдвиг указателей времени в косвенной речи:",
                      {"Today": "That day", "Tomorrow": "The next day", "Yesterday": "The day before", "Here": "There"},
                      "Today:That day,Tomorrow:The next day,Yesterday:The day before,Here:There", 2,
                      "В косвенной речи меняются не только времена, но и наречия времени и места."),
                    q("choice", "Выберите верный глагол: The teacher ___ us that our essays were well structured.",
                      ["told", "said", "spoke", "talked"], "told", 2,
                      "Когда сразу следует прямое дополнение («us»), употребляется только «told» (без «to»)."),
                    q("builder", "Соберите пересказ вопроса (лишнее не берите): «Она спросила, закончил ли я задачу»",
                      ["She", "asked", "if", "I", "had", "finished", "the", "task", "did", "have"], "She asked if I had finished the task", 4,
                      "В косвенном вопросе порядок слов прямой (I had finished), без «did» и знака вопроса."),
                    q("translation", "Переведите на английский: «Том сказал мне, что он не может прийти на встречу»",
                      {"direction": "RU -> EN", "hint": "Tom told me that he couldn't..."},
                      "Tom told me that he could not come to the meeting", 4,
                      "«can't» в прямой речи переходит в «could not / couldn't» после «told me»."),
                    q("qa", "Прочитайте переписку и ответьте: «What did the architect originally say?»",
                      {
                          "passage": "Reporter's note: Yesterday the lead architect told the committee that the glass dome had already passed all safety tests and would open in autumn.",
                          "choices": ["The glass dome has already passed safety tests and will open in autumn.", "The dome failed safety tests.", "The dome opened last year.", "They cancelled the project."]
                      },
                      "The glass dome has already passed safety tests and will open in autumn.", 4,
                      "Обратное преобразование: «had passed» ← «has passed», «would open» ← «will open»."),
                    q("listening", "Прослушайте косвенное высказывание и запишите его:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Охранник попросил посетителей подождать возле главного зала."},
                      "The guard asked the visitors to wait near the main hall", 4,
                      "Косвенная просьба строится через инфинитив: «asked + someone + to + V1».",
                      "/static/audio/b1_x6_q7.mp3"),
                ],
            },
            "work_career": {
                "title": "Работа, профессии и карьера",
                "description": "Собеседование, резюме, деловые обязанности, условия труда (salary, deadline, apply for, promote, resign).",
                "theory_text": (
                    "Ключевые сочетания деловой среды:\n"
                    "- **apply for a job** — подать заявку на вакансию\n"
                    "- **be responsible for** — отвечать за\n"
                    "- **meet a deadline** — уложиться в срок\n"
                    "- **get promoted** — получить повышение"
                ),
                "questions": [
                    q("choice", "Выберите верный предлог: Three talented developers decided to apply ___ the senior position.",
                      ["for", "to", "on", "about"], "for", 2,
                      "Подать заявление на должность или стипендию — строго «apply for»."),
                    q("match", "Сопоставьте карьерные термины с переводом:",
                      {"Salary": "Ежемесячный оклад", "Resume / CV": "Резюме", "Deadline": "Крайний срок", "Colleague": "Коллега"},
                      "Salary:Ежемесячный оклад,Resume / CV:Резюме,Deadline:Крайний срок,Colleague:Коллега", 2,
                      "«Wages» чаще платят почасово/еженедельно, а «salary» — фиксированный оклад."),
                    q("choice", "Выберите верный вариант: Despite a tight schedule, our engineering team managed to ___ the deadline.",
                      ["meet", "catch", "reach", "do"], "meet", 3,
                      "Устойчивая коллокация в английском — «meet a deadline» (уложиться в дедлайн)."),
                    q("builder", "Соберите предложение (уберите лишнее): «Новый менеджер отвечает за обучение стажёров»",
                      ["The", "new", "manager", "is", "responsible", "for", "training", "interns", "to", "train"], "The new manager is responsible for training interns", 3,
                      "После прилагательного «responsible for» используется герундий («training»)."),
                    q("translation", "Переведите на английский: «После двух лет упорной работы его повысили до руководителя отдела»",
                      {"direction": "RU -> EN", "hint": "he was promoted to head of department"},
                      "After two years of hard work he was promoted to head of department", 4,
                      "Пассивный оборот повышения в должности: «be promoted to + должность»."),
                    q("qa", "Прочитайте вакансию и ответьте: «Which skill is mandatory for this role?»",
                      {
                          "passage": "Job opening — Backend Engineer: Candidates must have 3 years of Python experience and strong SQL knowledge. Experience with Docker is considered a pleasant bonus, not a strict requirement.",
                          "choices": ["3 years of Python and strong SQL knowledge", "Fluent Spanish", "5 years of Docker experience", "Graphic design skills"]
                      },
                      "3 years of Python and strong SQL knowledge", 4,
                      "Docker указан лишь как бонус («pleasant bonus»), а Python и SQL обязательны («must have»)."),
                    q("listening", "Прослушайте реплику на собеседовании и запишите её:",
                      {"mode": "dictation", "voice": VOICES[3], "translation_ru": "В моей нынешней компании я руковожу небольшой командой разработчиков."},
                      "In my current company I lead a small team of developers", 4,
                      "«Руководить командой» кратко и естественно звучит как «lead a team».",
                      "/static/audio/b1_x8_q7.mp3"),
                ],
            },
            "modals_deduction": {
                "title": "Модальные глаголы вероятности",
                "description": "Выражение уверенности и догадок в настоящем (must be, might be, could be, can't be) на основе логики и фактов.",
                "theory_text": (
                    "Модальные догадки о настоящем:\n"
                    "- **must be** — наверняка / должно быть (~95% уверенности)\n"
                    "- **might / may / could be** — возможно, может быть (~50%)\n"
                    "- **can't be** — точно не / не может быть (логически невозможно; НЕ *mustn't be*!)."
                ),
                "questions": [
                    q("choice", "Выберите верную догадку: Look at the wet streets! It ___ raining heavily outside.",
                      ["must be", "can't be", "mustn't be", "should be"], "must be", 2,
                      "Высокая логическая уверенность на основе факта (мокрые улицы) — «must be»."),
                    q("match", "Сопоставьте оттенки вероятности с переводом:",
                      {"Must be exhausted": "Наверняка вымотан", "Can't be true": "Не может быть правдой", "Might arrive late": "Может приехать поздно", "Could be at home": "Возможно, дома"},
                      "Must be exhausted:Наверняка вымотан,Can't be true:Не может быть правдой,Might arrive late:Может приехать поздно,Could be at home:Возможно, дома", 2,
                      "Антоним к «must be» для предположения — именно «can't be», а не «mustn't be»."),
                    q("choice", "Выберите верное отрицательное предположение: That ___ Sarah at the gate — she flew to Lisbon this morning!",
                      ["can't be", "mustn't be", "couldn't have been being", "mightn't to be"], "can't be", 3,
                      "Полная уверенность, что это не Сара, передаётся через «can't be»."),
                    q("builder", "Соберите предложение, отбросив лишнее: «Не исключено, что старая карта лежит в той шкатулке»",
                      ["The", "old", "map", "might", "be", "inside", "that", "box", "mustn't", "to"], "The old map might be inside that box", 3,
                      "После модального «might» глагол «be» идёт без частицы «to»."),
                    q("translation", "Переведите на английский: «Он, должно быть, очень устал после долгого перелёта»",
                      {"direction": "RU -> EN"},
                      "He must be very tired after a long flight", 3,
                      "Вывод о состоянии человека сейчас — «He must be...»."),
                    q("qa", "Прочитайте улики и сделайте вывод: «What is most likely true about the locked chest?»",
                      {
                          "passage": "Clues: The chest has no scratches around the lock, yet three heavy silver bars are missing from inside. Only the treasurer and the captain own spare keys.",
                          "choices": ["Someone used a key to open it", "A dragon smashed the lock", "The chest was never locked", "Someone picked the lock violently"]
                      },
                      "Someone used a key to open it", 4,
                      "Царапин у замка нет, но есть запасные ключи — значит, сундук открыли ключом."),
                    q("listening", "Прослушайте догадку детектива и запишите её:",
                      {"mode": "dictation", "voice": VOICES[0], "translation_ru": "В этой библиотеке, должно быть, больше десяти тысяч книг."},
                      "There must be more than ten thousand books in this library", 4,
                      "Конструкция «There must be...» выражает уверенное предположение о количестве.",
                      "/static/audio/b1_x9_q7.mp3"),
                ],
            },
            "b1_final_exam": {
                "title": "Итоговое испытание уровня B1",
                "description": "Финальный квест B1: Conditionals 1–2, Passive Voice, Reported Speech, Present Perfect, модальные догадки и фразовые глаголы.",
                "theory_text": (
                    "На рубеже **Intermediate (B1)** вы уверенно комбинируете пассив (*was built*), косвенную речь (*he said he would*), реальные/воображаемые условия и сложные времена."
                ),
                "questions": [
                    q("choice", "Выберите верную структуру: If I ___ more spare time, I ___ a second programming language.",
                      ["had / would learn", "have / would learn", "had / will learn", "would have / learned"], "had / would learn", 3,
                      "Гипотетическая ситуация в настоящем — Second Conditional: «If + V2, would + V1»."),
                    q("match", "Сопоставьте фразовые глаголы B1 с переводом:",
                      {"Give up": "Сдаться / бросить", "Put off": "Отложить на потом", "Carry on": "Продолжать", "Find out": "Выяснить"},
                      "Give up:Сдаться / бросить,Put off:Отложить на потом,Carry on:Продолжать,Find out:Выяснить", 3,
                      "Эти четыре фразовых глагола входят в обязательный минимум уровня B1."),
                    q("choice", "Поставьте глагол в верный залог: The ancient manuscript ___ in a hidden cellar in 1924.",
                      ["was discovered", "discovered", "has discovered", "was discovering"], "was discovered", 3,
                      "Рукопись была найдена (пассив в прошлом с точной датой 1924) → Past Simple Passive."),
                    q("builder", "Соберите предложение, исключив лишние слова: «Директор сказал, что мост отремонтируют в мае»",
                      ["The", "director", "said", "that", "the", "bridge", "would", "be", "repaired", "in", "May", "will", "repair"], "The director said that the bridge would be repaired in May", 4,
                      "Комбинация согласования времён («will» → «would») и пассивного инфинитива («be repaired»)."),
                    q("translation", "Переведите на английский: «Мы не видели нашего старого наставника с тех пор, как закончили школу»",
                      {"direction": "RU -> EN"},
                      "We have not seen our old mentor since we finished school", 4,
                      "Главное предложение в Present Perfect («have not seen»), придаточное после «since» в Past Simple («finished»)."),
                    q("qa", "Прочитайте короткий обзор и ответьте: «Why was the concert postponed?»",
                      {
                          "passage": "Event update: Although all tickets were sold out weeks ago, tonight's open-air symphony has been postponed until next Saturday because a storm is approaching the valley.",
                          "choices": ["Because a storm is approaching", "Because tickets did not sell", "Because the hall was too small", "Because the conductor fell ill"]
                      },
                      "Because a storm is approaching", 4,
                      "Концерт перенесли из-за надвигающейся бури («because a storm is approaching»)."),
                    q("listening", "Контрольный диктант B1 — запишите услышанную фразу:",
                      {"mode": "dictation", "voice": VOICES[1], "translation_ru": "На твоём месте я бы принял это интересное предложение прямо сейчас."},
                      "If I were you I would accept this interesting offer right away", 5,
                      "В Second Conditional с глаголом «to be» классически используется «If I were you».",
                      "/static/audio/b1_x10_q7.mp3"),
                ],
            },
        },

        # ==================================================================
        # B2 (дополнительные 6 уроков -> вместе с 4 базовыми = 10 уроков)
        # ==================================================================
        "B2": {
            "past_perfect_chronology": {
                "title": "Past Perfect и хронология событий",
                "description": "Предпрошедшее время (had + V3), союзы before / after / by the time, Past Perfect Continuous в рассказах.",
                "theory_text": (
                    "**Past Perfect** (*had + V3*) обозначает действие, которое завершилось **раньше** другого события в прошлом:\n"
                    "*By the time we reached the harbor, the ship had already sailed.*"
                ),
                "questions": [
                    q("choice", "Выберите верную форму: When we arrived at the archive, someone ___ the rare scroll.",
                      ["had already taken", "already took", "has already taken", "was already taking"], "had already taken", 2,
                      "Свиток забрали ДО нашего прихода — предпрошедшее действие требует «had already taken»."),
                    q("match", "Сопоставьте союзы хронологии с переводом:",
                      {"By the time": "К тому времени как", "Prior to": "До / накануне", "Eventually": "В конечном счёте", "Subsequently": "Впоследствии"},
                      "By the time:К тому времени как,Prior to:До / накануне,Eventually:В конечном счёте,Subsequently:Впоследствии", 2,
                      "Фразы уровня B2 помогают выстраивать чёткую последовательность событий."),
                    q("choice", "Заполните пропуск: They were tired because they ___ across the hills for six hours without stopping.",
                      ["had been hiking", "were hiking", "hiked", "have hiked"], "had been hiking", 3,
                      "Видимый результат в прошлом от длительного предшествующего процесса — Past Perfect Continuous."),
                    q("builder", "Соберите предложение, отбросив лишнее: «К тому времени как пошёл дождь, мы уже разбили лагерь»",
                      ["By", "the", "time", "it", "started", "raining", "we", "had", "already", "pitched", "camp", "have", "rain"], "By the time it started raining we had already pitched camp", 3,
                      "Союз «By the time» вводит Past Simple («started»), а результат до него — «had pitched»."),
                    q("translation", "Переведите на английский: «Он понял, что оставил ключи на рабочем столе»",
                      {"direction": "RU -> EN", "hint": "realized that he had left..."},
                      "He realized that he had left the keys on his desk", 4,
                      "Ключи были оставлены до момента осознания — ставим «had left»."),
                    q("qa", "Прочитайте хронику и ответьте: «Which event happened first?»",
                      {
                          "passage": "Expedition log: Before the caravan set off at dawn, the scouts had checked every bridge. Only after crossing the river did they notice a broken wheel on the second cart.",
                          "choices": ["The scouts checked the bridges", "The caravan set off at dawn", "They crossed the river", "They noticed a broken wheel"]
                      },
                      "The scouts checked the bridges", 4,
                      "Разведчики проверили мосты ещё ДО выезда каравана («Before ... had checked»)."),
                    q("listening", "Прослушайте рассказ о прошлом и запишите фразу:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Едва она закрыла дверь, как поняла, что забыла пароль."},
                      "Hardly had she closed the door when she realized she had forgotten the password", 5,
                      "После вынесенного вперёд «Hardly» используется инверсия «had she closed» и союз «when».",
                      "/static/audio/b2_x1_q7.mp3"),
                ],
            },
            "idioms_expressions": {
                "title": "Идиомы и устойчивые выражения",
                "description": "Живые английские идиомы в речи и бизнесе: bite the bullet, break the ice, hit the nail on the head, cut corners.",
                "theory_text": (
                    "Идиомы нельзя переводить дословно — важен контекст:\n"
                    "- **break the ice** — разрядить обстановку в начале общения\n"
                    "- **cut corners** — схалтурить ради экономии времени/денег\n"
                    "- **hit the nail on the head** — попасть точно в цель."
                ),
                "questions": [
                    q("choice", "Выберите подходящую идиому: We cannot afford to ___ on security; every line of code must be audited.",
                      ["cut corners", "break the ice", "spill the beans", "call it a day"], "cut corners", 2,
                      "«Cut corners» означает экономить усилия в ущерб качеству (срезать углы)."),
                    q("match", "Сопоставьте популярные идиомы B2 с их значением:",
                      {"Once in a blue moon": "Крайне редко", "Under the weather": "Нездоровится", "Bite the bullet": "Стиснуть зубы и решиться", "Cost an arm and a leg": "Стоить баснословно дорого"},
                      "Once in a blue moon:Крайне редко,Under the weather:Нездоровится,Bite the bullet:Стиснуть зубы и решиться,Cost an arm and a leg:Стоить баснословно дорого", 2,
                      "Идиома «under the weather» означает лёгкое недомогание."),
                    q("choice", "Завершите фразу: You really ___ when you pointed out that latency came from the unindexed table.",
                      ["hit the nail on the head", "beat around the bush", "missed the boat", "let the cat out"], "hit the nail on the head", 3,
                      "«Hit the nail on the head» — сказать абсолютно точно по сути дела."),
                    q("builder", "Соберите реплику, исключив лишнее: «Давайте на сегодня закончим и вернёмся к коду завтра»",
                      ["Let", "us", "call", "it", "a", "day", "and", "continue", "tomorrow", "make", "time"], "Let us call it a day and continue tomorrow", 3,
                      "«Call it a day» означает завершить работу на сегодня."),
                    q("translation", "Переведите на английский (используйте идиому): «Ведущий рассказал шутку, чтобы разрядить обстановку»",
                      {"direction": "RU -> EN", "hint": "to break the ice"},
                      "The host told a joke to break the ice", 4,
                      "Устойчивое сочетание «рассказать шутку» — «tell a joke», разрядить неловкость — «break the ice»."),
                    q("qa", "Прочитайте отзыв и ответьте: «What does the reviewer warn against?»",
                      {
                          "passage": "Tech commentary: Don't jump on the bandwagon just because a new framework goes viral overnight. Wait until the dust settles and check its long-term stability.",
                          "choices": ["Blindly following trends without checking stability", "Updating older frameworks", "Writing documentation early", "Attending tech conferences"]
                      },
                      "Blindly following trends without checking stability", 4,
                      "«Jump on the bandwagon» означает присоединиться к модному течению не глядя."),
                    q("listening", "Прослушайте фразу с идиомой и запишите её:",
                      {"mode": "dictation", "voice": VOICES[3], "translation_ru": "Пора перестать ходить вокруг да около и перейти прямо к делу."},
                      "It is time to stop beating around the bush and get straight to the point", 5,
                      "«Beat around the bush» — ходить вокруг да около, «get to the point» — перейти к сути.",
                      "/static/audio/b2_x6_q7.mp3"),
                ],
            },
            "modal_passive_complex": {
                "title": "Пассив с модальными и сложные конструкции",
                "description": "Модальный пассив (must be done, should have been sent), каузатив have something done и безличный пассив (It is said that).",
                "theory_text": (
                    "**Модальный пассив:** *модальный + be + V3* (*This bug must be fixed today*).\n"
                    "**Сожаление в пассиве:** *should have been + V3* (*The contract should have been signed yesterday*).\n"
                    "**Каузатив:** *have + объект + V3* (*I had my laptop repaired* — мне починили ноутбук)."
                ),
                "questions": [
                    q("choice", "Выберите верную форму: Sensitive user passwords must never ___ in plain text.",
                      ["be stored", "stored", "be storing", "have store"], "be stored", 2,
                      "Модальный пассив настоящего времени строится строго по схеме «must + be + V3»."),
                    q("match", "Сопоставьте пассивные конструкции с переводом:",
                      {"Should have been sent": "Должно было быть отправлено", "Is rumored to be": "По слухам, является", "Had the roof fixed": "Починили крышу (мастера)", "Can hardly be seen": "Едва ли можно увидеть"},
                      "Should have been sent:Должно было быть отправлено,Is rumored to be:По слухам, является,Had the roof fixed:Починили крышу (мастера),Can hardly be seen:Едва ли можно увидеть", 3,
                      "Каузатив «had the roof fixed» означает, что работу выполнили нанятые специалисты."),
                    q("choice", "Найдите верный вариант каузатива: Before the summit, the director ___ in three languages.",
                      ["had the brochure printed", "printed the brochure by himself", "was printing the brochure", "has brochure print"], "had the brochure printed", 3,
                      "«have + существительное + V3» = заказать выполнение услуги."),
                    q("builder", "Соберите предложение, отбросив лишнее: «Считается, что эта башня была построена в двенадцатом веке»",
                      ["This", "tower", "is", "believed", "to", "have", "been", "built", "in", "the", "twelfth", "century", "was", "building"], "This tower is believed to have been built in the twelfth century", 4,
                      "Перфектный пассивный инфинитив «to have been built» показывает событие, завершившееся задолго до настоящего."),
                    q("translation", "Переведите на английский: «Этот отчёт следовало проверить ещё вчера»",
                      {"direction": "RU -> EN", "hint": "should have been checked"},
                      "This report should have been checked yesterday", 4,
                      "Упрёк о невыполненном действии в пассиве: «should have been + V3»."),
                    q("qa", "Прочитайте регламент и ответьте: «What must happen before any code reaches production?»",
                      {
                          "passage": "Deployment policy: No module may be deployed to production unless automated tests have been passed and the pull request has been approved by two senior reviewers.",
                          "choices": ["Tests must pass and two senior reviewers must approve it", "Only one intern needs to check it", "It can be pushed without tests on Fridays", "Documentation must be deleted"]
                      },
                      "Tests must pass and two senior reviewers must approve it", 4,
                      "Два условия: пройденные тесты и апрув от двух старших ревьюеров."),
                    q("listening", "Прослушайте служебное указание и запишите его:",
                      {"mode": "dictation", "voice": VOICES[0], "translation_ru": "Все эти архивные документы должны быть оцифрованы к концу месяца."},
                      "All these archive documents ought to be digitized by the end of the month", 5,
                      "Связка «ought to be + V3» выражает настоятельную необходимость в пассиве.",
                      "/static/audio/b2_x7_q7.mp3"),
                ],
            },
            "critical_reading": {
                "title": "Критическое чтение и анализ аргументов",
                "description": "Разбор логических связок (albeit, notwithstanding, conversely), выявление позиции автора, фактов и скрытых допущений.",
                "theory_text": (
                    "При анализе эссе и отчётов уровня B2 обращайте внимание на маркеры:\n"
                    "- **albeit** (хотя и): *an effective, albeit costly, solution*\n"
                    "- **conversely** (напротив)\n"
                    "- **consequently** (следовательно) vs **presumably** (предположительно, оценка автора)."
                ),
                "questions": [
                    q("choice", "Выберите верную связку уступки: Remote education offers tremendous flexibility, ___ at the cost of spontaneous hallway discussions.",
                      ["albeit", "therefore", "moreover", "hence"], "albeit", 3,
                      "«albeit» вводит оговорку / уступку перед обстоятельством («хотя и ценой...»)."),
                    q("match", "Сопоставьте риторические маркеры с их функцией в тексте:",
                      {"Conversely": "Противопоставление", "Hence": "Логический вывод", "Presumably": "Осторожное предположение", "Admittedly": "Признание довода оппонента"},
                      "Conversely:Противопоставление,Hence:Логический вывод,Presumably:Осторожное предположение,Admittedly:Признание довода оппонента", 3,
                      "«Admittedly» показывает взвешенную позицию: автор признаёт сильную сторону контраргумента."),
                    q("choice", "Какой вывод можно строго сделать из тезиса: «While automation eliminates repetitive clerical errors, it amplifies flawed initial assumptions at scale»?",
                      ["Bad input rules become bigger problems under automation.", "Automation completely removes all software bugs.", "Clerical work is faster than automation.", "Assumptions never affect automated systems."], "Bad input rules become bigger problems under automation.", 4,
                      "«amplifies flawed initial assumptions» прямо означает масштабирование ошибочных исходных допущений."),
                    q("builder", "Соберите аналитический тезис (лишние слова исключите): «Данные убедительны, тем не менее выборка остаётся малой»",
                      ["The", "data", "are", "compelling", "nevertheless", "the", "sample", "remains", "small", "despite", "although"], "The data are compelling nevertheless the sample remains small", 4,
                      "Наречие контраста «nevertheless» соединяет два независимых утверждения."),
                    q("translation", "Переведите на английский: «Признаться, новая система быстрее, однако она требует тщательной настройки»",
                      {"direction": "RU -> EN", "hint": "Admittedly, ... yet ..."},
                      "Admittedly the new system is faster yet it requires careful tuning", 4,
                      "Удачная академическая связка: «Admittedly ..., yet ...»."),
                    q("qa", "Прочитайте фрагмент статьи и определите главный тон автора:",
                      {
                          "passage": "Essay excerpt: Critics claim that AI tutors render human mentors obsolete. Yet this view ignores the subtle emotional encouragement a skilled teacher provides during moments of self-doubt.",
                          "choices": ["Skeptical of replacing human teachers completely", "Completely opposed to any educational technology", "Certain that mentors will vanish next year", "Indifferent to student motivation"]
                      },
                      "Skeptical of replacing human teachers completely", 4,
                      "Автор критикует тезис о полной замене педагогов, указывая на незаменимость эмоциональной поддержки."),
                    q("listening", "Прослушайте аргумент эксперта и запишите его дословно:",
                      {"mode": "dictation", "voice": VOICES[1], "translation_ru": "Корреляция между двумя явлениями не обязательно доказывает причинно-следственную связь."},
                      "Correlation between two trends does not necessarily prove causation", 5,
                      "Ключевые академические термины: «correlation» и «causation».",
                      "/static/audio/b2_x8_q7.mp3"),
                ],
            },
            "gerund_infinitive": {
                "title": "Тонкости герундия и инфинитива",
                "description": "Глаголы со сменой смысла (remember, forget, stop, regret, try + V-ing vs to V1), предлоги + V-ing.",
                "theory_text": (
                    "Смена значения в зависимости от формы:\n"
                    "- **stop doing** = бросить занятие навсегда; **stop to do** = остановиться, чтобы сделать\n"
                    "- **remember doing** = помнить прошлое; **remember to do** = не забыть сделать\n"
                    "- **try doing** = поэкспериментировать; **try to do** = приложить усилие."
                ),
                "questions": [
                    q("choice", "Выберите верную форму: On her way home, Maya stopped ___ some fresh herbs for dinner.",
                      ["to buy", "buying", "buy", "bought"], "to buy", 2,
                      "Она остановилась по дороге, С ЦЕЛЬЮ купить зелень → «stopped to buy»."),
                    q("match", "Сопоставьте пары со сменой смысла:",
                      {"Regret telling you": "Сожалеть о сказанном ранее", "Regret to inform you": "С сожалением сообщать сейчас", "Try restarting": "Попробовать перезагрузить (тест)", "Forgot locking it": "Забыть сам факт прошлого"},
                      "Regret telling you:Сожалеть о сказанном ранее,Regret to inform you:С сожалением сообщать сейчас,Try restarting:Попробовать перезагрузить (тест),Forgot locking it:Забыть сам факт прошлого", 3,
                      "Герундий (V-ing) почти всегда смотрит в прошлое или на эксперимент; инфинитив — в будущее действие."),
                    q("choice", "Заполните пропуск: I look forward to ___ your detailed feedback next Tuesday.",
                      ["receiving", "receive", "received", "have receive"], "receiving", 3,
                      "В фразе «look forward to» слово «to» — это ПРЕДЛОГ, поэтому за ним строго следует герундий «receiving»!"),
                    q("builder", "Соберите предложение, отбросив лишнее: «Не забудь сохранить изменения перед тем, как закроешь редактор»",
                      ["Remember", "to", "save", "your", "changes", "before", "closing", "the", "editor", "saving", "close"], "Remember to save your changes before closing the editor", 3,
                      "Напоминание о будущем действии — «remember to save», после предлога «before» — «closing»."),
                    q("translation", "Переведите на английский: «Бесполезно спорить с тем, кто не слышит аргументов»",
                      {"direction": "RU -> EN", "hint": "It is no use arguing..."},
                      "It is no use arguing with someone who ignores arguments", 4,
                      "Устойчивый оборот «It is no use + V-ing» (бесполезно делать что-либо)."),
                    q("qa", "Прочитайте пояснение и выберите верную трактовку фразы «I'll never forget meeting the founder in Prague»:",
                      {
                          "passage": "Grammar context: 'Forget + -ing' refers back to a real memory from the past that stays in mind, whereas 'forget + to-infinitive' means failing to perform a planned duty.",
                          "choices": ["The speaker actually met the founder and clearly remembers it.", "The speaker missed the scheduled meeting.", "The speaker intends to meet the founder tomorrow.", "The speaker refused to speak."]
                      },
                      "The speaker actually met the founder and clearly remembers it.", 4,
                      "«never forget + V-ing» обозначает яркое воспоминание о состоявшейся встрече."),
                    q("listening", "Прослушайте реплику и запишите её точно:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Он привык работать с большими базами данных по утрам."},
                      "He is used to working with large databases in the morning", 5,
                      "Конструкция «be used to + V-ing» (быть привыкшим) требует герундия «working» после предлога «to».",
                      "/static/audio/b2_x9_q7.mp3"),
                ],
            },
            "b2_final_exam": {
                "title": "Итоговое испытание уровня B2",
                "description": "Финальный рубеж Upper-Intermediate: Mixed Conditionals, инверсия, сложный пассив, герундий и деловая риторика.",
                "theory_text": (
                    "На итоговом испытании **B2** оценивается гибкость владения продвинутой грамматикой: инверсией, смешанными условиями, безличным пассивом и точными лексическими коллокациями."
                ),
                "questions": [
                    q("choice", "Выберите верную инверсию: Not only ___ the architecture, ___ he also cut query latency by half.",
                      ["did he redesign / but", "he redesigned / and", "had he redesign / but", "redesigned he / so"], "did he redesign / but", 3,
                      "После вынесенного «Not only» обязателен вспомогательный глагол перед подлежащим («did he redesign ... but ... also»)."),
                    q("match", "Сопоставьте ключевые конструкции B2 с переводом:",
                      {"Had I known": "Если бы я знал тогда", "Is thought to have": "Считается, что он...", "In light of": "В свете (обстоятельств)", "Worth considering": "Стоит обдумать"},
                      "Had I known:Если бы я знал тогда,Is thought to have:Считается, что он...,In light of:В свете (обстоятельств),Worth considering:Стоит обдумать", 3,
                      "После прилагательного «worth» всегда используется герундий («worth considering»)."),
                    q("choice", "Определите Mixed Conditional: If she had accepted that scholarship in 2020, she ___ in Zurich today.",
                      ["would be working", "would have worked", "will work", "worked"], "would be working", 4,
                      "Прошлое условие («had accepted») влияет на результат СЕЙЧАС («today» → «would be working»)."),
                    q("builder", "Соберите предложение, отбросив лишнее: «Лишь после тщательного аудита мы подписали соглашение»",
                      ["Only", "after", "a", "thorough", "audit", "did", "we", "sign", "the", "agreement", "signed", "were"], "Only after a thorough audit did we sign the agreement", 4,
                      "Выражение «Only after...» в начале предложения вызывает инверсию в главной части («did we sign»)."),
                    q("translation", "Переведите на английский: «Мы не против того, чтобы перенести встречу на пятницу»",
                      {"direction": "RU -> EN", "hint": "We don't mind moving..."},
                      "We do not mind moving the meeting to Friday", 4,
                      "После «mind» употребляется исключительно герундий («moving»)."),
                    q("qa", "Прочитайте меморандум и ответьте: «What is the primary recommendation?»",
                      {
                          "passage": "Executive brief: In light of rising server costs, migrating static assets to an edge cache is worth prioritizing, albeit minor upfront setup is required.",
                          "choices": ["Prioritize moving static assets to edge cache", "Shut down all servers immediately", "Cancel the budget review", "Avoid all caching mechanisms"]
                      },
                      "Prioritize moving static assets to edge cache", 5,
                      "В отчёте рекомендовано в первую очередь вынести статику на edge-кэш («worth prioritizing»)."),
                    q("listening", "Контрольный диктант B2 — запишите услышанную фразу:",
                      {"mode": "dictation", "voice": VOICES[3], "translation_ru": "Ни при каких обстоятельствах конфиденциальные токены не должны попадать в репозиторий."},
                      "Under no circumstances should secret tokens be committed to the repository", 5,
                      "Проверьте отрицательную инверсию «Under no circumstances should ... be committed».",
                      "/static/audio/b2_x10_q7.mp3"),
                ],
            },
        },

        # ==================================================================
        # C1 (дополнительные 6 уроков -> вместе с 4 базовыми = 10 уроков)
        # ==================================================================
        "C1": {
            "synonyms_connotations": {
                "title": "Нюансы синонимов и коннотаций",
                "description": "Стилистическая окраска, степень интенсивности и точный выбор слов (frugal vs stingy, glance vs glare, notorious vs famous).",
                "theory_text": (
                    "На уровне **C1** важен не только смысл, но и **коннотация** (эмоциональная оценка):\n"
                    "- *thrifty / frugal* (бережливый, +) vs *stingy / miserly* (скупой, −)\n"
                    "- *determined* (решительный, +) vs *stubborn / obstinate* (упрямый, −)\n"
                    "- *famous* (известный, +) vs *notorious* (печально известный, −)."
                ),
                "questions": [
                    q("choice", "Выберите слово с негативной коннотацией для текста: The district became ___ for rampant corruption and neglected roads.",
                      ["notorious", "renowned", "celebrated", "esteemed"], "notorious", 3,
                      "«Notorious» означает «имеющий дурную славу», в отличие от позитивных «renowned / celebrated»."),
                    q("match", "Сопоставьте тонкие оттенки глаголов взгляда:",
                      {"Glance": "Мельком взглянуть", "Stare": "Пристально смотреть", "Glare": "Сверлить злым взглядом", "Gaze": "Заворожённо любоваться"},
                      "Glance:Мельком взглянуть,Stare:Пристально смотреть,Glare:Сверлить злым взглядом,Gaze:Заворожённо любоваться", 3,
                      "Все четыре глагола описывают взгляд, но с совершенно разными эмоциями и длительностью."),
                    q("choice", "Какое слово лучше всего подходит к похвале финансовой осмотрительности? Thanks to her ___ habits, she saved enough to launch a studio.",
                      ["frugal", "stingy", "reckless", "extravagant"], "frugal", 3,
                      "«Frugal» описывает разумную бережливость с положительным оттенком."),
                    q("builder", "Соберите фразу, отбросив лишнее: «Его откровенное замечание вызвало бурные дебаты в зале»",
                      ["His", "candid", "remark", "sparked", "a", "heated", "debate", "in", "the", "hall", "sneaky", "calm"], "His candid remark sparked a heated debate in the hall", 4,
                      "«Candid» (искренний, прямой) гармонично сочетается с «sparked a heated debate»."),
                    q("translation", "Переведите на английский (точно передайте оттенок): «Его упрямый отказ от компромисса сорвал переговоры»",
                      {"direction": "RU -> EN", "hint": "obstinate refusal / derailed"},
                      "His obstinate refusal to compromise derailed the negotiations", 4,
                      "«Obstinate» передаёт негативное упрямство, а «derail negotiations» — идиома уровня C1."),
                    q("qa", "Прочитайте портрет персонажа и определите коннотацию слова «meticulous»:",
                      {
                          "passage": "Character study: Unlike his slapdash predecessor, the new archivist is meticulous, cataloging every marginal note with quiet reverence.",
                          "choices": ["Positive: thorough and careful with details", "Negative: slow and lazy", "Neutral: careless with notes", "Negative: overly aggressive"]
                      },
                      "Positive: thorough and careful with details", 4,
                      "«Meticulous» (скрупулёзный) противопоставлено небрежному «slapdash» и несет одобрительную оценку."),
                    q("listening", "Прослушайте стилистически точное высказывание и запишите его:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Вместо того чтобы высказать похвалу, критик ограничился сдержанным кивком."},
                      "Rather than offering praise the critic gave a lukewarm nod", 5,
                      "«Lukewarm» (прохладный, без энтузиазма) — тонкий эпитет уровня C1.",
                      "/static/audio/c1_x5_q7.mp3"),
                ],
            },
            "advanced_phrasal_verbs": {
                "title": "Сложные фразовые глаголы уровня C1",
                "description": "Идиоматические трёхсоставные и абстрактные фразовые глаголы: boil down to, clamp down on, phase out, zero in on.",
                "theory_text": (
                    "Трёхсоставные фразовые глаголы неразделимы (дополнение идёт в конце):\n"
                    "- **boil down to** — сводиться к (сути)\n"
                    "- **come up against** — столкнуться с (препятствием)\n"
                    "- **do away with** — упразднить / покончить с\n"
                    "- **live up to** — оправдать (ожидания)."
                ),
                "questions": [
                    q("choice", "Выберите верный фразовый глагол: Ultimately, the whole dispute ___ a single ambiguous clause in the charter.",
                      ["boils down to", "brushes up on", "drops out of", "falls through"], "boils down to", 3,
                      "«Boils down to» = в конечном итоге сводится к главному."),
                    q("match", "Сопоставьте фразовые глаголы C1 с переводом:",
                      {"Phase out": "Поэтапно выводить из оборота", "Clamp down on": "Жёстко пресекать", "Live up to": "Оправдать ожидания", "Zero in on": "Сфокусироваться точно на"},
                      "Phase out:Поэтапно выводить из оборота,Clamp down on:Жёстко пресекать,Live up to:Оправдать ожидания,Zero in on:Сфокусироваться точно на", 3,
                      "Глагол «phase out» широко используется в IT при выводе устаревших API."),
                    q("choice", "Заполните пропуск: The legacy endpoint will be gradually ___ over the next two quarters.",
                      ["phased out", "put up with", "drawn out", "brushed off"], "phased out", 4,
                      "Постепенный отказ от старого функционала обозначается через «be phased out»."),
                    q("builder", "Соберите предложение, отбросив лишнее: «Их расследование натолкнулось на ожесточённое бюрократическое сопротивление»",
                      ["Their", "investigation", "came", "up", "against", "fierce", "bureaucratic", "resistance", "into", "over"], "Their investigation came up against fierce bureaucratic resistance", 4,
                      "Столкнуться с трудностями — «come up against»."),
                    q("translation", "Переведите на английский: «Нам пришлось мириться с шумным ремонтом на протяжении месяца»",
                      {"direction": "RU -> EN", "hint": "put up with"},
                      "We had to put up with the noisy renovation for a month", 4,
                      "Терпеть неудобства безропотно передаётся глаголом «put up with»."),
                    q("qa", "Прочитайте отчёт и ответьте: «Did the prototype satisfy investors' forecasts?»",
                      {
                          "passage": "Quarterly review: While initial marketing claims were bold, the beta prototype barely lived up to expectations, prompting the board to zero in on battery efficiency.",
                          "choices": ["Barely, leaving room for improvement", "Yes, it far exceeded every target", "They abandoned battery research", "The prototype was never tested"]
                      },
                      "Barely, leaving room for improvement", 4,
                      "Наречие «barely» (едва ли) показывает, что ожидания оправдались лишь с большим трудом."),
                    q("listening", "Прослушайте деловую реплику и запишите её:",
                      {"mode": "dictation", "voice": VOICES[0], "translation_ru": "Новый декан решил покончить с устаревшими бумажными бланками."},
                      "The new dean decided to do away with outdated paper forms", 5,
                      "«Do away with» — полностью упразднить устаревшую практику.",
                      "/static/audio/c1_x6_q7.mp3"),
                ],
            },
            "participle_clauses": {
                "title": "Причастные обороты (Participle Clauses)",
                "description": "Сжатие придаточных предложений через V-ing, V3 и Having + V3 для лаконичной академической и литературной речи.",
                "theory_text": (
                    "**Active:** *Walking down the alley, she spotted an old sign* (= While she was walking...).\n"
                    "**Passive:** *Written in 1890, the letter remains legible* (= Because it was written...).\n"
                    "**Perfect (предшествование):** *Having finished his speech, he sat down.*"
                ),
                "questions": [
                    q("choice", "Выберите верное причастие: ___ all prior warnings, the captain ordered the fleet into the fog.",
                      ["Having ignored", "Ignored", "To ignore", "Being ignore"], "Having ignored", 3,
                      "Капитан сам проигнорировал предупреждения до приказа — активный перфектный оборот «Having ignored»."),
                    q("match", "Сопоставьте причастные обороты с их смыслом:",
                      {"Built on bedrock": "Построенный на скале", "Lacking sufficient funds": "Не имея достаточно средств", "Having read the brief": "Прочитав сводку заранее", "Driven by curiosity": "Движимый любопытством"},
                      "Built on bedrock:Построенный на скале,Lacking sufficient funds:Не имея достаточно средств,Having read the brief:Прочитав сводку заранее,Driven by curiosity:Движимый любопытством", 3,
                      "Главное правило: субъект оборота ОБЯЗАН совпадать с подлежащим главного предложения."),
                    q("choice", "Исправьте «висячее причастие» (dangling participle): Выберите корректное предложение.",
                      ["Peering through the mist, the travelers glimpsed the tower.", "Peering through the mist, the tower appeared suddenly.", "Having peered through the mist, the tower was tall.", "Looking through the mist, a lantern flashed."], "Peering through the mist, the travelers glimpsed the tower.", 4,
                      "Всматриваться сквозь туман могут люди («the travelers»), а не башня («the tower»)."),
                    q("builder", "Соберите предложение, отбросив лишнее: «Окружённый сосновым лесом, замок выглядел неприступным»",
                      ["Surrounded", "by", "pine", "forests", "the", "castle", "looked", "impregnable", "surrounding", "with"], "Surrounded by pine forests the castle looked impregnable", 4,
                      "Страдательный причастный оборот «Surrounded by...» заменяет «Because it was surrounded by...»."),
                    q("translation", "Переведите на английский (через причастный оборот): «Завершив перевод рукописи, учёный вздохнул с облегчением»",
                      {"direction": "RU -> EN", "hint": "Having completed..."},
                      "Having completed the translation of the manuscript the scholar sighed with relief", 5,
                      "«Having completed» идеально подчёркивает, что перевод завершился до вздоха облегчения."),
                    q("qa", "Прочитайте предложение и укажите, кто испытал сомнение: «Encouraged by steady progress, yet mindful of tight deadlines, Elena revised the plan».",
                      {
                          "passage": "Sentence analysis: Encouraged by steady progress, yet mindful of tight deadlines, Elena revised the sprint plan before Monday's review.",
                          "choices": ["Elena", "The deadline", "Monday's review", "Steady progress"]
                      },
                      "Elena", 4,
                      "Оба оборота в начале предложения грамматически относятся строго к подлежащему главной части — Elena."),
                    q("listening", "Прослушайте сложное предложение с причастным оборотом и запишите его:",
                      {"mode": "dictation", "voice": VOICES[1], "translation_ru": "Написанное простым языком, руководство помогло всем новым сотрудникам."},
                      "Written in plain language the guide helped every new employee", 5,
                      "Пассивное причастие «Written» задаёт причину в начале фразы.",
                      "/static/audio/c1_x7_q7.mp3"),
                ],
            },
            "diplomatic_criticism": {
                "title": "Дипломатичные формулировки и критика",
                "description": "Смягчение критики (hedging), конструктивная обратная связь (with all due respect, arguably, room for refinement).",
                "theory_text": (
                    "В профессиональной среде прямую грубую критику заменяют на **hedging** и дипломатичные маркеры:\n"
                    "- *This approach seems slightly counterproductive* вместо *This is bad.*\n"
                    "- *I wonder if we might reconsider...*, *With respect, the evidence suggests...*"
                ),
                "questions": [
                    q("choice", "Выберите самую тактичную формулировку для ревью кода:",
                      ["It might be worth refactoring this loop for better clarity.", "This loop is completely unreadable garbage.", "You must rewrite this immediately.", "Why didn't you think before coding?"], "It might be worth refactoring this loop for better clarity.", 3,
                      "Оборот «It might be worth + -ing» звучит конструктивно и уважительно."),
                    q("match", "Сопоставьте дипломатичные обороты с их целью:",
                      {"To a certain extent": "Частичное согласие", "With all due respect": "Вежливое несогласие", "I am inclined to believe": "Мягкое выражение мнения", "Not entirely convinced": "Осторожный скепсис"},
                      "To a certain extent:Частичное согласие,With all due respect:Вежливое несогласие,I am inclined to believe:Мягкое выражение мнения,Not entirely convinced:Осторожный скепсис", 3,
                      "«Not entirely convinced» гораздо мягче категоричного «You are wrong»."),
                    q("choice", "Дополните вежливое замечание: The interface is visually striking; ___, the onboarding flow could benefit from clearer labels.",
                      ["that said", "consequently", "wrongly", "moreover"], "that said", 4,
                      "«That said» (тем не менее / при этом) мягко переводит похвалу к конструктивному совету."),
                    q("builder", "Соберите дипломатичный ответ (уберите лишнее): «Боюсь, текущая смета превышает наши возможности»",
                      ["I", "am", "afraid", "the", "current", "budget", "exceeds", "our", "capacity", "wrong", "hate"], "I am afraid the current budget exceeds our capacity", 4,
                      "Вводное «I am afraid...» (Боюсь / к сожалению) смягчает отказ."),
                    q("translation", "Переведите на английский: «Возможно, было бы разумнее протестировать гипотезу на меньшей группе»",
                      {"direction": "RU -> EN", "hint": "It might be wiser to..."},
                      "It might be wiser to test the hypothesis on a smaller group", 4,
                      "Сослагательное «might be wiser» идеально для тактичного предложения альтернативы."),
                    q("qa", "Прочитайте письмо и определите главную претензию автора:",
                      {
                          "passage": "Committee feedback: While the proposal demonstrates commendable ambition, the timeline appears somewhat optimistic given current staffing constraints.",
                          "choices": ["The proposed schedule is too short for the current team size", "The proposal lacks any ambition", "The committee wants to hire more staff immediately", "The project theme is uninteresting"]
                      },
                      "The proposed schedule is too short for the current team size", 4,
                      "«Somewhat optimistic timeline» — вежливый эвфемизм для «нереалистично сжатые сроки»."),
                    q("listening", "Прослушайте дипломатичную реплику и запишите её:",
                      {"mode": "dictation", "voice": VOICES[3], "translation_ru": "Полагаю, в этом отчёте есть пространство для дальнейшего уточнения."},
                      "Arguably there is still room for further refinement in this report", 5,
                      "Наречие «arguably» и выражение «room for refinement» характерны для высокого делового регистра.",
                      "/static/audio/c1_x8_q7.mp3"),
                ],
            },
            "translation_paraphrasing": {
                "title": "Сложный перевод и перефразирование",
                "description": "Передача смысла без калькирования с русского, синтаксические трансформации и ключевые перефразирования (key word transformations).",
                "theory_text": (
                    "Избегайте буквальной кальки: русский безличный оборот *«Считается»* или *«Невозможно отрицать»* переводится как *«There is no denying that...»* или *«It stands to reason that...»*.\n"
                    "В перефразировании следите за неизменностью модальности и времени."
                ),
                "questions": [
                    q("choice", "Выберите лучший естественный перевод фразы «Нельзя отрицать, что климат меняется быстро»:",
                      ["There is no denying that the climate is changing rapidly.", "Impossible to deny about climate changes quick.", "One cannot denying that climate is fast changed.", "It is not deny climate rapidly changing."], "There is no denying that the climate is changing rapidly.", 3,
                      "Идиоматический шаблон «There is no denying that...» звучит абсолютно естественно."),
                    q("match", "Сопоставьте синонимичные перефразирования C1:",
                      {"Seldom have I seen": "I have rarely seen", "Little did she suspect": "She had no idea", "Irrespective of cost": "Regardless of the price", "In the event of fire": "If a fire breaks out"},
                      "Seldom have I seen:I have rarely seen,Little did she suspect:She had no idea,Irrespective of cost:Regardless of the price,In the event of fire:If a fire breaks out", 4,
                      "Все четыре пары полностью эквивалентны по смыслу, но различаются регистром."),
                    q("choice", "Перефразируйте с сохранением смысла: «It is impossible that Liam missed the message» →",
                      ["Liam couldn't possibly have missed the message.", "Liam might not miss the message.", "Liam shouldn't have missed the message.", "Liam didn't need to miss the message."], "Liam couldn't possibly have missed the message.", 4,
                      "Невозможность в прошлом — «couldn't (possibly) have + V3»."),
                    q("builder", "Соберите элегантный перевод (отбросив лишнее): «Чем глубже мы изучаем язык, тем яснее видим его логику»",
                      ["The", "deeper", "we", "study", "a", "language", "the", "clearer", "its", "logic", "becomes", "more", "than"], "The deeper we study a language the clearer its logic becomes", 4,
                      "Двойная сравнительная конструкция «The + сравн. степень ..., the + сравн. степень ...»."),
                    q("translation", "Переведите на английский без дословной кальки: «Само собой разумеется, что безопасность данных стоит на первом месте»",
                      {"direction": "RU -> EN", "hint": "It goes without saying that..."},
                      "It goes without saying that data security comes first", 5,
                      "«Само собой разумеется» → идиома «It goes without saying»."),
                    q("qa", "Выберите точный смысловой эквивалент для фразы: «No sooner had the patch gone live than traffic doubled».",
                      {
                          "passage": "Original sentence: No sooner had the optimization patch gone live than server throughput doubled within seconds.",
                          "choices": ["Throughput doubled immediately after the patch went live", "Traffic doubled long before the patch existed", "The patch slowed throughput down", "Nobody noticed the patch"]
                      },
                      "Throughput doubled immediately after the patch went live", 4,
                      "«No sooner ... than» означает мгновенную смену событий: «как только..., сразу...»."),
                    q("listening", "Прослушайте академическую фразу и запишите её точно:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "В конечном счёте успех зависит от последовательности, а не от случайной удачи."},
                      "Ultimately success hinges on consistency rather than sheer luck", 5,
                      "Глагол «hinge on» (держаться/зависеть целиком) и «sheer luck» (чистая случайность).",
                      "/static/audio/c1_x9_q7.mp3"),
                ],
            },
            "c1_final_exam": {
                "title": "Итоговое испытание уровня C1",
                "description": "Выпускной экзамен Advanced (C1): Cleft sentences, Subjunctive, причастные обороты, фразовые глаголы и нюансы риторики.",
                "theory_text": (
                    "На финальном рубеже **C1** соединяются синтаксическая точность (эмфаза, инверсия, причастия, сослагательное наклонение) и безупречный выбор лексического регистра."
                ),
                "questions": [
                    q("choice", "Выберите верное предложение в Subjunctive Mood: The guild statute insists that every apprentice ___ a safety oath.",
                      ["swear", "swears", "swore", "to swear"], "swear", 4,
                      "После «insists that» в формальном стиле используется голый инфинитив без -s («swear»)."),
                    q("match", "Сопоставьте ключевые маркеры C1 с переводом:",
                      {"What struck me was": "Что меня поразило, так это", "Were we to delay": "Если бы мы замешкались", "Be that as it may": "Как бы то ни было", "On the verge of": "На грани чего-либо"},
                      "What struck me was:Что меня поразило, так это,Were we to delay:Если бы мы замешкались,Be that as it may:Как бы то ни было,On the verge of:На грани чего-либо", 4,
                      "«Be that as it may» — устойчивое сослагательное вводное выражение."),
                    q("choice", "Найдите грамматически верное расщеплённое предложение (It-cleft):",
                      ["It was the quiet perseverance of the team that saved the launch.", "It were the quiet perseverance that saved the launch.", "What was saved the launch was perseverance.", "That saved the launch it was perseverance."], "It was the quiet perseverance of the team that saved the launch.", 4,
                      "В It-cleft глагол всегда единственного числа («It was ... that ...»)."),
                    q("builder", "Соберите предложение, отбросив лишнее: «Если бы мы только прислушались к прогнозу ранее, задержки не случилось бы»",
                      ["Had", "we", "heeded", "the", "forecast", "earlier", "the", "delay", "would", "not", "have", "occurred", "if", "did"], "Had we heeded the forecast earlier the delay would not have occurred", 5,
                      "Бессоюзный 3-й условный тип: «Had + подлежащее + V3» вместо «If we had...»."),
                    q("translation", "Переведите на английский: «Именно ясность изложения отличает мастера от дилетанта»",
                      {"direction": "RU -> EN", "hint": "It is clarity of expression that..."},
                      "It is clarity of expression that sets a master apart from an amateur", 5,
                      "Cleft sentence в связке с фразовым глаголом «set apart from» (отличать от)."),
                    q("qa", "Прочитайте итоговое заключение и ответьте: «What does the board conclude?»",
                      {
                          "passage": "Final resolution: Be that as it may, the committee recommends that the legacy archive be preserved intact, lest invaluable historical records perish during migration.",
                          "choices": ["Keep the legacy archive intact to avoid losing records", "Delete all old records before migration", "Postpone the committee indefinitely", "Replace historians with automation"]
                      },
                      "Keep the legacy archive intact to avoid losing records", 5,
                      "«lest ... perish» = чтобы не погибли/не были утеряны; решение — сохранить архив нетронутым."),
                    q("listening", "Контрольный диктант C1 — запишите услышанную фразу:",
                      {"mode": "dictation", "voice": VOICES[3], "translation_ru": "Сколь бы сложной ни казалась задача, методичный подход всегда приносит плоды."},
                      "However daunting the challenge may seem a methodical approach always pays off", 5,
                      "Уступительная конструкция «However + прилагательное + подлежащее + may seem».",
                      "/static/audio/c1_x10_q7.mp3"),
                ],
            },
        },

        # ==================================================================
        # C2 (дополнительные 6 уроков -> вместе с 4 базовыми = 10 уроков)
        # ==================================================================
        "C2": {
            "stylistic_inversion_ellipsis": {
                "title": "Стилистическая инверсия и эллипсис",
                "description": "Литературная инверсия направления и качества (Such was..., So vivid..., Out rushed...), эллипсис в высокой прозе и дебатах.",
                "theory_text": (
                    "На уровне **C2** инверсия применяется не только после отрицаний (*Seldom, Never*), но и для художественной выразительности:\n"
                    "- **Such was his eloquence that...** (Таково было его красноречие, что...)\n"
                    "- **So intricate was the cipher that...**\n"
                    "- **Эллипсис**: *He could have intervened, yet chose not to [intervene].*"
                ),
                "questions": [
                    q("choice", "Выберите верную литературную инверсию: ___ the clamor in the courtyard that not a whisper could be heard inside.",
                      ["Such was", "So was", "Such had", "Thus being"], "Such was", 4,
                      "Перед существительным («the clamor») в вынесенной эмфазе используется именно «Such + be + существительное»."),
                    q("match", "Сопоставьте образцы эллипсиса и инверсии C2 с переводом:",
                      {"So profound was the silence": "Столь глубокой была тишина", "Little did they reckon": "Мало они рассчитывали", "Try as she might": "Как бы она ни старалась", "Should occasion arise": "Коли представится случай"},
                      "So profound was the silence:Столь глубокой была тишина,Little did they reckon:Мало они рассчитывали,Try as she might:Как бы она ни старалась,Should occasion arise:Коли представится случай", 4,
                      "«Try as she might» = глагол + as + местоимение + may/might (уступка высокого стиля)."),
                    q("choice", "Завершите эллиптическую фразу безупречно: She promised to revise the manuscript before Tuesday, and she intends ___.",
                      ["to", "so", "doing", "have"], "to", 4,
                      "После частицы «to» глагол («revise the manuscript») в эллипсисе опускается: «she intends to»."),
                    q("builder", "Соберите предложение, отбросив лишнее: «Из затенённого дверного проёма выскочил гонец с древним свитком»",
                      ["Out", "of", "the", "shadowed", "doorway", "rushed", "a", "messenger", "did", "was"], "Out of the shadowed doorway rushed a messenger", 4,
                      "Инверсия места («Out of the doorway rushed a messenger») без «did», так как вынесено обстоятельство места."),
                    q("translation", "Переведите на английский (со стилистической инверсией): «Столь сложным был лабиринт, что даже проводник потерял тропу»",
                      {"direction": "RU -> EN", "hint": "So intricate was the labyrinth that..."},
                      "So intricate was the labyrinth that even the guide lost the trail", 5,
                      "Перед прилагательным ставится «So + adj + was + noun + that...»."),
                    q("qa", "Прочитайте фрагмент и определите грамматическую функцию выделенного оборота «Come what may»:",
                      {
                          "passage": "Prose excerpt: Come what may, the guild chroniclers vowed to preserve every dialect spoken along the frontier, even when empires shifted overnight.",
                          "choices": ["A formulaic subjunctive concession meaning 'no matter what happens'", "A past simple command", "An interrogative tag", "A passive participle"]
                      },
                      "A formulaic subjunctive concession meaning 'no matter what happens'", 5,
                      "«Come what may» — застывшая сослагательная формула уступки («будь что будет»)."),
                    q("listening", "Прослушайте литературную фразу и запишите её дословно:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Нигде больше в королевстве не сходились столь многие наречия под одной крышей."},
                      "Nowhere else in the realm did so many dialects converge under one roof", 5,
                      "Проверьте инверсию «Nowhere else ... did so many dialects converge».",
                      "/static/audio/c2_x1_q7.mp3"),
                ],
            },
            "archaisms_high_lexis": {
                "title": "Архаизмы и высокоуровневая лексика",
                "description": "Книжная и редкая лексика (ubiquitous, ephemeral, equivocal, sagacious, ameliorate), корни латинского и греческого происхождения.",
                "theory_text": (
                    "Владение **C2** проявляется в точном использовании книжных слов:\n"
                    "- **ephemeral** — скоротечный, мимолётный\n"
                    "- **equivocal** — двусмысленный, уклончивый\n"
                    "- **ameliorate** — смягчать, улучшать (тяжёлое положение)\n"
                    "- **perspicacious / sagacious** — проницательный, мудрый."
                ),
                "questions": [
                    q("choice", "Выберите точное слово уровня C2: Fame on social networks often proves ___, vanishing within a single news cycle.",
                      ["ephemeral", "perpetual", "indelible", "mundane"], "ephemeral", 4,
                      "«Ephemeral» (эфемерный, мимолётный) идеально контрастирует с «vanishing within a cycle»."),
                    q("match", "Сопоставьте книжную лексику C2 с переводом:",
                      {"Ameliorate": "Улучшить / смягчить", "Equivocal": "Двусмысленный", "Sagacious": "Прозорливый", "Ostentatious": "Показной / вычурный"},
                      "Ameliorate:Улучшить / смягчить,Equivocal:Двусмысленный,Sagacious:Прозорливый,Ostentatious:Показной / вычурный", 4,
                      "Все четыре прилагательных и глагол часто встречаются в эссе C2 и литературе."),
                    q("choice", "Выберите верное слово для контекста: Rather than giving a direct reply, the envoy offered a deliberately ___ statement.",
                      ["equivocal", "lucid", "forthright", "unanimous"], "equivocal", 4,
                      "Уклончивый и намеренно двусмысленный ответ — «equivocal statement»."),
                    q("builder", "Соберите предложение, отбросив лишнее: «Эти реформы были призваны смягчить давнее неравенство»",
                      ["These", "reforms", "were", "designed", "to", "ameliorate", "longstanding", "disparities", "worsen", "ignore"], "These reforms were designed to ameliorate longstanding disparities", 5,
                      "Глагол «ameliorate» сочетается со словами вроде «conditions / disparities / hardship»."),
                    q("translation", "Переведите на английский: «Его проницательный анализ пролил свет на скрытые противоречия»",
                      {"direction": "RU -> EN", "hint": "perspicacious / sagacious analysis"},
                      "His perspicacious analysis shed light on the latent contradictions", 5,
                      "Слово «latent» (скрытый, латентный) усиливает высокий регистр фразы."),
                    q("qa", "Прочитайте рецензию и выберите верный синоним слову «ubiquitous» в контексте:",
                      {
                          "passage": "Culture essay: Once viewed as an esoteric curiosity, algorithmic translation has grown so ubiquitous that travelers scarcely notice its silent mediation.",
                          "choices": ["Omnipresent / found everywhere", "Obsolete / forgotten", "Forbidden / illegal", "Unpredictable / rare"]
                      },
                      "Omnipresent / found everywhere", 4,
                      "«Ubiquitous» означает «вездесущий», антоним редкого («esoteric»)."),
                    q("listening", "Прослушайте книжную фразу и запишите её точно:",
                      {"mode": "dictation", "voice": VOICES[3], "translation_ru": "Даже в самые бурные времена он сохранял невозмутимое самообладание."},
                      "Even amidst turbulent upheavals he maintained an imperturbable composure", 5,
                      "Обратите внимание на правописание «imperturbable» (невозмутимый) и «composure».",
                      "/static/audio/c2_x6_q7.mp3"),
                ],
            },
            "multilayer_syntax": {
                "title": "Многослойные сложные предложения",
                "description": "Построение многоуровневых периодов с вложенными определительными, уступительными и номинативными оборотами без потери ясности.",
                "theory_text": (
                    "Сложный синтаксис **C2** опирается на точное согласование и пунктуацию:\n"
                    "- неограничительные определительные с предлогами (*the premise **upon which** the theory rests*),\n"
                    "- абсолютные обороты (*The treaty signed, peace ensued*),\n"
                    "- параллелизм трёх и более однородных конструкций."
                ),
                "questions": [
                    q("choice", "Выберите грамматически безупречный предлог: The foundational premise ___ this entire legal doctrine rests has rarely been challenged.",
                      ["upon which", "on that", "which upon", "whereby it"], "upon which", 4,
                      "После предлога («upon») употребляется только «which» (никогда «that»!)."),
                    q("match", "Сопоставьте синтаксические связки C2 с их функцией:",
                      {"Insofar as": "Постольку поскольку", "By virtue of": "В силу (факта / статуса)", "Notwithstanding": "Несмотря на", "To the extent that": "В той мере, в какой"},
                      "Insofar as:Постольку поскольку,By virtue of:В силу (факта / статуса),Notwithstanding:Несмотря на,To the extent that:В той мере, в какой", 4,
                      "«Notwithstanding» может стоять как перед существительным, так и после него."),
                    q("choice", "Завершите абсолютную конструкцию (Nominative Absolute): ___, the expedition finally resumed its ascent at first light.",
                      ["The blizzard having abated", "Having abated the blizzard", "Which the blizzard abated", "With abated was blizzard"], "The blizzard having abated", 5,
                      "Когда у причастного оборота СВОЙ собственный субъект («the blizzard»), он ставится прямо перед «having abated»."),
                    q("builder", "Соберите период без лишних слов: «Каковы бы ни были его мотивы, его действия породили необратимые последствия»",
                      ["Whatever", "his", "motives", "may", "have", "been", "his", "actions", "yielded", "irreversible", "consequences", "which", "might"], "Whatever his motives may have been his actions yielded irreversible consequences", 5,
                      "Оборот «Whatever + noun + may have been» выражает уступку по поводу прошлого."),
                    q("translation", "Переведите на английский: «Хартия, положения которой разрабатывались десятилетиями, вступила в силу»",
                      {"direction": "RU -> EN", "hint": "whose provisions / came into force"},
                      "The charter whose provisions were drafted over decades came into force", 5,
                      "Притяжательное «whose» используется и для неодушевлённых понятий (the charter whose provisions)."),
                    q("qa", "Прочитайте фрагмент и определите, к чему относится «it» во втором предложении:",
                      {
                          "passage": "Academic prose: The premise that linguistic diversity inevitably hampers commerce ignores centuries of multilingual trade hubs; yet it persists among policymakers.",
                          "choices": ["The premise that diversity hampers commerce", "Multilingual trade hubs", "Centuries of trade", "Linguistic diversity"]
                      },
                      "The premise that diversity hampers commerce", 5,
                      "Именно ошибочный тезис («The premise...») упорно сохраняется среди политиков."),
                    q("listening", "Прослушайте многослойное предложение и запишите его:",
                      {"mode": "dictation", "voice": VOICES[1], "translation_ru": "Когда буря наконец утихла, корабли отплыли к далёкому архипелагу."},
                      "The storm having finally subsided the vessels set sail toward the distant archipelago", 5,
                      "Классический абсолютный причастный оборот «The storm having finally subsided».",
                      "/static/audio/c2_x7_q7.mp3"),
                ],
            },
            "subtext_analysis": {
                "title": "Анализ подтекста и скрытых смыслов",
                "description": "Чтение между строк, пресуппозиции, преуменьшение (understatement), речевые импликатуры в публицистике и диалоге.",
                "theory_text": (
                    "Уровень **C2** требует считывать **подтекст** (implicature):\n"
                    "- Британский *understatement*: *«The outcome was somewhat less than ideal»* часто означает *«полный провал»*.\n"
                    "- Пресуппозиция: *«Have you stopped ignoring code reviews?»* заранее подразумевает, что раньше их игнорировали."
                ),
                "questions": [
                    q("choice", "Какой скрытый смысл несёт реплика рецензента: «One can only admire the sheer audacity with which the author sidesteps every counterargument»?",
                      ["Criticism: the author deliberately evaded opposing facts.", "Praise: the author thoroughly answered every objection.", "Neutrality: there were no counterarguments.", "Confusion: the reviewer missed the main chapter."], "Criticism: the author deliberately evaded opposing facts.", 4,
                      "Саркастичное «admire the audacity with which ... sidesteps» — жёсткая критика уклонения от спора."),
                    q("match", "Сопоставьте фразы подтекста с их реальным значением:",
                      {"Rather ambitious": "Нереалистично", "With mixed results": "Частичная неудача", "Worth noting": "На это стоит обратить серьёзное внимание", "Not without merit": "Довольно разумно"},
                      "Rather ambitious:Нереалистично,With mixed results:Частичная неудача,Worth noting:На это стоит обратить серьёзное внимание,Not without merit:Довольно разумно", 4,
                      "Двойное отрицание (litotes) «not without merit» — сдержанная похвала."),
                    q("choice", "Выберите истинную пресуппозицию вопроса: «Why did the board finally acknowledge the oversight only after the leak?»",
                      ["The board knew or ignored the oversight prior to the leak.", "There was never a leak.", "The board acknowledged the issue years before the leak.", "No oversight occurred."], "The board knew or ignored the oversight prior to the leak.", 5,
                      "Слова «finally ... only after» предполагают задержку признания до самой утечки."),
                    q("builder", "Соберите вежливое преуменьшение (уберите лишнее): «Их первоначальная оценка оказалась несколько далека от реальности»",
                      ["Their", "initial", "estimate", "proved", "somewhat", "wide", "of", "the", "mark", "far", "near"], "Their initial estimate proved somewhat wide of the mark", 5,
                      "Идиома «wide of the mark» мягко означает «совершенно неточно / мимо цели»."),
                    q("translation", "Переведите на английский (с сохранением мягкого литотеса): «Эта архитектура отнюдь не лишена изъянов»",
                      {"direction": "RU -> EN", "hint": "by no means devoid of flaws"},
                      "This architecture is by no means devoid of flaws", 5,
                      "«By no means» + «devoid of» (лишена) звучит остро и точно в дискуссии C2."),
                    q("qa", "Прочитайте диалог и раскройте истинный подтекст ответа Марка:",
                      {
                          "passage": "Elena: Did the client love our bold redesign? Mark: Well, let's just say he spent forty minutes asking whether we still keep backups of the old layout.",
                          "choices": ["The client disliked the redesign and wants the old one back", "The client wants to buy two layouts", "Mark forgot to make backups", "The meeting lasted only five minutes"]
                      },
                      "The client disliked the redesign and wants the old one back", 5,
                      "Если клиент 40 минут спрашивает про бэкапы старого дизайна, новый ему явно не понравился."),
                    q("listening", "Прослушайте фразу с подтекстом и запишите её:",
                      {"mode": "dictation", "voice": VOICES[0], "translation_ru": "Вся его речь казалась примечательной скорее тем, о чём он предпочёл умолчать."},
                      "His entire address was notable chiefly for what he chose to omit", 5,
                      "Глагол «omit» (опустить, умолчать) передаёт критический акцент на пропусках.",
                      "/static/audio/c2_x8_q7.mp3"),
                ],
            },
            "simultaneous_listening": {
                "title": "Синхронное понимание сложных реплик на слух",
                "description": "Распознавание беглой речи носителей (US/UK), диктанты с высокой плотностью смысла, терминология и элизия в быстром темпе.",
                "theory_text": (
                    "На уровне **C2** в беглой речи носители соединяют слова (connected speech) и используют сложную лексику без пауз.\n"
                    "При необходимости используйте кнопку замедления **0.75×** в плеере, но старайтесь схватывать грамматический каркас фразы сразу на лету."
                ),
                "questions": [
                    q("listening", "Прослушайте экспертную реплику и запишите её дословно:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Нюансы устной традиции ускользают от любых поспешных обобщений."},
                      "The subtleties of oral tradition elude any hasty generalizations", 4,
                      "«Elude» (ускользать от) не требует предлога: «elude generalizations».",
                      "/static/audio/c2_x9_q1.mp3"),
                    q("listening", "Прослушайте рассуждение о праве и выберите точный вывод:",
                      {
                          "mode": "comprehension",
                          "voice": VOICES[3],
                          "audio_script": "Had the appellate court upheld the narrow interpretation, dozens of municipal charters would have become unenforceable overnight.",
                          "choices": ["The court rejected the narrow interpretation, keeping charters valid", "Dozens of charters were abolished overnight", "Municipalities refused to appeal", "The court never heard the case"]
                      },
                      "The court rejected the narrow interpretation, keeping charters valid", 5,
                      "Нереальное условие 3-го типа «Had it upheld ... would have become» означает, что суд НЕ поддержал узкое толкование.",
                      "/static/audio/c2_x9_q2.mp3"),
                    q("listening", "Запишите диктант (UK акцент): сложная синтаксическая конструкция:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Чем пристальнее мы всматриваемся в источник, тем более спорным кажется авторство."},
                      "The more closely we scrutinize the source the more contentious its authorship appears", 5,
                      "Проверьте правописание «scrutinize» (тщательно изучать) и «contentious» (спорный).",
                      "/static/audio/c2_x9_q3.mp3"),
                    q("listening", "Прослушайте критический комментарий и определите суть:",
                      {
                          "mode": "comprehension",
                          "voice": VOICES[0],
                          "audio_script": "Far from alleviating the bottleneck, the new caching layer inadvertently shifted contention onto the authentication cluster.",
                          "choices": ["The cache failed to solve the bottleneck and overloaded auth", "The bottleneck disappeared permanently", "Authentication became twice as fast", "No cache layer was deployed"]
                      },
                      "The cache failed to solve the bottleneck and overloaded auth", 5,
                      "«Far from alleviating... shifted contention onto...» — вместо решения проблема сместилась на кластер авторизации.",
                      "/static/audio/c2_x9_q4.mp3"),
                    q("match", "Сопоставьте слова беглого академического аудио с переводом:",
                      {"Inadvertently": "Непреднамеренно", "Scrutinize": "Пристально проверять", "Unenforceable": "Неприменимый на практике", "Alleviate": "Облегчать / снижать нагрузку"},
                      "Inadvertently:Непреднамеренно,Scrutinize:Пристально проверять,Unenforceable:Неприменимый на практике,Alleviate:Облегчать / снижать нагрузку", 4,
                      "Запомните чтение «scrutinize» [ˈskruːtɪnaɪz] и «inadvertently»."),
                    q("translation", "Переведите на английский: «Было бы опрометчиво делать выводы, опираясь на столь скудные звуковые улики»",
                      {"direction": "RU -> EN", "hint": "rash / sparse auditory evidence"},
                      "It would be rash to draw conclusions from such sparse evidence", 5,
                      "«Делать выводы» — устойчивая коллокация «draw conclusions»."),
                ],
            },
            "c2_final_exam": {
                "title": "Финальный экзамен магистра C2",
                "description": "Высший рубеж платформы EngTruck: синтез стилистики, инверсии, редких идиом, подтекста, научного и литературного мастерства.",
                "theory_text": (
                    "На итоговом экзамене **C2 (Mastery)** проверяется свободное владение всеми языковыми регистрами: от тонкой иронии и литературной инверсии до юридических формул и высокоточного аудирования."
                ),
                "questions": [
                    q("choice", "Выберите безупречную грамматическую форму C2: ___ the manuscript to vanish tomorrow, centuries of regional folklore would fade with it.",
                      ["Were", "Was", "Should", "Had"], "Were", 5,
                      "Конструкция «Were + объект + to + V1» выражает гипотетическое будущее условие без «if»."),
                    q("match", "Сопоставьте высшие конструкции уровня C2 с их смыслом:",
                      {"Far be it from me": "Отнюдь не берусь судить", "Suffice it to say": "Достаточно сказать, что", "All things considered": "Принимая во внимание всё", "To all intents and purposes": "По сути дела / фактически"},
                      "Far be it from me:Отнюдь не берусь судить,Suffice it to say:Достаточно сказать, что,All things considered:Принимая во внимание всё,To all intents and purposes:По сути дела / фактически", 5,
                      "«Far be it from me» и «Suffice it to say» сохраняют древний сослагательный порядок без «-s»."),
                    q("choice", "Выберите слово, завершающее мысль точно и без тавтологии: The diplomat's ___ silence spoke volumes about the deadlock behind closed doors.",
                      ["eloquent", "boisterous", "garrulous", "trivial"], "eloquent", 5,
                      "Оксюморон «eloquent silence» (красноречивое молчание) широко применяется в высокой прозе."),
                    q("builder", "Соберите финальный тезис, отбросив лишнее: «Даже малейшее промедление могло бы поставить под угрозу судьбу всей экспедиции»",
                      ["Even", "the", "slightest", "delay", "might", "well", "have", "jeopardized", "the", "entire", "expedition", "has", "was"], "Even the slightest delay might well have jeopardized the entire expedition", 5,
                      "Усиление вероятности в прошлом: «might well have + V3» («весьма вероятно могло бы»)."),
                    q("translation", "Переведите на английский на уровне магистра C2: «Истинное мастерство состоит не в отсутствии сомнений, а в умении мыслить вопреки им»",
                      {"direction": "RU -> EN"},
                      "True mastery lies not in the absence of doubt but in the ability to think despite it", 5,
                      "Выразительный синтаксический параллелизм «not in ..., but in ...»."),
                    q("qa", "Прочитайте заключительный вердикт гильдии и определите смысл идиомы:",
                      {
                          "passage": "Grand Guild Proclamation: After mastering every trial from A1 to C2, you have unequivocally won your spurs as a true steward of the English tongue.",
                          "choices": ["You have proven your competence and earned your rank", "You must retake the beginner course", "You lost your riding boots", "You are leaving the guild"]
                      },
                      "You have proven your competence and earned your rank", 5,
                      "Рыцарская идиома «win one's spurs» означает заслужить признание и высокий ранг своими делами."),
                    q("listening", "Финальный диктант магистра C2 — запишите услышанное напутствие:",
                      {"mode": "dictation", "voice": VOICES[2], "translation_ru": "Владея языком в совершенстве, вы носите ключ к тысяче миров в собственном кармане."},
                      "Having mastered a language thoroughly you carry the key to a thousand worlds", 5,
                      "Блестящее сочетание перфектного причастия «Having mastered» и образной метафоры.",
                      "/static/audio/c2_x10_q7.mp3"),
                ],
            },
        },
    }
