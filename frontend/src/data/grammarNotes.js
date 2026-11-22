// C:\Users\uhmai\OneDrive\Desktop\misha_practice\frontend\src\data\grammarNotes.js
// Справочник теоретических грамматических справок для модального окна GrammarModal.
// Справка подбирается по явному полю question.grammar_topic, по ключевым словам
// в формулировке задания либо по типу упражнения (fallback).

const TYPE_NOTES = {
  choice: {
    icon: '🎯',
    title: 'Как выбрать правильный вариант',
    subtitle: 'Multiple choice strategy',
    level: 'A1–B2',
    sections: [
      {
        heading: 'Алгоритм работы с вариантами',
        body: [
          'Сначала прочитайте всё предложение целиком, не глядя на варианты: это помогает восстановить смысл и время действия.',
          'Затем найдите маркеры времени (yesterday, now, every day, since 2020) и согласуйте с ними видо-временную форму глагола.',
          'Проверьте согласование подлежащего и сказуемого, а также форму артикля перед существительным.'
        ],
        examples: [
          { en: 'She ___ to school every day.', ru: 'Маркер every day требует Present Simple: goes.' },
          { en: 'They ___ already finished the task.', ru: 'Маркер already требует Present Perfect: have.' }
        ]
      },
      {
        heading: 'Метод исключения',
        body: [
          'Отбрасывайте варианты, которые нарушают порядок слов или не сочетаются с предлогом.',
          'Из двух грамматически верных вариантов выбирайте тот, что точнее передаёт смысл контекста.'
        ],
        examples: [
          { en: 'I am interested ___ history.', ru: 'Устойчивое сочетание: interested in.' }
        ]
      }
    ],
    tip: 'Если сомневаетесь, произнесите предложение целиком: неверный вариант часто «режет» слух.'
  },
  listening: {
    icon: '🎧',
    title: 'Стратегия аудирования',
    subtitle: 'Listening comprehension',
    level: 'A1–B2',
    sections: [
      {
        heading: 'Два прослушивания',
        body: [
          'При первом прослушивании определите общий смысл и тему записи, не пытаясь запомнить каждое слово.',
          'При втором — сосредоточьтесь на деталях: числах, именах, отрицаниях и временных маркерах.',
          'Если темп слишком высокий, включите замедленное воспроизведение 0.75×.'
        ],
        examples: [
          { en: "I'd rather stay at home tonight.", ru: 'Сокращение I would → I’d важно распознавать на слух.' },
          { en: "He doesn't like coffee, does he?", ru: 'Отрицание и хвостовой вопрос меняют смысл ответа.' }
        ]
      },
      {
        heading: 'Ложные друзья и омофоны',
        body: [
          'Слова there / their / they’re и to / too / two звучат одинаково, но пишутся и переводятся по-разному.',
          'Ориентируйтесь на грамматическую роль слова в предложении, а не только на звучание.'
        ],
        examples: [
          { en: 'They’re going to their house over there.', ru: 'Три формы в одном предложении: they are, their, there.' }
        ]
      }
    ],
    tip: 'Не переводите каждое слово — тренируйте понимание смысловых блоков (chunks).'
  },
  builder: {
    icon: '🧩',
    title: 'Порядок слов в английском предложении',
    subtitle: 'Word order · SVOMPT',
    level: 'A1–B2',
    sections: [
      {
        heading: 'Базовая схема SVOMPT',
        body: [
          'Английское утвердительное предложение строится по схеме Subject → Verb → Object → Manner → Place → Time.',
          'Подлежащее и сказуемое всегда стоят рядом: между ними нельзя вставлять обстоятельство.',
          'Обстоятельство времени обычно занимает позицию в конце, но может выноситься в начало для акцента.'
        ],
        examples: [
          { en: 'She reads books quietly in the library every evening.', ru: 'S — V — O — Manner — Place — Time.' },
          { en: 'Every evening she reads books in the library.', ru: 'Время в начале — допустимый акцент.' }
        ]
      },
      {
        heading: 'Вопросы и отрицания',
        body: [
          'В общем вопросе вспомогательный глагол выходит на первое место: Do you like tea?',
          'Отрицание образуется частицей not после вспомогательного глагола: She does not like tea.',
          'В специальном вопросе вопросительное слово ставится перед вспомогательным глаголом: Where do you live?'
        ],
        examples: [
          { en: 'Where did you go yesterday?', ru: 'Question word + did + subject + verb.' },
          { en: 'He has never been to London.', ru: 'Наречие never ставится после have/has.' }
        ]
      },
      {
        heading: 'Прилагательные и наречия',
        body: [
          'Прилагательное стоит перед существительным (a beautiful garden) или после глагола-связки (the garden is beautiful).',
          'Наречие образа действия обычно следует за глаголом или дополнением.'
        ],
        examples: [
          { en: 'He speaks English fluently.', ru: 'Наречие fluently — после дополнения.' }
        ]
      }
    ],
    tip: 'Собирайте фразу от подлежащего и сказуемого, затем добавляйте обстоятельства места и времени.'
  },
  match: {
    icon: '🔗',
    title: 'Лексические пары и коллокации',
    subtitle: 'Vocabulary · Collocations',
    level: 'A1–B2',
    sections: [
      {
        heading: 'Как запоминать пары',
        body: [
          'Слово лучше усваивается в устойчивом сочетании: make a decision, take a break, pay attention.',
          'Обращайте внимание на часть речи: существительное, глагол и прилагательное образуют разные семьи слов.',
          'Проверяйте сочетаемость с предлогом: depend on, listen to, be good at.'
        ],
        examples: [
          { en: 'make a decision', ru: 'принять решение (не do a decision)' },
          { en: 'depend on', ru: 'зависеть от (предлог on обязателен)' }
        ]
      },
      {
        heading: 'Стратегия сопоставления',
        body: [
          'Сначала отметьте пары, в которых уверены, затем работайте методом исключения.',
          'Если пара ошибочна, разорвите её повторным нажатием и попробуйте другой вариант.'
        ],
        examples: [
          { en: 'borrow ↔ взять взаймы; lend ↔ дать взаймы', ru: 'Противоположные направления действия.' }
        ]
      }
    ],
    tip: 'Учите слова парами «слово + перевод + пример», а не изолированно.'
  },
  spelling: {
    icon: '✍️',
    title: 'Орфография: типичные ошибки',
    subtitle: 'Spelling rules',
    level: 'A1–B2',
    sections: [
      {
        heading: 'Удвоение согласных',
        body: [
          'В односложных словах после короткого гласного конечная согласная удваивается перед -ing и -ed: stop → stopped, run → running.',
          'В британском английском удваивается l: travel → travelled.'
        ],
        examples: [
          { en: 'begin → beginning', ru: 'Ударение на последнем слоге — согласная удваивается.' },
          { en: 'visit → visiting', ru: 'Ударение на первом слоге — удвоения нет.' }
        ]
      },
      {
        heading: 'Немое -e и окончание -y',
        body: [
          'Конечная немая -e отбрасывается перед гласной: make → making, write → writing.',
          'Конечная -y после согласной переходит в -i: study → studied, happy → happiness.'
        ],
        examples: [
          { en: 'write → writing', ru: 'Немая e исчезает перед -ing.' },
          { en: 'play → played', ru: 'После гласной y сохраняется.' }
        ]
      }
    ],
    tip: 'Проверяйте ответ по частям слова: приставка, корень, суффикс, окончание.'
  },
  dialogue: {
    icon: '💬',
    title: 'Речевой этикет и функциональные фразы',
    subtitle: 'Functional language',
    level: 'A1–B2',
    sections: [
      {
        heading: 'Вежливые формы',
        body: [
          'Для просьбы используйте Could you…? или Would you mind…? — они звучат вежливее, чем Can you…?',
          'Для предложения помощи подходят Can I help you? и Would you like…?',
          'Ответ на Would you like…? строится как Yes, please / No, thank you.'
        ],
        examples: [
          { en: 'Could you repeat that, please?', ru: 'Вежливая просьба повторить.' },
          { en: 'Would you like some tea? — Yes, please.', ru: 'Стандартная пара вопроса и ответа.' }
        ]
      },
      {
        heading: 'Поддержание разговора',
        body: [
          'Согласие: I absolutely agree; That’s a good point.',
          'Несогласие: I’m afraid I disagree; I see your point, but…',
          'Уточнение: What exactly do you mean by…?'
        ],
        examples: [
          { en: 'I see your point, but I think there is another way.', ru: 'Мягкое несогласие без конфликта.' }
        ]
      }
    ],
    tip: 'В диалоге важнее уместность реплики, чем её грамматическая сложность.'
  }
}

TYPE_NOTES.default = TYPE_NOTES.choice

// Тематические справки: срабатывают, если в задании явно указана тема
// или в формулировке встречается характерный маркер.
const TOPIC_RULES = [
  {
    id: 'present-perfect',
    test: /\b(present perfect|since|already|just|yet|ever|never)\b/i,
    note: {
      icon: '⏳',
      title: 'Present Perfect',
      subtitle: 'have / has + V3',
      level: 'A2–B1',
      sections: [
        {
          heading: 'Образование',
          body: [
            'Утверждение: have/has + past participle (V3).',
            'Отрицание: have/has + not + V3.',
            'Вопрос: Have/Has + подлежащее + V3?'
          ],
          examples: [
            { en: 'I have already finished my homework.', ru: 'Действие завершено, важен результат сейчас.' },
            { en: 'Has she ever been to Paris?', ru: 'Опыт в жизни до настоящего момента.' }
          ]
        },
        {
          heading: 'Маркеры',
          body: [
            'since — с какого момента, for — на протяжении какого периода.',
            'already — уже, yet — ещё (в вопросах и отрицаниях), just — только что.'
          ],
          examples: [
            { en: 'We have lived here since 2019.', ru: 'since + точка отсчёта.' },
            { en: 'They haven’t arrived yet.', ru: 'yet в конце отрицания.' }
          ]
        }
      ],
      tip: 'Present Perfect не используется с точным указанием прошедшего времени (yesterday, in 2010).'
    }
  },
  {
    id: 'past-simple',
    test: /\b(past simple|yesterday|last (night|week|month|year)|ago|in 19\d{2}|in 20\d{2})\b/i,
    note: {
      icon: '🕰️',
      title: 'Past Simple',
      subtitle: 'V2 / did',
      level: 'A1–A2',
      sections: [
        {
          heading: 'Образование',
          body: [
            'Правильные глаголы получают окончание -ed, неправильные имеют вторую форму (go → went).',
            'Вопрос и отрицание строятся через вспомогательный did + инфинитив без to.'
          ],
          examples: [
            { en: 'She visited her grandmother yesterday.', ru: 'Правильный глагол: visit + ed.' },
            { en: 'Did you see the film last night?', ru: 'После did — инфинитив see, не saw.' }
          ]
        }
      ],
      tip: 'Маркеры yesterday, ago, last week однозначно указывают на Past Simple.'
    }
  },
  {
    id: 'articles',
    test: /\b(article|a\/an|the\b)/i,
    note: {
      icon: '📐',
      title: 'Артикли a / an / the',
      subtitle: 'Articles',
      level: 'A1–B1',
      sections: [
        {
          heading: 'Неопределённый артикль',
          body: [
            'a ставится перед согласным звуком, an — перед гласным звуком.',
            'Используется при первом упоминании исчисляемого существительного в единственном числе.'
          ],
          examples: [
            { en: 'an hour', ru: 'Звук начинается с гласной, хотя буква h.' },
            { en: 'a university', ru: 'Звук /juː/ — согласный.' }
          ]
        },
        {
          heading: 'Определённый артикль',
          body: [
            'the используется при повторном упоминании, при указании на уникальный объект и с превосходной степенью.',
            'С неисчисляемыми и множественными существительными в общем смысле артикль не нужен.'
          ],
          examples: [
            { en: 'I saw a cat. The cat was black.', ru: 'Первое упоминание → a, повторное → the.' },
            { en: 'Water boils at 100 °C.', ru: 'Общее утверждение — без артикля.' }
          ]
        }
      ],
      tip: 'Смотрите на звук, а не на букву: an MBA, a European country.'
    }
  },
  {
    id: 'prepositions',
    test: /\b(preposition|in|on|at)\b/i,
    note: {
      icon: '🧭',
      title: 'Предлоги места и времени',
      subtitle: 'in / on / at',
      level: 'A1–A2',
      sections: [
        {
          heading: 'Время',
          body: [
            'at — точное время и моменты (at 5 o’clock, at night).',
            'on — дни и даты (on Monday, on 5 May).',
            'in — месяцы, годы, части дня (in July, in 2026, in the morning).'
          ],
          examples: [
            { en: 'The lesson starts at 9:00 on Monday in September.', ru: 'Три предлога в одном предложении.' }
          ]
        },
        {
          heading: 'Место',
          body: [
            'at — точка (at the bus stop), on — поверхность (on the table), in — замкнутое пространство (in the room).'
          ],
          examples: [
            { en: 'The book is on the table, the pen is in the bag.', ru: 'Поверхность и контейнер.' }
          ]
        }
      ],
      tip: 'Запоминайте предлог вместе с устойчивым выражением: at home, on time, in the end.'
    }
  }
]

function normalize(text) {
  return String(text ?? '').toLowerCase().replace(/\s+/g, ' ').trim()
}

export function resolveGrammarNote(question, type) {
  const topic = normalize(question?.grammar_topic || question?.grammar || '')
  if (topic) {
    const byId = TOPIC_RULES.find((rule) => rule.id === topic)
    if (byId) return byId.note
  }

  const prompt = normalize(question?.prompt || '')
  if (prompt) {
    const byPrompt = TOPIC_RULES.find((rule) => rule.test.test(prompt))
    if (byPrompt) return byPrompt.note
  }

  return TYPE_NOTES[String(type || '')] || TYPE_NOTES.default
}

export { TYPE_NOTES }
