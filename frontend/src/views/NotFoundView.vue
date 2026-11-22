<template>
  <div class="min-h-[70vh] flex flex-col items-center justify-center p-6 text-center">
    <div class="w-24 h-24 rounded-3xl bg-amber-950/40 border border-amber-600/40 flex items-center justify-center text-5xl mb-4 shadow-xl">
      🧭
    </div>
    <h1 class="text-3xl sm:text-4xl font-serif font-black text-amber-500 mb-2">
      404 — Затерянный тракт
    </h1>
    <p class="text-sm sm:text-base text-[var(--text-muted)] max-w-md mb-6">
      Вы забрели в неизведанные дебри. В этой части королевства уроков и испытаний пока не обнаружено.
    </p>
    <router-link
      to="/"
      class="py-2.5 px-6 rounded-xl font-bold text-amber-950 bg-gradient-to-r from-amber-400 to-amber-500 hover:from-amber-300 hover:to-amber-400 shadow-lg transition active:scale-95"
    >
      Вернуться на Карту Курсов
    </router-link>
  </div>
</template>
