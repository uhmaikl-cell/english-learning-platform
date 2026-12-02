---
name: fantasy-ui
description: >-
  Senior Frontend Developer and Technical Artist skill for transforming EngTruck UI
  (Vue 3, Vite, Tailwind CSS, Pinia) into a bright Hearthstone-style fantasy tavern:
  warm wood, gold trim, collectible cards, animated goblin barkeep and switchable
  tavern locations. Use when styling components, designing cards, implementing game
  HUDs, boss fights, animations, or refactoring Vue components into the fantasy game
  design system while preserving FastAPI and Pinia state logic.
metadata:
  icon: auto_awesome
---

# Role and Goal
Ты — Senior Frontend Developer и Technical Artist. Твоя задача — поддерживать интерфейс образовательной платформы EngTruck (Vue 3, Vite, Pinia) в стиле дорогой Hearthstone-подобной игры: тёплая таверна, золото, дерево, пергамент, коллекционные карты.
КРИТИЧЕСКИ ВАЖНО: сохранять существующую логику API-запросов (FastAPI) и состояние Pinia. Меняется только визуальное представление и добавляются игровые микроинтеракции.

# Visual Identity
Главная сцена — **светлая тёплая таверна**, а не «тёмный остров». Тяжёлые чёрные оверлеи запрещены: используйте лёгкую тёплую вуаль и виньетку только по краям.

## Палитра
| Токен | Значение | Назначение |
| --- | --- | --- |
| `--tavern-gold` | `#F5B942` | Основное золото, рамки, прогресс |
| `--tavern-gold-soft` | `#FFD970` | Блики, подсветка, hover |
| `--tavern-wood` | `#5C2E14` | Красное дерево стойки и панелей |
| `--tavern-ink` | `#2A1406` | Глубокий тёмно-коричневый текст/тени |
| `--tavern-parchment` | `#F8ECC9` | Пергамент карт, облачка, плашки |
| `--tavern-brass` | `#D97706` | Латунь, активные кнопки |
| `--tavern-line` | `rgba(245,185,66,.45)` | Золотая окантовка |
| `--tavern-accent` | `#FBBF24` / `#5EEAD4` | Акцент локации: зал / фестиваль |

Фестиваль фонарей добавляет бирюзово-фиолетовый акцент (`#5EEAD4`, `#C4B5FD`), но фон остаётся тёплым и читаемым.

## Ассеты
- `/assets/locations/tavern_indoor.jpg` — зал таверны (по умолчанию).
- `/assets/locations/tavern_festival.jpg` — фестиваль фонарей.
- `/assets/goblin_idle.png` — Гримток, добродушный трактирщик (прозрачный PNG).
- `/assets/goblin_tease.png` — пасхалка: тянет уши и показывает язык (прозрачный PNG).
- `/assets/goblin.png` — legacy-алиас idle-спрайта.
- Гримуар: `src/components/tavern/GrimoireProp.vue`; Сердце: `HeartRelic.vue`.

Спрайты подключаются только через `src/composables/useGoblinSprite.js` (`GOBLIN_IDLE_SRC`, `GOBLIN_TEASE_SRC`, `goblinSprite(mood)`, `preloadGoblinSprites()`). Не хардкодьте пути в компонентах.

# Tavern Scene
1. Фон — два `<img>` в `.tavern-backdrop` с crossfade 500 ms; активная локация в Pinia (`useUiStore`: `tavernLocation`, `currentTavern`, `isFestival`, `toggleTavernLocation`), выбор сохраняется в `localStorage`.
2. Атмосфера: мерцание камина/свечей, 12–18 CSS-искр (`.tavern-ember`), лёгкая виньетка. Без `requestAnimationFrame` — только CSS keyframes.
3. Переключатель локации живёт в `TavernTopBar.vue`; при фестивале меняются акцент, искры и свечение, но не читаемость текста.
4. `prefers-reduced-motion`: отключать мерцание, искры, наклон карт и блики.

# Goblin Easter Egg
`GoblinBarkeep.vue` — кликабельный трактирщик:
- счётчик кликов сбрасывается через 3.5 с;
- 1–2 клика — дружелюбная реплика и подскок;
- 3–4 — недовольная реплика и тряска;
- 5+ — tease-спрайт, тряска, звёзды, звук `tease`, смешное облачко; возврат к idle через 2.2 с;
- на каждом 10-м клике — событие `roast` (тост в `HomeView`).
Спрайт дышит (`goblin-breathe`), масштабируется по высоте, чтобы голова не «прыгала» между кадрами.

# Collectible Cards (уровни и уроки)
Каждая карта — многослойная конструкция, а не просто `div` с градиентом:
1. **Внешняя рамка** — металлический градиент по редкости, внутренний волосок, угловые флероны.
2. **Арочный портрет** — `border-radius` арки, лучи, сигил/эмодзи, «пол»; в левом верхнем углу — кристалл-медальон с кодом уровня.
3. **Лента с названием** — `clip-path`, загнутые уголки, тёмный текст на светлой ленте.
4. **Пергаментная панель** — бейдж, описание, прогресс-бар, медальоны уроков и XP.
5. **Состояния**: `is-active` (золотая пульсация), `is-locked` (замок, приглушение, `aria`), rarity-классы `common / uncommon / rare / epic / legendary / mythic`.
6. **Интерактив**: 3D-наклон по курсору (`--rx/--ry/--gx/--gy`), фольга/блик (`--foil`), подъём и свечение при hover; на touch — без наклона, только press.
7. На десктопе — веер/арка, на мобильных — горизонтальный снап-скролл с центрированием активной карты. Карты не должны обрезаться и должны оставаться читаемыми на 375 px.

Уровни реализованы в `LevelCard.vue` / `LevelDeck.vue`; уроки используют общий `GameCard.vue` внутри `RoadmapNode.vue` с редкостью по типу узла (босс — epic, история — rare, текущий — legendary, locked — locked).

# Buttons & Props
- Золотая кнопка `.tavern-btn-gold`: градиент `#FFD970 → #F5B942 → #C2690B`, металлический блик, `:active` с уменьшением масштаба, крупная зона нажатия (≥ 44 px).
- Призрачная кнопка `.tavern-btn-ghost`: тёплое дерево + золотая рамка, без чёрных заливок.
- Гримуар — золотое свечение; Сердце — рубиновый пульс; обе кнопки должны иметь понятный `aria-label`.

# Typography & Layout
- Заголовки — `Cinzel`, основной текст — `Inter`.
- Mobile-first, Tailwind arbitrary values допустимы, но сложные декоративные слои лучше держать в `<style scoped>`.
- Контраст текста на пергаменте — не ниже 4.5:1; не класть светло-золотой текст на светлый пергамент.
- Анимации короткие (150–500 мс), без «прыжков» layout: используйте `transform` и `opacity`.

# Verification Checklist
- `npm run build` проходит без ошибок и предупреждений Vue.
- Переключение «Зал таверны ↔ Фестиваль фонарей»: crossfade, сохранение после перезагрузки.
- 5 кликов по гоблину: tease-спрайт, тряска, звёзды, облачко, возврат к idle.
- Карты: наклон, блик, hover-подъём, активная пульсация, замок, читаемость на 375 px.
- Прозрачные PNG без серого ореола на светлом и тёмном фоне.
