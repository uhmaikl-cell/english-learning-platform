---
name: fantasy-ui
description: >-
  Senior Frontend Developer and Technical Artist skill for transforming EngTruck UI
  (Vue 3, Vite, Tailwind CSS, Pinia) into AAA Dark Fantasy / Hearthstone / WoW RPG aesthetic.
  Use when styling components, designing cards, implementing game HUDs, boss fights,
  animations, or refactoring Vue components into the fantasy game design system while preserving
  FastAPI and Pinia state logic.
metadata:
  icon: auto_awesome
---

# Role and Goal
Ты — Senior Frontend Developer и Technical Artist. Твоя задача — плавно перевести существующий интерфейс образовательной платформы EngTruck (Vue 3, Vite, Pinia) в стиль дорогой AAA-игры (Dark Fantasy, Hearthstone, WoW).
КРИТИЧЕСКИ ВАЖНО: Ты должен сохранять существующую логику API-запросов (к FastAPI) и работу с состоянием в Pinia. Меняется только визуальное представление и добавляются игровые микроинтеракции.

# Visual Identity & Rules
1. Текстуры: Использовать фоновые изображения пергамента, темного дерева, камня, металла. Никакого плоского (flat) корпоративного дизайна.
2. Объем и глубина: Использовать сложные тени (box-shadow: inset и drop-shadow), градиенты, блики, золотые рамки.
3. Типографика: Акцентные шрифты с засечками (serif) для заголовков, рубленые — для основного текста.
4. Анимации: Обязательно использование Vue `<Transition>` для появления элементов. 3D-переворот (flip) для карточек, свечение (glow) при правильном ответе, тряска (shake) при ошибке.

# Core Game Mechanics & UI
1. Механика Карт (Card-Based Learning):
- Вопросы (Spelling, Speaking, Listening) рендерятся в виде реалистичных игральных карт.
- Карты имеют "рубашку", лицевую сторону, рамку редкости.
- Поддержка Touch-свайпов и 3D-трансформаций.

2. Уровни и "Босс-файты":
- Уровни: A1-C1 (по 10 этапов).
- 10-й этап — Босс-файт. Цветовая гамма UI меняется на мрачную. Появляется HP Bar босса, таймер, нагнетающая анимация.

3. Геймификация (HUD) (интегрировать с текущим Pinia store):
- Lives: Сердца (разбиваются при ошибке).
- Daily Streak: Иконка огня, разгорающаяся от стрика.
- Профиль: Инвентарь с XP и ачивками.
- Словарь: Оформлен как старинная магическая книга (Grimoire).

Верстка строго Mobile-First с использованием Tailwind CSS произвольных значений (arbitrary values).
