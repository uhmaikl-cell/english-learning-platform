/**
 * EngTruck Learning Dataset (CEFR Standards: A1 Beginner & A2 Elementary)
 * 20 Comprehensive Lesson Decks + Boss Fights
 * Each level contains:
 *  - Spelling (Написание слов по переводу / контексту)
 *  - Dialogue (Интерактивный диалог с персонажами таверны)
 *  - Match (Магическое соединение пар слов линиями)
 *  - Sentence Building (Конструктор предложений из перемешанных токенов)
 *  - Choice / Context (Закрепление правил)
 */

export const lessonsData = [
  // ══════════════════════════════════════════════════════════════════
  // LEVEL A1: BEGINNER (УРОКИ 1 - 10)
  // ══════════════════════════════════════════════════════════════════
  {
    id: 1,
    level: 'A1',
    order_index: 1,
    title: 'Приветствия и глагол To Be',
    description: 'Основа основ английской магии: формы am, is, are и знакомство с путниками.',
    questions_count: 6,
    earned_xp: 80,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE FOOL',
    tarot_numeral: '0',
    questions: [
      {
        id: 101,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Привет»:',
        russian_word: 'Привет',
        correct_answer: 'hello',
        options: ['hello', 'helo', 'holla', 'hallo'],
        hint: 'Стандартное универсальное приветствие на 5 букв.'
      },
      {
        id: 102,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Друг»:',
        russian_word: 'Друг',
        correct_answer: 'friend',
        options: ['friend', 'frend', 'freind', 'friand'],
        hint: 'Пишется через -ie- в середине.'
      },
      {
        id: 103,
        question_type: 'dialogue',
        npc_name: "Гримток (Трактирщик)",
        npc_avatar: "🧙‍♂️",
        npc_speech: "Greetings, traveler! Welcome to the Rusty Rune tavern. What is your name?",
        prompt: "Гримток приветствует вас у камина. Ответьте на его реплику:",
        correct_answer: "Hello, my name is Alex.",
        options: ["Hello, my name is Alex.", "I am twenty coins old.", "The wood table is here.", "Goodbye, yesterday."],
        hint: "Используйте вежливую фразу знакомства: Hello, my name is..."
      },
      {
        id: 104,
        question_type: 'match',
        prompt: "Соедините линиями английские слова с их переводом:",
        options: {
          "Traveler": "Путник",
          "Tavern": "Таверна",
          "Friend": "Друг",
          "Magic": "Магия"
}
      },
      {
        id: 105,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Я из Лондона»',
        correct_answer: 'I am from London',
        options: ['I', 'am', 'from', 'London', 'is', 'at']
      },
      {
        id: 106,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Они мои верные друзья»',
        correct_answer: 'They are my loyal friends',
        options: ['They', 'are', 'my', 'loyal', 'friends', 'is', 'he']
      }
    ]
  },
  {
    id: 2,
    level: 'A1',
    order_index: 2,
    title: 'Предметы таверны и артикли (a / an)',
    description: 'Магические предметы, стол, книга, яблоко и правила определенности.',
    questions_count: 6,
    earned_xp: 80,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE MAGICIAN',
    tarot_numeral: 'I',
    questions: [
      {
        id: 201,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Яблоко»:',
        russian_word: 'Яблоко',
        correct_answer: 'apple',
        options: ['apple', 'aple', 'appel', 'apply']
      },
      {
        id: 202,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Стол»:',
        russian_word: 'Стол',
        correct_answer: 'table',
        options: ['table', 'teble', 'tabel', 'tabl']
      },
      {
        id: 203,
        question_type: 'dialogue',
        npc_name: "Гримток (Трактирщик)",
        npc_avatar: "🧙‍♂️",
        npc_speech: "Where are you from, traveler? Are you from England or the Northern Lands?",
        prompt: "Трактирщик интересуется вашим происхождением. Ответьте ему:",
        correct_answer: "I am from England, but I travel worldwide.",
        options: ["I am from England, but I travel worldwide.", "He is from the tavern tomorrow.", "They are blue shields.", "We are yesterday morning."],
        hint: "Отвечайте от первого лица: I am from..."
      },
      {
        id: 204,
        question_type: 'match',
        prompt: "Соедините местоимения и страны линиями:",
        options: {
          "They": "Они",
          "Kingdom": "Королевство",
          "World": "Мир",
          "We": "Мы"
}
      },
      {
        id: 205,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Яблоко лежит на столе»',
        correct_answer: 'An apple is on the table',
        options: ['An', 'apple', 'is', 'on', 'the', 'table', 'a', 'are']
      },
      {
        id: 206,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Эти книги очень старые»',
        correct_answer: 'These books are very old',
        options: ['These', 'books', 'are', 'very', 'old', 'this', 'is']
      }
    ]
  },
  {
    id: 3,
    level: 'A1',
    order_index: 3,
    title: 'Семья и притяжательные местоимения',
    description: 'My, your, his, her, our, their — защита клана и родословная искателя.',
    questions_count: 6,
    earned_xp: 80,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE HIGH PRIESTESS',
    tarot_numeral: 'II',
    questions: [
      {
        id: 301,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Семья»:',
        russian_word: 'Семья',
        correct_answer: 'family',
        options: ['family', 'famely', 'famili', 'fammily']
      },
      {
        id: 302,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Сестра»:',
        russian_word: 'Сестра',
        correct_answer: 'sister',
        options: ['sister', 'sistar', 'syster', 'sester']
      },
      {
        id: 303,
        question_type: 'dialogue',
        npc_name: "Старый Кузнец Торин",
        npc_avatar: "🛡️",
        npc_speech: "Hail! I am a blacksmith. And who are you in this realm?",
        prompt: "Кузнец спрашивает о вашей профессии. Выберите достойный ответ:",
        correct_answer: "I am a brave wizard seeking knowledge.",
        options: ["I am a brave wizard seeking knowledge.", "I have two hammers on my table.", "He is iron sword.", "She cooks ale yesterday."],
        hint: "Используйте артикль a: I am a wizard."
      },
      {
        id: 304,
        question_type: 'match',
        prompt: "Соедините профессии и звания линиями:",
        options: {
          "Wizard": "Волшебник",
          "Blacksmith": "Кузнец",
          "Knight": "Рыцарь",
          "Scholar": "Ученый"
}
      },
      {
        id: 305,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Моя мать — учительница»',
        correct_answer: 'My mother is a teacher',
        options: ['My', 'mother', 'is', 'a', 'teacher', 'his', 'are']
      },
      {
        id: 306,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Его брат работает в банке»',
        correct_answer: 'His brother works in a bank',
        options: ['His', 'brother', 'works', 'in', 'a', 'bank', 'work', 'her']
      }
    ]
  },
  {
    id: 4,
    level: 'A1',
    order_index: 4,
    title: 'Цвета, числа и описание артефактов',
    description: 'Магические кристаллы, счета золотых монет и базовые прилагательные.',
    questions_count: 6,
    earned_xp: 80,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE EMPRESS',
    tarot_numeral: 'III',
    questions: [
      {
        id: 401,
        question_type: 'spelling',
        prompt: 'Напишите по-английски цвет «Зеленый»:',
        russian_word: 'Зеленый',
        correct_answer: 'green',
        options: ['green', 'grean', 'gren', 'grine']
      },
      {
        id: 402,
        question_type: 'spelling',
        prompt: 'Напишите по-английски число «Семь»:',
        russian_word: 'Семь',
        correct_answer: 'seven',
        options: ['seven', 'sevin', 'sevan', 'sevven']
      },
      {
        id: 403,
        question_type: 'dialogue',
        npc_name: "Менестрель Лира",
        npc_avatar: "🧝‍♀️",
        npc_speech: "Tell me, traveler, does your family dwell in the capital city?",
        prompt: "Менестрель интересуется вашей семьей. Ответьте ей на английском:",
        correct_answer: "My family lives in a quiet village near the mountains.",
        options: ["My family lives in a quiet village near the mountains.", "His books is reading.", "Our sword is family.", "They are my brother today."],
        hint: "Притяжательное местоимение My family..."
      },
      {
        id: 404,
        question_type: 'match',
        prompt: "Соедините притяжательные формы линиями:",
        options: {
          "My brother": "Мой брат",
          "Our home": "Наш дом",
          "Their secret": "Их секрет",
          "Her sister": "Её сестра"
}
      },
      {
        id: 405,
        question_type: 'builder',
        prompt: 'Соберите фразу: «У меня есть четыре зеленых яблока»',
        correct_answer: 'I have four green apples',
        options: ['I', 'have', 'four', 'green', 'apples', 'has', 'apple']
      },
      {
        id: 406,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Она носит теплое желтое пальто»',
        correct_answer: 'She wears a warm yellow coat',
        options: ['She', 'wears', 'a', 'warm', 'yellow', 'coat', 'wear', 'an']
      }
    ]
  },
  {
    id: 5,
    level: 'A1',
    order_index: 5,
    title: 'Present Simple: Распорядок дня (I, you, we, they)',
    description: 'Ежедневные привычки и расписание: пробуждение, завтрак и путь воина.',
    questions_count: 6,
    earned_xp: 80,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE EMPEROR',
    tarot_numeral: 'IV',
    questions: [
      {
        id: 501,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Вода»:',
        russian_word: 'Вода',
        correct_answer: 'water',
        options: ['water', 'watter', 'woter', 'watir']
      },
      {
        id: 502,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Завтрак»:',
        russian_word: 'Завтрак',
        correct_answer: 'breakfast',
        options: ['breakfast', 'brekfast', 'breakfest', 'breakfst']
      },
      {
        id: 503,
        question_type: 'dialogue',
        npc_name: "Торговец редкостями",
        npc_avatar: "🪙",
        npc_speech: "Look at this cloak! It is woven from shadow threads. Do you like dark colors?",
        prompt: "Торговец предлагает вам зачарованный плащ. Ответьте ему:",
        correct_answer: "I prefer black and crimson robes for my journey.",
        options: ["I prefer black and crimson robes for my journey.", "It is very cold tomorrow.", "The boots are green stone.", "Yes, I have five horses."],
        hint: "Используйте названия цветов: black, crimson..."
      },
      {
        id: 504,
        question_type: 'match',
        prompt: "Соедините цвета и одежду линиями:",
        options: {
          "Golden cloak": "Золотой плащ",
          "Leather boots": "Кожаные сапоги",
          "Silver ring": "Серебряное кольцо",
          "Dark armor": "Темный доспех"
}
      },
      {
        id: 505,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Мы пьем черный чай каждый день»',
        correct_answer: 'We drink black tea every day',
        options: ['We', 'drink', 'black', 'tea', 'every', 'day', 'drinks', 'at']
      },
      {
        id: 506,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Они ходят в школу вместе»',
        correct_answer: 'They walk to school together',
        options: ['They', 'walk', 'to', 'school', 'together', 'walks', 'at']
      }
    ]
  },
  {
    id: 6,
    level: 'A1',
    order_index: 6,
    title: 'Present Simple: Третье лицо (He / She / It)',
    description: 'Окончание -s/-es в настоящем времени: читает, пьет, живет.',
    questions_count: 6,
    earned_xp: 80,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE HIEROPHANT',
    tarot_numeral: 'V',
    questions: [
      {
        id: 601,
        question_type: 'spelling',
        prompt: 'Напишите форму глагола «Читает» (read + s):',
        russian_word: 'Читает',
        correct_answer: 'reads',
        options: ['reads', 'reades', 'reds', 'read']
      },
      {
        id: 602,
        question_type: 'spelling',
        prompt: 'Напишите форму глагола «Живет» (live + s):',
        russian_word: 'Живет',
        correct_answer: 'lives',
        options: ['lives', 'livs', 'livez', 'live']
      },
      {
        id: 603,
        question_type: 'dialogue',
        npc_name: "Гримток (Трактирщик)",
        npc_avatar: "🧙‍♂️",
        npc_speech: "What time is it by the tavern clock? The night draws near!",
        prompt: "Гримток спрашивает точное время. Укажите время по часам:",
        correct_answer: "It is seven o’clock in the evening.",
        options: ["It is seven o’clock in the evening.", "It is three days past.", "I am seven years clock.", "The time is night ale."],
        hint: "Время указывается через It is ... o'clock."
      },
      {
        id: 604,
        question_type: 'match',
        prompt: "Соедините временные предлоги линиями:",
        options: {
          "At night": "Ночью",
          "In the morning": "Утром",
          "On Monday": "В понедельник",
          "At midnight": "В полночь"
}
      },
      {
        id: 605,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Он читает книгу каждый вечер»',
        correct_answer: 'He reads a book every evening',
        options: ['He', 'reads', 'a', 'book', 'every', 'evening', 'read', 'the']
      },
      {
        id: 606,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Она живет в большом замке»',
        correct_answer: 'She lives in a large castle',
        options: ['She', 'lives', 'in', 'a', 'large', 'castle', 'live', 'at']
      }
    ]
  },
  {
    id: 7,
    level: 'A1',
    order_index: 7,
    title: 'Вопросы и отрицания (Do / Does)',
    description: 'Искусство вопросов в таверне: Do you like...? She does not want...',
    questions_count: 6,
    earned_xp: 80,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE LOVERS',
    tarot_numeral: 'VI',
    questions: [
      {
        id: 701,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Вопрос»:',
        russian_word: 'Вопрос',
        correct_answer: 'question',
        options: ['question', 'kwestion', 'questin', 'queshtion']
      },
      {
        id: 702,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Слушать»:',
        russian_word: 'Слушать',
        correct_answer: 'listen',
        options: ['listen', 'listin', 'lisen', 'listan']
      },
      {
        id: 703,
        question_type: 'dialogue',
        npc_name: "Следопыт Роланд",
        npc_avatar: "🏹",
        npc_speech: "I hunt wolves every twilight. What do you do every day in your guild?",
        prompt: "Следопыт расспрашивает о ваших ежедневных привычках:",
        correct_answer: "I study ancient spell scrolls every morning.",
        options: ["I study ancient spell scrolls every morning.", "I was studied yesterday.", "He study scrolls always.", "They are studying tomorrow."],
        hint: "Present Simple: I study..."
      },
      {
        id: 704,
        question_type: 'match',
        prompt: "Соедините глаголы привычек линиями:",
        options: {
          "Always read": "Всегда читать",
          "Usually practice": "Обычно практиковать",
          "Often explore": "Часто исследовать",
          "Never surrender": "Никогда не сдаваться"
}
      },
      {
        id: 705,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Вы говорите по-английски?»',
        correct_answer: 'Do you speak English',
        options: ['Do', 'you', 'speak', 'English', 'Does', 'speaks']
      },
      {
        id: 706,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Он не живет в этой деревне»',
        correct_answer: 'He does not live in this village',
        options: ['He', 'does', 'not', 'live', 'in', 'this', 'village', 'do', 'lives']
      }
    ]
  },
  {
    id: 8,
    level: 'A1',
    order_index: 8,
    title: 'Модальный глагол Can (Способности и просьбы)',
    description: '«Я могу сотворить заклинание!» — использование can / cannot.',
    questions_count: 6,
    earned_xp: 80,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE CHARIOT',
    tarot_numeral: 'VII',
    questions: [
      {
        id: 801,
        question_type: 'spelling',
        prompt: 'Напишите по-английски глагол «Плавать»:',
        russian_word: 'Плавать',
        correct_answer: 'swim',
        options: ['swim', 'swimm', 'swym', 'swimn']
      },
      {
        id: 802,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Гитара»:',
        russian_word: 'Гитара',
        correct_answer: 'guitar',
        options: ['guitar', 'gitar', 'guiter', 'gitarr']
      },
      {
        id: 803,
        question_type: 'dialogue',
        npc_name: "Гримток (Трактирщик)",
        npc_avatar: "🧙‍♂️",
        npc_speech: "Do you understand goblin runes, or do they puzzle your mind?",
        prompt: "Гримток задает вопрос в Present Simple. Ответьте отрицанием:",
        correct_answer: "No, I do not understand these ancient runes yet.",
        options: ["No, I do not understand these ancient runes yet.", "No, I am not understand.", "Yes, he does understands.", "I no understand runes."],
        hint: "Отрицание с глаголом do: I do not understand..."
      },
      {
        id: 804,
        question_type: 'match',
        prompt: "Соедините вопросительные и отрицательные формы:",
        options: {
          "Does he know": "Знает ли он",
          "We do not fear": "Мы не боимся",
          "Do they speak": "Говорят ли они",
          "She does not fail": "Она не ошибается"
}
      },
      {
        id: 805,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Вы можете открыть ворота, пожалуйста?»',
        correct_answer: 'Can you open the gate please',
        options: ['Can', 'you', 'open', 'the', 'gate', 'please', 'do', 'opens']
      },
      {
        id: 806,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Он умеет играть на лютне»',
        correct_answer: 'He can play the lute',
        options: ['He', 'can', 'play', 'the', 'lute', 'plays', 'to']
      }
    ]
  },
  {
    id: 9,
    level: 'A1',
    order_index: 9,
    title: 'Еда, таверна и заказ у трактирщика',
    description: '«Сколько это стоит? Я бы хотел чашку чая.» — заказ блюд и there is/are.',
    questions_count: 6,
    earned_xp: 80,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'STRENGTH',
    tarot_numeral: 'VIII',
    questions: [
      {
        id: 901,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Кофе»:',
        russian_word: 'Кофе',
        correct_answer: 'coffee',
        options: ['coffee', 'coffe', 'koffee', 'caffee']
      },
      {
        id: 902,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Сыр»:',
        russian_word: 'Сыр',
        correct_answer: 'cheese',
        options: ['cheese', 'chese', 'chise', 'cheeze']
      },
      {
        id: 903,
        question_type: 'dialogue',
        npc_name: "Трактирная служанка Хильда",
        npc_avatar: "🍺",
        npc_speech: "Good eve! What would you like to order from the kitchen, brave traveler?",
        prompt: "Сделайте заказ ужина в таверне вежливой фразой:",
        correct_answer: "I would like hot roasted meat and a mug of cider, please.",
        options: ["I would like hot roasted meat and a mug of cider, please.", "Give me food yesterday.", "I eating bread now.", "He wants water please."],
        hint: "Используйте вежливый оборот: I would like..."
      },
      {
        id: 904,
        question_type: 'match',
        prompt: "Соедините блюда таверны линиями:",
        options: {
          "Roasted chicken": "Жареная курица",
          "Warm bread": "Теплый хлеб",
          "Spiced cider": "Пряный сидр",
          "Mushroom stew": "Грибная похлебка"
}
      },
      {
        id: 905,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Сколько стоит эта кружка эля?»',
        correct_answer: 'How much is this mug of ale',
        options: ['How', 'much', 'is', 'this', 'mug', 'of', 'ale', 'many', 'are']
      },
      {
        id: 906,
        question_type: 'builder',
        prompt: 'Соберите фразу: «На деревянной тарелке лежит сыр»',
        correct_answer: 'There is cheese on the wooden plate',
        options: ['There', 'is', 'cheese', 'on', 'the', 'wooden', 'plate', 'are', 'a']
      }
    ]
  },
  {
    id: 10,
    level: 'A1',
    order_index: 10,
    title: 'Город и ориентирование: Финал ранга A1',
    description: 'Улицы, повороты, указатели и подготовка к битве с Гоблином Грамматики!',
    questions_count: 6,
    earned_xp: 100,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE HERMIT',
    tarot_numeral: 'IX',
    questions: [
      {
        id: 1001,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Улица»:',
        russian_word: 'Улица',
        correct_answer: 'street',
        options: ['street', 'strit', 'streat', 'strete']
      },
      {
        id: 1002,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Больница»:',
        russian_word: 'Больница',
        correct_answer: 'hospital',
        options: ['hospital', 'hospitle', 'hospitel', 'haspital']
      },
      {
        id: 1003,
        question_type: 'dialogue',
        npc_name: "Гоблин Гримток",
        npc_avatar: "🧙‍♂️",
        npc_speech: "Before you face the dungeon boss: can you cast shield wards and wield light magic?",
        prompt: "Гримток проверяет ваши боевые способности с модальным глаголом Can:",
        correct_answer: "Yes, I can cast powerful wards and protect my allies.",
        options: ["Yes, I can cast powerful wards and protect my allies.", "Yes, I can to cast magic.", "I am can casting.", "No, he cannot spells."],
        hint: "После can глагол идет в начальной форме без to: I can cast..."
      },
      {
        id: 1004,
        question_type: 'match',
        prompt: "Соедините способности с переводом линиями:",
        options: {
          "Can defeat": "Может победить",
          "Cannot escape": "Не может сбежать",
          "Can translate": "Может перевести",
          "Can unlock": "Может отпереть"
}
      },
      {
        id: 1005,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Поверните направо возле старой башни»',
        correct_answer: 'Turn right near the old tower',
        options: ['Turn', 'right', 'near', 'the', 'old', 'tower', 'turning', 'at']
      },
      {
        id: 1006,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Есть ли здесь поблизости постоялый двор?»',
        correct_answer: 'Is there an inn near here',
        options: ['Is', 'there', 'an', 'inn', 'near', 'here', 'are', 'a']
      }
    ]
  },

  // ══════════════════════════════════════════════════════════════════
  // LEVEL A2: ELEMENTARY (УРОКИ 11 - 20)
  // ══════════════════════════════════════════════════════════════════
  {
    id: 11,
    level: 'A2',
    order_index: 1,
    title: 'Past Simple: Правильные глаголы (-ed)',
    description: 'Врата прошлого: летописи минувших дней, окончание -ed и временные маркеры.',
    questions_count: 6,
    earned_xp: 90,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'WHEEL OF FORTUNE',
    tarot_numeral: 'X',
    questions: [
      {
        id: 1101,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Вчера»:',
        russian_word: 'Вчера',
        correct_answer: 'yesterday',
        options: ['yesterday', 'yesterdey', 'yestarday', 'yesterdae']
      },
      {
        id: 1102,
        question_type: 'spelling',
        prompt: 'Напишите прошедшую форму «Посетил» (visit + ed):',
        russian_word: 'Посетил',
        correct_answer: 'visited',
        options: ['visited', 'visitted', 'viseted', 'visiting']
      },
      {
        id: 1103,
        question_type: 'dialogue',
        npc_name: "Ветеран стражи",
        npc_avatar: "⚔️",
        npc_speech: "Yesterday the goblins attacked the gate! Did you defend the walls?",
        prompt: "Стражник спрашивает о вчерашней битве в Past Simple:",
        correct_answer: "Yes, I defended the eastern tower and saved the gatekeeper.",
        options: ["Yes, I defended the eastern tower and saved the gatekeeper.", "Yes, I defend yesterday.", "I was defend the tower.", "He defended tomorrow."],
        hint: "Past Simple правильных глаголов: defended, saved."
      },
      {
        id: 1104,
        question_type: 'match',
        prompt: "Соедините формы прошедшего времени линиями:",
        options: {
          "Walked": "Шел / Гулял",
          "Attacked": "Атаковал",
          "Opened": "Открыл",
          "Decided": "Решил"
}
      },
      {
        id: 1105,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Мы посетили музей в прошлые выходные»',
        correct_answer: 'We visited a museum last weekend',
        options: ['We', 'visited', 'a', 'museum', 'last', 'weekend', 'visit', 'the']
      },
      {
        id: 1106,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Она убрала свою комнату в субботу»',
        correct_answer: 'She cleaned her room on Saturday',
        options: ['She', 'cleaned', 'her', 'room', 'on', 'Saturday', 'clean', 'at']
      }
    ]
  },
  {
    id: 12,
    level: 'A2',
    order_index: 2,
    title: 'Past Simple: Неправильные глаголы (Irregular Verbs)',
    description: 'Went, bought, saw, had — тайные свитки непокорных глаголов древности.',
    questions_count: 6,
    earned_xp: 90,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'JUSTICE',
    tarot_numeral: 'XI',
    questions: [
      {
        id: 1201,
        question_type: 'spelling',
        prompt: 'Напишите форму прошедшего времени глагола buy («Купил»):',
        russian_word: 'Купил',
        correct_answer: 'bought',
        options: ['bought', 'brought', 'baught', 'bougt']
      },
      {
        id: 1202,
        question_type: 'spelling',
        prompt: 'Напишите форму прошедшего времени глагола go («Пошел / Уехал»):',
        russian_word: 'Пошел',
        correct_answer: 'went',
        options: ['went', 'gone', 'goed', 'want']
      },
      {
        id: 1203,
        question_type: 'dialogue',
        npc_name: "Архимаг Элдрин",
        npc_avatar: "🔮",
        npc_speech: "Where did you find this enchanted relic? Who gave it to you?",
        prompt: "Архимаг спрашивает о происхождении артефакта:",
        correct_answer: "I found it in the crypt, and an old hermit gave me the key.",
        options: ["I found it in the crypt, and an old hermit gave me the key.", "I finded it yesterday.", "He gived me key.", "I was found key."],
        hint: "Неправильные глаголы: find -> found, give -> gave."
      },
      {
        id: 1204,
        question_type: 'match',
        prompt: "Соедините неправильные глаголы прошедшего времени:",
        options: {
          "Saw": "Увидел (see)",
          "Came": "Пришел (come)",
          "Went": "Пошел (go)",
          "Took": "Взял (take)"
}
      },
      {
        id: 1205,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Она купила билет на ночной корабль»',
        correct_answer: 'She bought a ticket for the night ship',
        options: ['She', 'bought', 'a', 'ticket', 'for', 'the', 'night', 'ship', 'buy', 'to']
      },
      {
        id: 1206,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Он увидел странную тень за окном»',
        correct_answer: 'He saw a strange shadow outside',
        options: ['He', 'saw', 'a', 'strange', 'shadow', 'outside', 'see', 'seen']
      }
    ]
  },
  {
    id: 13,
    level: 'A2',
    order_index: 3,
    title: 'Степени сравнения (Comparatives & Superlatives)',
    description: 'Быстрее клинка, мудрее дракона: faster, the most expensive, better.',
    questions_count: 6,
    earned_xp: 90,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE HANGED MAN',
    tarot_numeral: 'XII',
    questions: [
      {
        id: 1301,
        question_type: 'spelling',
        prompt: 'Напишите сравнительную форму слова fast («Быстрее»):',
        russian_word: 'Быстрее',
        correct_answer: 'faster',
        options: ['faster', 'fastest', 'more fast', 'fasteur']
      },
      {
        id: 1302,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Дорогой» (по цене):',
        russian_word: 'Дорогой',
        correct_answer: 'expensive',
        options: ['expensive', 'expensiv', 'expencive', 'expensife']
      },
      {
        id: 1303,
        question_type: 'dialogue',
        npc_name: "Вор-карманник Слай",
        npc_avatar: "🗡️",
        npc_speech: "Psst! Where is the secret chest hidden in this tavern hall?",
        prompt: "Укажите предлог места для скрытого сундука:",
        correct_answer: "The secret chest is behind the counter, under the floorboards.",
        options: ["The secret chest is behind the counter, under the floorboards.", "The chest is at the table yesterday.", "Between morning and night.", "It is into wall."],
        hint: "Предлоги места: behind (позади), under (под)."
      },
      {
        id: 1304,
        question_type: 'match',
        prompt: "Соедините пространственные предлоги линиями:",
        options: {
          "Between": "Между",
          "Behind": "Позади",
          "Under": "Под",
          "In front of": "Перед"
}
      },
      {
        id: 1305,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Золото дороже, чем серебро»',
        correct_answer: 'Gold is more expensive than silver',
        options: ['Gold', 'is', 'more', 'expensive', 'than', 'silver', 'then', 'most']
      },
      {
        id: 1306,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Эта башня выше, чем все остальные»',
        correct_answer: 'This tower is taller than all others',
        options: ['This', 'tower', 'is', 'taller', 'than', 'all', 'others', 'tall', 'then']
      }
    ]
  },
  {
    id: 14,
    level: 'A2',
    order_index: 4,
    title: 'Будущее время: Планы (Be going to)',
    description: '«Я собираюсь отправиться в путь»: намерение, пророчества и планы.',
    questions_count: 6,
    earned_xp: 90,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'DEATH (REBIRTH)',
    tarot_numeral: 'XIII',
    questions: [
      {
        id: 1401,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Завтра»:',
        russian_word: 'Завтра',
        correct_answer: 'tomorrow',
        options: ['tomorrow', 'tomorow', 'tommorrow', 'tommorow']
      },
      {
        id: 1402,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Путешествовать»:',
        russian_word: 'Путешествовать',
        correct_answer: 'travel',
        options: ['travel', 'travvel', 'travle', 'traval']
      },
      {
        id: 1403,
        question_type: 'dialogue',
        npc_name: "Оружейник Гарольд",
        npc_avatar: "🔨",
        npc_speech: "Which blade is superior: the steel broadsword or the silver rapier?",
        prompt: "Сравните два клинка в сравнительной степени (Comparatives):",
        correct_answer: "The silver rapier is lighter and sharper than the broadsword.",
        options: ["The silver rapier is lighter and sharper than the broadsword.", "It is more light than sword.", "The rapier is sharpest.", "Steel is good than silver."],
        hint: "Сравнительная степень: lighter and sharper than..."
      },
      {
        id: 1404,
        question_type: 'match',
        prompt: "Соедините сравнительные формы прилагательных:",
        options: {
          "Stronger": "Сильнее",
          "Faster": "Быстрее",
          "More dangerous": "Опаснее",
          "Braver": "Храбрее"
}
      },
      {
        id: 1405,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Я собираюсь навестить старого мага»',
        correct_answer: 'I am going to visit the old wizard',
        options: ['I', 'am', 'going', 'to', 'visit', 'the', 'old', 'wizard', 'will', 'go']
      },
      {
        id: 1406,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Они собираются построить новую крепость»',
        correct_answer: 'They are going to build a new fortress',
        options: ['They', 'are', 'going', 'to', 'build', 'a', 'new', 'fortress', 'is', 'built']
      }
    ]
  },
  {
    id: 15,
    level: 'A2',
    order_index: 5,
    title: 'Present Continuous: Действие прямо сейчас',
    description: 'В пылу битвы: что происходит в этот самый миг (am/is/are + V-ing).',
    questions_count: 6,
    earned_xp: 90,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'TEMPERANCE',
    tarot_numeral: 'XIV',
    questions: [
      {
        id: 1501,
        question_type: 'spelling',
        prompt: 'Напишите форму глагола «Пишет» (write + ing):',
        russian_word: 'Пишет',
        correct_answer: 'writing',
        options: ['writing', 'writeing', 'writting', 'wryting']
      },
      {
        id: 1502,
        question_type: 'spelling',
        prompt: 'Напишите форму глагола «Ожидает» (wait + ing):',
        russian_word: 'Ожидает',
        correct_answer: 'waiting',
        options: ['waiting', 'waitting', 'wayting', 'waitng']
      },
      {
        id: 1503,
        question_type: 'dialogue',
        npc_name: "Летописец Бранд",
        npc_avatar: "📜",
        npc_speech: "Who is the most powerful sorcerer in all the kingdom chronicles?",
        prompt: "Ответьте в превосходной степени (Superlatives):",
        correct_answer: "Archmage Eldrin is the greatest and most famous sorcerer of our age.",
        options: ["Archmage Eldrin is the greatest and most famous sorcerer of our age.", "He is greater sorcerer.", "He is most great man.", "Eldrin is the famousest."],
        hint: "Превосходная степень: the greatest and most famous..."
      },
      {
        id: 1504,
        question_type: 'match',
        prompt: "Соедините превосходные формы прилагательных:",
        options: {
          "The strongest": "Самый сильный",
          "The most ancient": "Самый древний",
          "The darkest": "Самый темный",
          "The best": "Самый лучший"
}
      },
      {
        id: 1505,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Она пишет письмо прямо сейчас»',
        correct_answer: 'She is writing a letter right now',
        options: ['She', 'is', 'writing', 'a', 'letter', 'right', 'now', 'writes', 'are']
      },
      {
        id: 1506,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Они ждут прибытия каравана»',
        correct_answer: 'They are waiting for the caravan',
        options: ['They', 'are', 'waiting', 'for', 'the', 'caravan', 'is', 'wait']
      }
    ]
  },
  {
    id: 16,
    level: 'A2',
    order_index: 6,
    title: 'Past Continuous: Прошедшее длящееся (Was / Were + ing)',
    description: '«Я читал свиток, когда раздался гром»: прерванное действие в прошлом.',
    questions_count: 6,
    earned_xp: 90,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE DEVIL',
    tarot_numeral: 'XV',
    questions: [
      {
        id: 1601,
        question_type: 'spelling',
        prompt: 'Напишите союз «В то время как / пока»:',
        russian_word: 'В то время как',
        correct_answer: 'while',
        options: ['while', 'whyle', 'wile', 'whil']
      },
      {
        id: 1602,
        question_type: 'spelling',
        prompt: 'Напишите глагол «Шел дождь» (rain + ing):',
        russian_word: 'Шел дождь',
        correct_answer: 'raining',
        options: ['raining', 'rainning', 'rayning', 'raning']
      },
      {
        id: 1603,
        question_type: 'dialogue',
        npc_name: "Провидица Морвен",
        npc_avatar: "🔮",
        npc_speech: "Dark shadows gather on the northern hills. Will you march with us when war comes?",
        prompt: "Дайте клятву верности в будущем времени Future Simple (Will):",
        correct_answer: "I will stand with you, and my blade will defend the innocent.",
        options: ["I will stand with you, and my blade will defend the innocent.", "I will to stand with you.", "I am standing tomorrow.", "He will stands with us."],
        hint: "Future Simple: I will stand..."
      },
      {
        id: 1604,
        question_type: 'match',
        prompt: "Соедините будущие намерения линиями:",
        options: {
          "I will return": "Я вернусь",
          "We will conquer": "Мы победим",
          "They will arrive": "Они прибудут",
          "It will happen": "Это случится"
}
      },
      {
        id: 1605,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Они шли по темному лесу»',
        correct_answer: 'They were walking in the dark forest',
        options: ['They', 'were', 'walking', 'in', 'the', 'dark', 'forest', 'was', 'walk']
      },
      {
        id: 1606,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Что вы читали в восемь часов?»',
        correct_answer: 'What were you reading at eight oclock',
        options: ['What', 'were', 'you', 'reading', 'at', 'eight', 'oclock', 'was', 'did']
      }
    ]
  },
  {
    id: 17,
    level: 'A2',
    order_index: 7,
    title: 'Модальные глаголы: Must, Should, Have to',
    description: 'Обязательства воина и советы знахаря: You must... / You should see a doctor.',
    questions_count: 6,
    earned_xp: 90,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE TOWER',
    tarot_numeral: 'XVI',
    questions: [
      {
        id: 1701,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Лекарство / Зелье»:',
        russian_word: 'Лекарство',
        correct_answer: 'medicine',
        options: ['medicine', 'medecine', 'medicen', 'medisine']
      },
      {
        id: 1702,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Совет»:',
        russian_word: 'Совет',
        correct_answer: 'advice',
        options: ['advice', 'advise', 'advisse', 'advise']
      },
      {
        id: 1703,
        question_type: 'dialogue',
        npc_name: "Гоблин Гримток",
        npc_avatar: "🧙‍♂️",
        npc_speech: "The road ahead is perilous. What are you going to prepare for the expedition?",
        prompt: "Расскажите о запланированном действии с конструкцией Be going to:",
        correct_answer: "I am going to purchase healing potions and a sturdy shield.",
        options: ["I am going to purchase healing potions and a sturdy shield.", "I am go to buy potions.", "He going purchase shields.", "I will going to potions."],
        hint: "Конструкция: I am going to purchase..."
      },
      {
        id: 1704,
        question_type: 'match',
        prompt: "Соедините фразы планов линиями:",
        options: {
          "Going to travel": "Собирается путешествовать",
          "Going to train": "Собирается тренироваться",
          "Going to learn": "Собирается учиться",
          "Going to win": "Собирается победить"
}
      },
      {
        id: 1705,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Вам следует пить больше теплого чая»',
        correct_answer: 'You should drink more warm tea',
        options: ['You', 'should', 'drink', 'more', 'warm', 'tea', 'must', 'drinks']
      },
      {
        id: 1706,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Я должен проснуться на рассвете»',
        correct_answer: 'I have to wake up at dawn',
        options: ['I', 'have', 'to', 'wake', 'up', 'at', 'dawn', 'has', 'must']
      }
    ]
  },
  {
    id: 18,
    level: 'A2',
    order_index: 8,
    title: 'Ремесло, гильдии и деловой английский',
    description: 'Встречи мастеров, расписание торговых караванов: schedule, colleague, meeting.',
    questions_count: 6,
    earned_xp: 90,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE STAR',
    tarot_numeral: 'XVII',
    questions: [
      {
        id: 1801,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Расписание»:',
        russian_word: 'Расписание',
        correct_answer: 'schedule',
        options: ['schedule', 'shedule', 'scedule', 'schedulle']
      },
      {
        id: 1802,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Коллега»:',
        russian_word: 'Коллега',
        correct_answer: 'colleague',
        options: ['colleague', 'colegue', 'collegue', 'colleage']
      },
      {
        id: 1803,
        question_type: 'dialogue',
        npc_name: "Хранитель кладовой",
        npc_avatar: "🏺",
        npc_speech: "How much grain and how many barrels of water remain in the storehouse?",
        prompt: "Используйте much (для неисчисляемых) и many (для исчисляемых):",
        correct_answer: "There is much grain, but there are only a few barrels left.",
        options: ["There is much grain, but there are only a few barrels left.", "There are many grain here.", "There is many waters.", "Much barrels are empty."],
        hint: "Much grain (неисчисляемое) и few barrels (исчисляемое)."
      },
      {
        id: 1804,
        question_type: 'match',
        prompt: "Соедините квантификаторы с существительными:",
        options: {
          "Much gold": "Много золота",
          "Many coins": "Много монет",
          "Some bread": "Немного хлеба",
          "Any questions": "Какие-либо вопросы"
}
      },
      {
        id: 1805,
        question_type: 'builder',
        prompt: 'Соберите фразу: «У нас сегодня важная встреча»',
        correct_answer: 'We have an important meeting today',
        options: ['We', 'have', 'an', 'important', 'meeting', 'today', 'a', 'has']
      },
      {
        id: 1806,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Мой коллега пришел рано утром»',
        correct_answer: 'My colleague arrived early this morning',
        options: ['My', 'colleague', 'arrived', 'early', 'this', 'morning', 'arrive', 'at']
      }
    ]
  },
  {
    id: 19,
    level: 'A2',
    order_index: 9,
    title: 'Окружающий мир, погода и природа',
    description: 'Величие гор, дыхание ветра и забота о природе: environment, weather, temperature.',
    questions_count: 6,
    earned_xp: 90,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE MOON',
    tarot_numeral: 'XVIII',
    questions: [
      {
        id: 1901,
        question_type: 'spelling',
        prompt: 'Напишите по-английски «Окружающая среда»:',
        russian_word: 'Окружающая среда',
        correct_answer: 'environment',
        options: ['environment', 'enviroment', 'environmant', 'enviroment']
      },
      {
        id: 1902,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Температура»:',
        russian_word: 'Температура',
        correct_answer: 'temperature',
        options: ['temperature', 'temprature', 'temperatuer', 'temperatue']
      },
      {
        id: 1903,
        question_type: 'dialogue',
        npc_name: "Капитан городской стражи",
        npc_avatar: "🛡️",
        npc_speech: "Listen well: by the King’s law, all travelers must register their weapons before dusk!",
        prompt: "Ответьте с пониманием модального глагола долга Must / Should:",
        correct_answer: "Understood. We must obey the law and we should not draw steel inside.",
        options: ["Understood. We must obey the law and we should not draw steel inside.", "We must to obey law.", "We should drawing steel.", "He must obeys."],
        hint: "После must/should инфинитив без частицы to."
      },
      {
        id: 1904,
        question_type: 'match',
        prompt: "Соедините модальные глаголы с переводом:",
        options: {
          "You must study": "Ты обязан учиться",
          "You should rest": "Тебе следует отдохнуть",
          "You have to go": "Ты вынужден идти",
          "You must not steal": "Ты не должен красть"
}
      },
      {
        id: 1905,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Температура стремительно падает ночью»',
        correct_answer: 'The temperature drops rapidly at night',
        options: ['The', 'temperature', 'drops', 'rapidly', 'at', 'night', 'drop', 'in']
      },
      {
        id: 1906,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Они поднялись на самую высокую гору»',
        correct_answer: 'They climbed the highest mountain together',
        options: ['They', 'climbed', 'the', 'highest', 'mountain', 'together', 'climb', 'higher']
      }
    ]
  },
  {
    id: 20,
    level: 'A2',
    order_index: 10,
    title: 'Present Perfect: Жизненный опыт (Ever, Never, Already)',
    description: 'Вершина ранга A2: «Бывал ли ты когда-нибудь в Лондоне? Я уже завершил квест!»',
    questions_count: 6,
    earned_xp: 120,
    node_type: 'lesson',
    status: 'unlocked',
    tarot_card_name: 'THE SUN',
    tarot_numeral: 'XIX',
    questions: [
      {
        id: 2001,
        question_type: 'spelling',
        prompt: 'Напишите наречие «Уже» (для Present Perfect):',
        russian_word: 'Уже',
        correct_answer: 'already',
        options: ['already', 'allready', 'all ready', 'alredy']
      },
      {
        id: 2002,
        question_type: 'spelling',
        prompt: 'Напишите по-английски слово «Опыт»:',
        russian_word: 'Опыт',
        correct_answer: 'experience',
        options: ['experience', 'experiance', 'experiense', 'expirience']
      },
      {
        id: 2003,
        question_type: 'dialogue',
        npc_name: "Гоблин Гримток",
        npc_avatar: "🧙‍♂️",
        npc_speech: "You stand before the final trial! Have you ever fought a demon lord before?",
        prompt: "Ответьте на вопрос в Present Perfect о жизненном опыте:",
        correct_answer: "No, I have never fought a demon, but I have mastered all ancient spells.",
        options: ["No, I have never fought a demon, but I have mastered all ancient spells.", "No, I did not ever fighted.", "I am have fight demon.", "He have never fought."],
        hint: "Present Perfect: I have never fought, I have mastered."
      },
      {
        id: 2004,
        question_type: 'match',
        prompt: "Соедините фразы Present Perfect линиями:",
        options: {
          "Have achieved": "Достиг",
          "Has completed": "Завершил",
          "Have unlocked": "Разблокировал",
          "Has spoken": "Сказал"
}
      },
      {
        id: 2005,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Вы когда-нибудь бывали в Лондоне?»',
        correct_answer: 'Have you ever been to London',
        options: ['Have', 'you', 'ever', 'been', 'to', 'London', 'did', 'was']
      },
      {
        id: 2006,
        question_type: 'builder',
        prompt: 'Соберите фразу: «Она уже завершила этот сложный проект»',
        correct_answer: 'She has already finished this project',
        options: ['She', 'has', 'already', 'finished', 'this', 'project', 'have', 'finishes']
      }
    ]
  }
]

// ── Goblin Tavernkeeper Lore Quotes & Tips ───────────────────────
export const goblinQuotes = [
  'Эй, путник! Не путай «then» (тогда) и «than» (чем), иначе останешься без золота!',
  'Помни: глагол «to be» меняет обличье как оборотень — I am, He is, They are!',
  'Не забывай окончание -s в Present Simple для He/She/It! Даже гоблины это знают: He drinkS ale!',
  '«Much» — для того, что нельзя сосчитать (вода, эль, золото). «Many» — для звонких монет и яблок!',
  'Хе-хе! В вопросах на помощь приходит верный помощник «Do» или «Does». Без них вопрос развалится!',
  'Глагол «bought» — это прошедшее время от «buy». Не вздумай сказать «buyed», трактир засмеет!',
  '«Since» указывает на точку во времени (since morning), а «for» — на длительность (for 3 days)!',
  'Заметил артикль «an»? Ставь его перед гласными звуками: an apple, an ancient scroll!',
  'Одиннадцатая карта в колоде опасна... Сперва одолей 10 карт, наберись сил!',
  'Говори четко и громко в микрофон! Древняя магия слушает твой акцент!'
]
