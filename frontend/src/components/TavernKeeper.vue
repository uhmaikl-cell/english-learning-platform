<template>
  <div class="tavern-keeper-wrap">
    <!-- Hanging Iron & Glass Lantern with warm swinging light cone -->
    <div class="tavern-lantern-rig">
      <div class="lantern-chain"></div>
      <div class="lantern-housing">
        <div class="lantern-flame"></div>
      </div>
      <div class="table-candlelight-glow"></div>
    </div>

    <!-- The Innkeeper & Counter Scene sitting at the table seam -->
    <div class="barkeep-stage">
      <!-- Realistic Goblin Barkeep Visual Anchor (Prominent, Grand & Alive) -->
      <div class="barkeep-character-box">
        <!-- Goblin Character Container with Breathing Animation & Lowered Position -->
        <div class="goblin-figure-rig">
          <img
            :src="goblinImg || '/goblin.png'"
            alt="Гоблин-трактирщик Гримток"
            class="goblin-barkeep-img"
          />
        </div>

        <!-- Decorative Tabletop Props (Bottles, Potions, Tankards on Left & Right) -->
        <div class="counter-props-cluster props-left">
          <img
            src="/assets/bottle.png"
            alt="Старинная бутыль эля"
            class="table-prop prop-bottle"
          />
          <img
            src="/assets/potion.png"
            alt="Светящееся зелье"
            class="table-prop prop-potion potion-glow-amber"
          />
        </div>

        <div class="counter-props-cluster props-right">
          <img
            src="/assets/tankard.png"
            alt="Деревянная кружка эля"
            class="table-prop prop-tankard"
          />
          <img
            src="/assets/potion_blue.png"
            alt="Алхимическая колба маны"
            class="table-prop prop-potion potion-glow-blue"
          />
        </div>

        <!-- The Heavy Wooden Table Bar Counter at the boundary -->
        <div class="counter-overlay">
          <div class="counter-wood-plank">
            <!-- Brass Rivets -->
            <div class="counter-rivet rivet-left"></div>
            <div class="counter-rivet rivet-right"></div>

            <!-- Claw scratches on old oak wood -->
            <div class="scratch scratch-1"></div>
            <div class="scratch scratch-2"></div>

            <!-- Left prop: Gold coin pile -->
            <div class="counter-coin-pile" title="Золотые монеты за карточные победы">
              <span class="coin-item">🪙</span>
              <span class="coin-item c2">🪙</span>
              <span class="coin-item c3">🪙</span>
            </div>

            <!-- Center prop: Brass Nameplate on the Bar Counter -->
            <div class="barkeep-brass-plaque">
              <span class="plaque-sigil">⚔</span>
              <span class="tag-title">ГРИМТОК</span>
              <span class="tag-divider">•</span>
              <span class="tag-sub">КРУПЬЕ «РЖАВОЙ РУНЫ»</span>
              <span class="plaque-sigil">⚔</span>
            </div>

            <!-- Right props: Mug of ale & Mini Tarot Deck -->
            <div class="counter-right-props">
              <div class="counter-card-deck" title="Колода Таро наготове">
                <div class="deck-layer l1"></div>
                <div class="deck-layer l2"></div>
                <div class="deck-top-card">🎴</div>
              </div>
              <div class="counter-mug" title="Кружка гномьего эля">
                🍺
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import goblinImg from '../assets/goblin.png'
</script>

<style scoped>
.tavern-keeper-wrap {
  width: 100%;
  height: 100%;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  pointer-events: none;
  z-index: 10;
}

/* ═══ TAVERN LANTERN RIG ═══ */
.tavern-lantern-rig {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  z-index: 30;
}

.lantern-chain {
  width: 3px;
  height: 24px;
  background: repeating-linear-gradient(180deg, #524738 0px, #261f16 4px, #524738 8px);
  box-shadow: 0 0 4px rgba(0, 0, 0, 0.9);
}

.lantern-housing {
  position: relative;
  width: 44px;
  height: 32px;
  background: linear-gradient(180deg, #1f1409 0%, #0d0804 100%);
  border: 2px solid #78350f;
  border-bottom: 3px solid #f59e0b;
  border-radius: 6px 6px 12px 12px;
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.9), 0 0 25px rgba(245, 158, 11, 0.55);
  display: flex;
  align-items: center;
  justify-content: center;
  animation: lantern-swing 6s ease-in-out infinite alternate;
  transform-origin: top center;
}

.lantern-flame {
  width: 13px;
  height: 17px;
  background: radial-gradient(circle at 50% 60%, #fff 0%, #fef08a 30%, #f59e0b 70%, transparent 100%);
  border-radius: 50% 50% 30% 30%;
  filter: drop-shadow(0 0 10px #f59e0b);
  animation: flame-flicker 0.25s infinite alternate ease-in-out;
}

@keyframes flame-flicker {
  0% { transform: scale(0.92) translate(1px, 0); opacity: 0.9; }
  100% { transform: scale(1.08) translate(-1px, -1px); opacity: 1; }
}

@keyframes lantern-swing {
  0% { transform: rotate(-3deg); }
  100% { transform: rotate(3deg); }
}

.table-candlelight-glow {
  position: absolute;
  top: 28px;
  left: 50%;
  transform: translateX(-50%);
  width: 800px;
  height: 360px;
  background: radial-gradient(ellipse at 50% 10%, rgba(245, 158, 11, 0.18) 0%, rgba(180, 83, 9, 0.06) 40%, rgba(5, 3, 8, 0) 70%);
  pointer-events: none;
  z-index: 2;
}

/* ═══ BARKEEP STAGE ═══ */
.barkeep-stage {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  z-index: 15;
  pointer-events: auto;
}

/* ═══ CHARACTER BOX & LOWERED GOBLIN RIG ═══ */
.barkeep-character-box {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.goblin-figure-rig {
  position: relative;
  display: flex;
  justify-content: center;
  align-items: flex-end;
  height: 185px; /* Clean lowered height: clear of top lantern! */
  overflow: visible;
  margin-bottom: -10px;
  z-index: 5;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}

/* 
  Realistic goblin barkeep behind the counter:
  - Positioned so head & ears are comfortably below the lantern flame
  - Transparent PNG standing directly over tavern background
  - Conceals legs behind the heavy counter
  - Alive idle breathing animation modifying scaleY and translateY
*/
.goblin-barkeep-img {
  height: 245px;
  width: auto;
  max-width: 330px;
  object-fit: contain;
  object-position: top center;
  transform: translateY(16px); /* Lowers goblin strictly behind the table counter */
  animation: goblin-breathe 3.6s ease-in-out infinite;
  transform-origin: bottom center;
  user-select: none;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}

@keyframes goblin-breathe {
  0%, 100% {
    transform: translateY(16px) scale(1);
  }
  50% {
    transform: translateY(12px) scale(1.03);
  }
}

/* ═══ DECORATIVE TABLETOP PROPS (BOTTLES & POTIONS) ═══ */
.counter-props-cluster {
  position: absolute;
  bottom: 6px;
  display: flex;
  align-items: flex-end;
  gap: 12px;
  z-index: 22;
  pointer-events: none;
}
.counter-props-cluster.props-left {
  left: -85px;
}
.counter-props-cluster.props-right {
  right: -85px;
}

.table-prop {
  object-fit: contain;
  filter: drop-shadow(0 8px 14px rgba(0, 0, 0, 0.85));
  transition: transform 0.2s ease;
  user-select: none;
}
.prop-bottle {
  height: 72px;
  width: auto;
}
.prop-potion {
  height: 52px;
  width: auto;
}
.prop-tankard {
  height: 58px;
  width: auto;
}

.potion-glow-amber {
  filter: drop-shadow(0 6px 14px rgba(245, 158, 11, 0.55)) drop-shadow(0 2px 4px rgba(0,0,0,0.8));
  animation: prop-amber-pulse 3s infinite alternate ease-in-out;
}
.potion-glow-blue {
  filter: drop-shadow(0 6px 14px rgba(59, 130, 246, 0.55)) drop-shadow(0 2px 4px rgba(0,0,0,0.8));
  animation: prop-blue-pulse 3s infinite alternate ease-in-out;
}

@keyframes prop-amber-pulse {
  from { filter: drop-shadow(0 4px 10px rgba(245, 158, 11, 0.4)); }
  to { filter: drop-shadow(0 8px 18px rgba(251, 191, 36, 0.75)); }
}
@keyframes prop-blue-pulse {
  from { filter: drop-shadow(0 4px 10px rgba(59, 130, 246, 0.4)); }
  to { filter: drop-shadow(0 8px 18px rgba(96, 165, 250, 0.75)); }
}

/* ═══ COUNTER OVERLAY (HEAVY WOOD BAR LEDGE AT SEAM) ═══ */
.counter-overlay {
  width: 490px;
  position: relative;
  z-index: 20;
}

.counter-wood-plank {
  height: 30px;
  background:
    linear-gradient(180deg, #421d05 0%, #291203 55%, #150901 100%),
    repeating-linear-gradient(90deg, transparent 0px, transparent 32px, rgba(0,0,0,0.25) 33px);
  border: 2px solid #78350f;
  border-bottom: 3.5px solid #140702;
  border-radius: 8px 8px 4px 4px;
  box-shadow:
    0 10px 24px rgba(0, 0, 0, 0.95),
    inset 0 2px 2px rgba(254, 240, 138, 0.22),
    inset 0 -2px 6px rgba(0, 0, 0, 0.9);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  position: relative;
}

/* Metal Studs/Rivets on Bar Edge */
.counter-rivet {
  position: absolute;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #fef08a 0%, #b45309 60%, #451a03 100%);
  box-shadow: 0 1px 2px #000;
}
.rivet-left { left: 10px; }
.rivet-right { right: 10px; }

/* Scratches */
.scratch {
  position: absolute;
  height: 1.5px;
  background: rgba(0, 0, 0, 0.7);
  border-bottom: 1px solid rgba(245, 158, 11, 0.2);
}
.scratch-1 { width: 40px; top: 7px; left: 60px; transform: rotate(-3deg); }
.scratch-2 { width: 32px; top: 18px; right: 90px; transform: rotate(2deg); }

/* Left prop: Gold coin pile */
.counter-coin-pile {
  display: flex;
  align-items: center;
  font-size: 13px;
  position: relative;
  z-index: 2;
}
.coin-item { filter: drop-shadow(0 2px 4px rgba(0,0,0,0.9)); }
.coin-item.c2 { margin-left: -6px; transform: translateY(-2px); }
.coin-item.c3 { margin-left: -5px; transform: translateY(1px); }

/* Center Brass Plaque */
.barkeep-brass-plaque {
  display: flex;
  align-items: center;
  gap: 6px;
  background:
    linear-gradient(180deg, #2b1709 0%, #170b03 100%);
  border: 1px solid #92400e;
  border-radius: 999px;
  padding: 2px 14px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.8), inset 0 1px 1px rgba(254, 240, 138, 0.3);
}
.plaque-sigil {
  font-size: 10px;
  color: #f59e0b;
}
.tag-title {
  font-family: 'Cinzel', serif;
  font-size: 10.5px;
  font-weight: 900;
  color: #fbbf24;
  letter-spacing: 1.5px;
}
.tag-divider {
  font-size: 9px;
  color: #78350f;
}
.tag-sub {
  font-family: 'Cinzel', serif;
  font-size: 8.5px;
  font-weight: 700;
  color: #d6d3d1;
  letter-spacing: 0.8px;
}

/* Right props */
.counter-right-props {
  display: flex;
  align-items: center;
  gap: 10px;
  position: relative;
  z-index: 2;
}

.counter-card-deck {
  position: relative;
  width: 24px;
  height: 18px;
}
.deck-layer {
  position: absolute;
  inset: 0;
  background: #1c100a;
  border: 1px solid #78350f;
  border-radius: 3px;
}
.deck-layer.l1 { transform: translate(-2px, -2px); }
.deck-layer.l2 { transform: translate(-1px, -1px); }
.deck-top-card {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, #78350f, #3b1907);
  border: 1px solid #d97706;
  border-radius: 3px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.85);
}

.counter-mug {
  font-size: 15px;
  filter: drop-shadow(0 2px 6px rgba(0,0,0,0.9));
}
</style>
