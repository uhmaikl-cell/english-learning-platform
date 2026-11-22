<template>
  <header class="navbar">
    <div class="nav-container">
      <div class="nav-left">
        <div class="brand-logo" @click="$emit('go-home')">
          <img src="../assets/logo.svg" alt="EduTrack" class="logo-img" />
        </div>

        <nav class="nav-links">
          <button class="nav-link active" @click="$emit('go-home')">
            🗺️ Карта курсов
          </button>
          <button class="nav-link" @click="$emit('open-dictionary')">
            📖 Словарь ({{ dictionaryCount }})
          </button>
          <button class="nav-link" @click="$emit('open-achievements')">
            🏆 Награды
          </button>
        </nav>
      </div>

      <div class="nav-right">
        <!-- Lives chip -->
        <div
          class="stat-chip chip-lives"
          :class="{ 'pulse-danger': lives <= 1, 'shake-anim': heartShaking }"
          title="Нажмите для мини-игры 'Крестики-нолики'"
          @click="$emit('open-tictactoe')"
        >
          <span class="chip-icon">❤️</span>
          <span class="chip-text">{{ lives }} / 5</span>
          <span v-if="lives < 5" class="chip-plus">+</span>
        </div>

        <!-- XP chip -->
        <div class="stat-chip chip-xp" title="Накопленные очки опыта">
          <span class="chip-icon">⭐</span>
          <span class="chip-text">{{ xp }} XP</span>
        </div>

        <!-- Streak chip -->
        <div class="stat-chip chip-streak" title="Ударный режим активности">
          <span class="chip-icon">🔥</span>
          <span class="chip-text">{{ streakDays }} дн.</span>
        </div>

        <!-- Dark mode toggle -->
        <button class="theme-toggle-btn" @click="$emit('toggle-theme')" :title="isDark ? 'Светлая тема' : 'Темная тема'">
          {{ isDark ? '☀️' : '🌙' }}
        </button>

        <!-- Auth -->
        <div class="user-menu">
          <button v-if="!currentUser" class="btn btn-sm btn-primary" @click="$emit('open-auth')">
            Войти
          </button>
          <div v-else class="user-profile-badge" @click="$emit('open-auth')">
            <span class="user-avatar">{{ currentUser.role === 'teacher' ? '👨‍🏫' : '👨‍🎓' }}</span>
            <div class="user-meta">
              <span class="user-name">{{ currentUser.email ? currentUser.email.split('@')[0] : 'Студент' }}</span>
              <span class="user-role">{{ currentUser.role === 'teacher' ? 'Преподаватель' : 'Студент' }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup>
defineProps({
  lives: { type: Number, default: 5 },
  xp: { type: Number, default: 0 },
  streakDays: { type: Number, default: 0 },
  heartShaking: { type: Boolean, default: false },
  isDark: { type: Boolean, default: false },
  currentUser: { type: Object, default: null },
  dictionaryCount: { type: Number, default: 0 }
})
defineEmits(['go-home', 'open-dictionary', 'open-achievements', 'open-tictactoe', 'toggle-theme', 'open-auth'])
</script>

<style scoped>
.navbar {
  position: sticky;
  top: 0;
  z-index: 100;
  background: var(--bg-navbar);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border-color);
  box-shadow: var(--shadow-sm);
  transition: background 0.25s, border-color 0.25s;
}
.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 12px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.nav-left { display: flex; align-items: center; gap: 28px; }
.brand-logo { cursor: pointer; }
.logo-img { height: 36px; display: block; }
.nav-links { display: flex; gap: 8px; }
.nav-link {
  background: none;
  border: none;
  color: var(--text-muted);
  font-weight: 600;
  font-size: 14px;
  padding: 8px 14px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all 0.2s;
}
.nav-link:hover, .nav-link.active {
  color: var(--primary);
  background: rgba(79, 70, 229, 0.08);
}
.nav-right { display: flex; align-items: center; gap: 12px; }
.stat-chip {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 700;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  cursor: pointer;
  user-select: none;
  transition: transform 0.15s, box-shadow 0.15s;
}
.stat-chip:hover { transform: translateY(-2px); box-shadow: var(--shadow-sm); }
.chip-lives { color: #ef4444; border-color: rgba(239,68,68,0.25); background: rgba(239,68,68,0.06); }
.chip-plus {
  background: #ef4444; color: #fff; border-radius: 50%;
  width: 16px; height: 16px; display: inline-flex; align-items: center;
  justify-content: center; font-size: 11px; margin-left: 2px;
}
.chip-xp { color: #f59e0b; border-color: rgba(245,158,11,0.25); background: rgba(245,158,11,0.06); }
.chip-streak { color: #f97316; border-color: rgba(249,115,22,0.25); background: rgba(249,115,22,0.06); }
.theme-toggle-btn {
  background: var(--bg-card); border: 1px solid var(--border-color);
  width: 36px; height: 36px; border-radius: 50%; cursor: pointer;
  font-size: 16px; display: flex; align-items: center; justify-content: center;
  transition: transform 0.2s;
}
.theme-toggle-btn:hover { transform: rotate(20deg); }
.user-profile-badge {
  display: flex; align-items: center; gap: 8px; padding: 4px 12px;
  border-radius: 999px; background: var(--bg-card);
  border: 1px solid var(--border-color); cursor: pointer;
}
.user-avatar { font-size: 20px; }
.user-meta { display: flex; flex-direction: column; }
.user-name { font-size: 12px; font-weight: 700; line-height: 1.2; }
.user-role { font-size: 10px; color: var(--text-muted); }

/* Animations */
@keyframes pulse-ring {
  0%, 100% { box-shadow: 0 0 0 0 rgba(239,68,68,0.4); }
  50% { box-shadow: 0 0 0 8px rgba(239,68,68,0); }
}
.pulse-danger { animation: pulse-ring 1.5s infinite; }
@keyframes shake {
  0%,100% { transform: translateX(0); }
  20%,60% { transform: translateX(-6px); }
  40%,80% { transform: translateX(6px); }
}
.shake-anim { animation: shake 0.5s; }
</style>
