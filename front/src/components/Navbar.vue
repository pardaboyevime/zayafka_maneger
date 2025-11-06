<template>
  <nav class="navbar">
    <ul class="navbar-links">
      <li>
        <router-link to="/" exact-active-class="active">
          <i class="fas fa-home"></i>
          <span>Asosiy</span>
        </router-link>
      </li>
      <li>
        <router-link to="/about" exact-active-class="active">
          <i class="fas fa-bullhorn"></i> 
          <span>Kanallar</span>
        </router-link>
      </li>
      <li>
        <router-link to="/services" exact-active-class="active">
          <i class="fas fa-user"></i>
          <span>Profil</span>
        </router-link>
      </li>
      <li>
        <router-link to="/contact" exact-active-class="active">
          <i class="fas fa-headset"></i>
          <span>Yordam</span>
        </router-link>
      </li>
    </ul>
  </nav>
</template>

<script setup>
// Hech qanday JS kerak emas – faqat CSS class ishlatamiz
</script>

<style scoped>
/* ──────────────────────
   LIGHT MODE (default)
   ────────────────────── */
.navbar {
  --bg: linear-gradient(135deg, #6ee7b7 0%, #3b82f6 100%);
  --glass: rgba(255, 255, 255, 0.15);
  --border: rgba(255, 255, 255, 0.2);
  --text: #1f2937;
  --hover: rgba(255, 255, 255, 0.25);
  --active-1: #ff6b6b;
  --active-2: #f9844a;
  --active-3: #5ecfb1;
  --active-4: #a78bfa;
}

/* ──────────────────────
   DARK MODE – html class orqali
   ────────────────────── */
html.dark-mode .navbar {
  --bg: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  --glass: rgba(30, 41, 59, 0.45);
  --border: #475569;
  --text: #e2e8f0;
  --hover: rgba(255, 255, 255, 0.15);
  --active-1: #ff6b6b;
  --active-2: #f9844a;
  --active-3: #5ecfb1;
  --active-4: #a78bfa;
}

/* ──────────────────────
   Layout
   ────────────────────── */
.navbar {
  position: fixed;
  bottom: 0;
  left: 0;
  width: 100%;
  background: var(--bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-top: 1px solid var(--border);
  box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.15);
  padding: 0.75rem 0;
  z-index: 999;
  font-family: 'Segoe UI', system-ui, sans-serif;
}

/* ──────────────────────
   Links
   ────────────────────── */
.navbar-links {
  display: flex;
  justify-content: space-around;
  align-items: center;
  list-style: none;
  margin: 0 auto;
  padding: 0;
  max-width: 480px;
}

.navbar-links a {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  color: var(--text);
  text-decoration: none;
  font-weight: 600;
  font-size: 0.8rem;
  padding: 0.75rem 1rem;
  border-radius: 16px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  min-width: 64px;
  text-align: center;
}

.navbar-links a i {
  font-size: 1.35rem;
  transition: transform 0.3s ease;
}

.navbar-links a span {
  font-size: 0.75rem;
  letter-spacing: 0.3px;
}

/* Hover */
.navbar-links a:hover {
  background: var(--hover);
  color: #fff;
  transform: translateY(-3px);
}
.navbar-links a:hover i { transform: scale(1.2); }

/* Active States */
.navbar-links li:nth-child(1) a.active { background: var(--active-1); color: #fff; }
.navbar-links li:nth-child(2) a.active { background: var(--active-2); color: #fff; }
.navbar-links li:nth-child(3) a.active { background: var(--active-3); color: #fff; }
.navbar-links li:nth-child(4) a.active { background: var(--active-4); color: #fff; }

.active {
  font-weight: 700;
  box-shadow: 0 6px 16px rgba(0,0,0,.25);
  transform: translateY(-2px);
}
.active i { transform: scale(1.25); }

/* Ripple */
.navbar-links a::after {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(circle, rgba(255,255,255,.4) 10%, transparent 10%);
  background-size: 1000% 1000%;
  opacity: 0;
  pointer-events: none;
}
.navbar-links a:active::after {
  opacity: 1;
  animation: ripple .6s ease-out;
}
@keyframes ripple { to { transform: scale(4); opacity: 0; } }

/* Responsive */
@media (max-width: 480px) {
  .navbar-links a { padding: .6rem .8rem; gap: 4px; }
  .navbar-links a i { font-size: 1.2rem; }
  .navbar-links a span { font-size: .7rem; }
  .navbar { padding: .5rem 0; }
}
@media (min-width: 640px) {
  .navbar-links { max-width: 600px; }
  .navbar-links a { flex-direction: row; gap: 10px; font-size: .9rem; padding: .8rem 1.4rem; }
  .navbar-links a i { font-size: 1.3rem; }
  .navbar-links a span { font-size: .85rem; }
}
</style>