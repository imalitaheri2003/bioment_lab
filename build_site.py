#!/usr/bin/env python3
"""
BioMent Static Site & SEO Generator — Dark Comic Halftone Edition
Reads:  site_config.json, archive/posts.json
Writes: dist/index.html, dist/posts/<slug>.html, dist/manifest.json, dist/sitemap.xml, dist/robots.txt
"""
import base64
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "site_config.json"
ARCHIVE_PATH = ROOT / "archive" / "posts.json"
DIST_DIR = ROOT / "dist"
POSTS_DIR = DIST_DIR / "posts"

SOCIAL_ICONS = {
    "Telegram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.5 4.5L2.5 11.8l6.8 2.4 2.6 6.8 3.6-4.1 4.6 3.3 1.4-15.7z"/><path d="M9.3 14.2l8.2-6.7"/></svg>',
    "Instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1.2" fill="currentColor" stroke="none"/></svg>',
    "YouTube": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="5.5" width="19" height="13" rx="4"/><polygon points="10,9 15.5,12 10,15" fill="currentColor" stroke="none"/></svg>',
    "X": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4l16 16M20 4L4 20"/></svg>',
    "LinkedIn": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 11v5M8 8v.01M12 16v-5M16 16v-3a2 2 0 0 0-4 0"/></svg>',
}


def slugify(post_id: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(post_id)).strip("-").lower()
    return s or "post"


def load_json(path: Path, default):
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def resolve_logo_data_uri() -> str:
    """Embeds assets/logo_transparent.png or logo file if present, otherwise returns fallback SVG."""
    for candidate in (
        ROOT / "assets" / "logo_transparent.png",
        ROOT / "assets" / "logo.png",
        ROOT / "assets" / "logo.jpg",
    ):
        if candidate.exists():
            mime = "image/png" if candidate.suffix.lower() == ".png" else "image/jpeg"
            b64 = base64.b64encode(candidate.read_bytes()).decode("ascii")
            return f"data:{mime};base64,{b64}"
    return ""


BASE_CSS = """
:root {
  --bg: #0b0d0b;
  --paper-card: #121512;
  --paper-elevated: #171b16;
  --ink: #050605;
  --cream: #f4efe1;
  --lime: #b8f332;
  --lime-deep: #729e18;
  --text: #f4efe1;
  --text-muted: #b7b3a6;
  --text-dim: #7b7f74;
  --border-w: 2px;
  --max-w: 940px;
}

* { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; overflow-x: hidden; max-width: 100%; }
body {
  background-color: var(--bg);
  color: var(--text);
  font-family: 'Vazirmatn', system-ui, -apple-system, sans-serif;
  line-height: 1.78;
  -webkit-font-smoothing: antialiased;
  overflow-x: hidden;
  min-height: 100vh;
}
a { color: inherit; text-decoration: none; }

/* بوم زنده عناصر زیستی کمیکی */
#cellCanvas {
  position: fixed;
  inset: 0;
  width: 100%;
  height: 100vh;
  pointer-events: none;
  z-index: 0;
}

/* بافت کاغذ مشکی مات + هاله نقطه‌ای رادیال هافتون */
.lab-grid-overlay {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 1;
  background-image:
    radial-gradient(circle, rgba(184, 243, 50, 0.14) 1.3px, transparent 1.5px),
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='180' height='180' filter='url(%23n)' opacity='0.06'/%3E%3C/svg%3E");
  background-size: 10px 10px, 180px 180px;
  -webkit-mask-image: radial-gradient(ellipse 68% 54% at 50% 24%, #000 0%, rgba(0, 0, 0, 0.45) 48%, rgba(0, 0, 0, 0.18) 100%);
  mask-image: radial-gradient(ellipse 68% 54% at 50% 24%, #000 0%, rgba(0, 0, 0, 0.45) 48%, rgba(0, 0, 0, 0.18) 100%);
}

.paper-grain-base {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 1;
  opacity: 0.42;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='g'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='220' height='220' filter='url(%23g)' opacity='0.09'/%3E%3C/svg%3E");
  background-size: 220px 220px;
}

.container {
  position: relative;
  z-index: 2;
  max-width: var(--max-w);
  margin: 0 auto;
  padding: 0 24px;
}

/* نوار بالا با خط مرکبی ضخیم و سایه آفست سبز */
.navbar {
  position: sticky;
  top: 0;
  z-index: 50;
  background: var(--bg);
  border-bottom: 2.5px solid var(--cream);
  box-shadow: 0 3px 0 var(--lime);
}
.navbar-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 62px;
  gap: 16px;
}
.nav-links {
  display: flex;
  align-items: center;
  gap: 18px;
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--text-muted);
}
.nav-links a {
  padding: 4px 10px;
  border-radius: 999px;
  border: 1.5px solid transparent;
  transition: all 0.16s ease;
}
.nav-links a:hover {
  color: var(--ink);
  background: var(--lime);
  border-color: var(--ink);
  box-shadow: 2px 2px 0 var(--cream);
  transform: translate(-1px, -1px);
}

.social-cluster {
  display: flex;
  align-items: center;
  gap: 10px;
}
.handle-badge {
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--ink);
  background: var(--cream);
  border: 2px solid var(--ink);
  box-shadow: 2px 2px 0 var(--lime);
  padding: 2px 10px;
  border-radius: 999px;
  direction: ltr;
}
.social-icons { display: flex; align-items: center; gap: 7px; }
.social-btn {
  width: 32px;
  height: 32px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 999px;
  background: var(--paper-card);
  color: var(--cream);
  border: 2px solid var(--cream);
  box-shadow: 2px 2px 0 var(--ink);
  transition: all 0.16s ease;
}
.social-btn svg { width: 14px; height: 14px; }
.social-btn:hover {
  color: var(--ink);
  background: var(--lime);
  border-color: var(--ink);
  box-shadow: 3px 3px 0 var(--cream);
  transform: translate(-1px, -1px);
}

/* هدر مرکزی با حال‌وهوای پنل اصلی کمیک */
.hero {
  position: relative;
  padding: 68px 0 74px;
  border-bottom: 2.5px dashed rgba(244, 239, 225, 0.22);
}
.hero-hud-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--text-dim);
  margin-bottom: 30px;
  direction: ltr;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}
.hud-tag {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 3px 10px;
  border: 1.5px solid rgba(244, 239, 225, 0.22);
  background: rgba(18, 21, 18, 0.85);
  border-radius: 999px;
  color: var(--cream);
}
.hud-tag::before {
  content: '';
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--lime);
  border: 1px solid var(--ink);
}

.hero-center {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 14px;
}
.logo-orbit {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  background: transparent;
  border: none;
  box-shadow: none;
  transition: transform 0.22s ease;
}
.logo-orbit:hover {
  transform: translate(-2px, -2px);
}
.bioment-transparent-img {
  display: block;
  width: 184px;
  height: auto;
  animation: breatheCell 6s ease-in-out infinite;
}
@keyframes breatheCell {
  0%, 100% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-3px) scale(1.018); }
}

.hero-wordmark {
  font-size: clamp(2.2rem, 4.8vw, 3.1rem);
  font-weight: 900;
  letter-spacing: -0.02em;
  line-height: 1.15;
  color: var(--cream);
  text-shadow: 3px 3px 0 var(--ink), 5px 5px 0 var(--lime);
}
.hero-wordmark .ment {
  color: var(--lime);
  text-shadow: 3px 3px 0 var(--ink), 5px 5px 0 var(--cream);
}
.hero-brand-fa {
  font-size: 1rem;
  font-weight: 500;
  color: var(--text-muted);
  max-width: 560px;
}

/* بخش یکپارچه «زیر میکروسکوپ» با پنل‌های کمیکی */
.feed-section {
  padding: 54px 0 88px;
}
.toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding-bottom: 24px;
}
.section-heading {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-size: 1.1rem;
  font-weight: 800;
  color: var(--cream);
}
.live-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--lime);
  border: 2px solid var(--ink);
  box-shadow: 2px 2px 0 var(--cream);
  animation: pulseDot 2.4s ease-in-out infinite;
}
@keyframes pulseDot {
  0%, 100% { transform: scale(0.92); }
  50% { transform: scale(1.15); }
}
.section-count {
  font-size: 0.78rem;
  font-weight: 800;
  color: var(--ink);
  background: var(--lime);
  border: 2px solid var(--ink);
  box-shadow: 2px 2px 0 var(--cream);
  padding: 1px 10px;
  border-radius: 999px;
}

.search-box { position: relative; flex: 1 1 240px; max-width: 300px; }
.search-box input {
  width: 100%;
  background: var(--paper-card);
  border: 2px solid var(--cream);
  box-shadow: 3px 3px 0 var(--ink);
  color: var(--cream);
  font-family: inherit;
  font-size: 0.85rem;
  font-weight: 500;
  padding: 9px 16px;
  border-radius: 999px;
  outline: none;
  transition: all 0.16s ease;
}
.search-box input:focus {
  border-color: var(--lime);
  box-shadow: 3px 3px 0 var(--lime);
  transform: translate(-1px, -1px);
}
.search-box input::placeholder { color: var(--text-dim); }

.post-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.post-row {
  display: grid;
  grid-template-columns: 58px 1fr auto;
  align-items: center;
  gap: 18px;
  padding: 20px 22px;
  background: var(--paper-card);
  border: var(--border-w) solid var(--cream);
  border-radius: 14px;
  box-shadow: 4px 4px 0 var(--ink);
  transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease, background 0.16s ease;
}
.post-row:hover {
  background: var(--paper-elevated);
  border-color: var(--lime);
  box-shadow: 5px 5px 0 var(--lime);
  transform: translate(-2px, -2px);
}
.row-index {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.88rem;
  font-weight: 800;
  color: var(--ink);
  background: var(--cream);
  border: 2px solid var(--ink);
  box-shadow: 2px 2px 0 var(--lime);
  border-radius: 10px;
  padding: 6px 0;
  direction: ltr;
  text-align: center;
  transition: all 0.16s ease;
}
.post-row:hover .row-index {
  background: var(--lime);
  box-shadow: 2px 2px 0 var(--cream);
}

.row-content { min-width: 0; }
.row-top-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  font-size: 0.76rem;
  color: var(--text-muted);
  margin-bottom: 6px;
}
.pill {
  padding: 2px 10px;
  border-radius: 999px;
  background: var(--lime);
  color: var(--ink);
  border: 1.5px solid var(--ink);
  box-shadow: 2px 2px 0 var(--ink);
  font-weight: 800;
  font-size: 0.72rem;
}
.pill.analysis {
  background: var(--cream);
  color: var(--ink);
  border: 1.5px solid var(--ink);
}
.row-content h3 {
  font-size: 1.07rem;
  font-weight: 800;
  line-height: 1.48;
  margin-bottom: 5px;
  color: var(--cream);
  transition: color 0.16s ease;
}
.post-row:hover .row-content h3 { color: var(--lime); }
.row-content p {
  font-size: 0.89rem;
  color: var(--text-muted);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.outline-cta {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  border-radius: 999px;
  border: 2px solid var(--cream);
  background: var(--bg);
  color: var(--cream);
  font-size: 0.82rem;
  font-weight: 800;
  white-space: nowrap;
  box-shadow: 2px 2px 0 var(--lime);
  transition: all 0.16s ease;
}
.post-row:hover .outline-cta {
  background: var(--lime);
  color: var(--ink);
  border-color: var(--ink);
  box-shadow: 3px 3px 0 var(--cream);
}

/* صفحه مقاله به سبک صفحه اصلی کمیک */
.article-wrap {
  max-width: 780px;
  margin: 54px auto 78px;
  padding: 36px 30px;
  background: var(--paper-card);
  border: 2.5px solid var(--cream);
  border-radius: 16px;
  box-shadow: 7px 7px 0 var(--lime);
}
.back-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--ink);
  background: var(--lime);
  border: 2px solid var(--ink);
  box-shadow: 3px 3px 0 var(--cream);
  padding: 5px 14px;
  border-radius: 999px;
  font-size: 0.84rem;
  font-weight: 800;
  margin-bottom: 24px;
  transition: transform 0.15s ease;
}
.back-link:hover { transform: translate(-1px, -1px); }
.article-wrap h1 {
  font-size: clamp(1.5rem, 3vw, 2.15rem);
  font-weight: 900;
  line-height: 1.4;
  margin: 14px 0 18px;
  color: var(--cream);
}
.article-body {
  color: #e8e3d3;
  font-size: 1.03rem;
  line-height: 1.9;
  white-space: pre-line;
  margin: 24px 0 32px;
}
.source-box {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 16px 20px;
  border-radius: 12px;
  background: var(--paper-elevated);
  border: 2px solid var(--cream);
  box-shadow: 3px 3px 0 var(--ink);
  font-size: 0.88rem;
}
.btn-primary {
  display: inline-flex;
  align-items: center;
  padding: 8px 18px;
  border-radius: 999px;
  background: var(--lime);
  color: var(--ink);
  border: 2px solid var(--ink);
  box-shadow: 3px 3px 0 var(--cream);
  font-weight: 800;
  font-size: 0.84rem;
  transition: transform 0.15s ease;
}
.btn-primary:hover { transform: translate(-1px, -1px); }

.empty-state {
  text-align: center;
  padding: 46px 20px;
  background: var(--paper-card);
  border: 2px dashed rgba(244, 239, 225, 0.35);
  border-radius: 14px;
  color: var(--text-muted);
  display: none;
}

.site-footer {
  border-top: 2px dashed rgba(244, 239, 225, 0.18);
  padding: 26px 0 42px;
  text-align: center;
  font-size: 0.8rem;
  color: var(--text-dim);
}

@media (prefers-reduced-motion: reduce) {
  .bioment-transparent-img, .live-dot { animation: none; }
}

@media (max-width: 720px) {
  .container { padding: 0 18px; }
  .nav-links { display: none; }
  .navbar-inner { justify-content: center; height: 56px; gap: 8px; }
  .social-cluster { gap: 8px; flex-wrap: nowrap; max-width: 100%; }
  .handle-badge { font-size: 0.72rem; padding: 2px 9px; white-space: nowrap; }
  .social-icons { gap: 5px; }
  .social-btn { width: 29px; height: 29px; }
  .social-btn svg { width: 13px; height: 13px; }
  .hero { padding: 38px 0 46px; }
  .hero-hud-row { font-size: 0.6rem; margin-bottom: 24px; gap: 8px; }
  .hud-tag { padding: 2px 8px; }
  .bioment-transparent-img { width: 158px; }
  .hero-brand-fa { font-size: 0.92rem; padding: 0 6px; }
  .feed-section { padding: 32px 0 60px; }
  .toolbar {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
    padding-bottom: 18px;
  }
  .section-heading { justify-content: flex-start; font-size: 1.02rem; }
  .search-box { flex: 1 1 auto; width: 100%; max-width: 100%; }
  .search-box input { width: 100%; padding: 10px 16px; }
  .post-row {
    grid-template-columns: 1fr;
    gap: 12px;
    padding: 18px 16px;
    box-shadow: 3px 3px 0 var(--ink);
  }
  .row-index { width: 52px; }
  .article-wrap { padding: 24px 18px; box-shadow: 4px 4px 0 var(--lime); }
}
"""

APP_JS = """
// ۱) جستجوی لحظه‌ای در بخش «زیر میکروسکوپ»
const searchInput = document.getElementById('searchInput');
const rows = document.querySelectorAll('.post-row');
const emptyState = document.getElementById('emptyState');

function applySearch() {
  const q = (searchInput ? searchInput.value : '').trim().toLowerCase();
  let visible = 0;
  rows.forEach(row => {
    const show = !q || row.innerText.toLowerCase().includes(q);
    row.style.display = show ? 'grid' : 'none';
    if (show) visible++;
  });
  if (emptyState) emptyState.style.display = visible === 0 ? 'block' : 'none';
}
if (searchInput) searchInput.addEventListener('input', applySearch);

// ۲) بوم زنده المان‌های زیست‌شناسی به سبک کمیکی (خط استخوانی + سایه آفست سبز اسیدی + هافتون)
const canvas = document.getElementById('cellCanvas');
if (canvas) {
  const ctx = canvas.getContext('2d');
  const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let w = 0, h = 0, rafId = null, t = 0;
  const mouse = { x: 0.5, y: 0.5, tx: 0.5, ty: 0.5 };

  const CREAM = '#f4efe1';
  const LIME = '#b8f332';
  const INK = '#050605';
  const LIME_DARK = '#4d6f12';

  function resize() {
    w = canvas.width = window.innerWidth;
    h = canvas.height = window.innerHeight;
  }
  window.addEventListener('resize', resize);
  if (!reduceMotion) {
    window.addEventListener('mousemove', e => {
      mouse.tx = e.clientX / Math.max(1, w);
      mouse.ty = e.clientY / Math.max(1, h);
    });
  }
  resize();

  function drawCapsule(c, x, y, width, height, radius) {
    const r = Math.min(radius, width / 2, height / 2);
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + width, y, x + width, y + height, r);
    c.arcTo(x + width, y + height, x, y + height, r);
    c.arcTo(x, y + height, x, y, r);
    c.arcTo(x, y, x + width, y, r);
    c.closePath();
  }

  function drawHalftoneDots(c, cx, cy, r, color, step = 6.5) {
    c.save();
    c.fillStyle = color;
    for (let dx = -r; dx <= r; dx += step) {
      for (let dy = -r; dy <= r; dy += step) {
        if (dx * dx + dy * dy <= r * r * 0.85 && dx + dy > -r * 0.15) {
          c.beginPath();
          c.arc(cx + dx, cy + dy, 1.35, 0, Math.PI * 2);
          c.fill();
        }
      }
    }
    c.restore();
  }

  // چیدمان متعادل در سمت چپ و راست تا مرکز زیر لوگو تمیز بماند
  const bioSpecs = [
    { kind: 'dna', side: 'left', xF: 0.10, yF: 0.25, r: 34, angle: -0.42 },
    { kind: 'neuron', side: 'right', xF: 0.88, yF: 0.24, r: 35, angle: 0.2 },
    { kind: 'cell', side: 'left', xF: 0.14, yF: 0.59, r: 36, angle: 0.1 },
    { kind: 'virus', side: 'right', xF: 0.86, yF: 0.57, r: 28, angle: -0.25 },
    { kind: 'bacterium', side: 'left', xF: 0.09, yF: 0.85, r: 29, angle: 0.32 },
    { kind: 'dna', side: 'right', xF: 0.90, yF: 0.84, r: 29, angle: 0.45 },
    { kind: 'cell', side: 'right', xF: 0.78, yF: 0.39, r: 23, angle: -0.15 },
    { kind: 'virus', side: 'left', xF: 0.21, yF: 0.39, r: 21, angle: 0.3 }
  ];

  const isMobile = () => w < 720;
  const items = bioSpecs.map((sp, i) => ({
    x: sp.xF * w,
    y: sp.yF * h,
    vx: (Math.random() - 0.5) * 0.14,
    vy: (Math.random() - 0.5) * 0.14,
    r: sp.r,
    kind: sp.kind,
    angle: sp.angle,
    spin: (Math.random() - 0.5) * 0.0018,
    phase: i * 1.15,
    alpha: i < 6 ? 0.34 : 0.20,
    mobileShow: i < 4
  }));

  function strokeWithOffset(pathFn, lineW, ox, oy) {
    ctx.save();
    ctx.translate(ox, oy);
    ctx.strokeStyle = LIME;
    ctx.lineWidth = lineW;
    pathFn();
    ctx.stroke();
    ctx.restore();

    ctx.strokeStyle = CREAM;
    ctx.lineWidth = lineW;
    pathFn();
    ctx.stroke();
  }

  function drawBioItem(item, cx, cy) {
    const s = item.r;
    const pulse = 1 + Math.sin(t * 0.016 + item.phase) * 0.025;
    const rad = s * pulse;

    ctx.save();
    ctx.globalAlpha = item.alpha;
    ctx.translate(cx, cy);
    ctx.rotate(item.angle);
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    if (item.kind === 'dna') {
      const len = rad * 1.65;
      const amp = rad * 0.42;
      // پله‌های جفت‌باز کمیکی
      for (let x = -len + 8; x <= len - 8; x += 11) {
        const y = Math.sin(x * 0.11 + t * 0.022) * amp;
        ctx.strokeStyle = LIME;
        ctx.lineWidth = 2.6;
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(x, 0);
        ctx.stroke();
        ctx.strokeStyle = CREAM;
        ctx.lineWidth = 2.0;
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, -y);
        ctx.stroke();
      }
      for (let dir = -1; dir <= 1; dir += 2) {
        strokeWithOffset(() => {
          ctx.beginPath();
          for (let x = -len; x <= len; x += 4) {
            const y = Math.sin(x * 0.11 + t * 0.022) * amp * dir;
            if (x === -len) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
        }, 2.4, 2.5, 2.5);
      }
    } else if (item.kind === 'cell') {
      const cellPath = () => {
        ctx.beginPath();
        for (let i = 0; i <= 36; i++) {
          const a = (i / 36) * Math.PI * 2;
          const rWob = rad + Math.sin(a * 4 + t * 0.018 + item.phase) * (rad * 0.05);
          const px = Math.cos(a) * rWob, py = Math.sin(a) * rWob;
          if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        }
        ctx.closePath();
      };
      ctx.save();
      ctx.translate(3, 3);
      ctx.strokeStyle = LIME;
      ctx.lineWidth = 2.4;
      cellPath();
      ctx.stroke();
      ctx.restore();

      ctx.fillStyle = '#121512';
      cellPath();
      ctx.fill();
      ctx.strokeStyle = CREAM;
      ctx.lineWidth = 2.4;
      ctx.stroke();

      // هسته سبز هافتون‌دار
      ctx.fillStyle = LIME;
      ctx.strokeStyle = INK;
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.arc(rad * 0.1, -rad * 0.06, rad * 0.36, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      drawHalftoneDots(ctx, rad * 0.1, -rad * 0.06, rad * 0.34, LIME_DARK, 5.2);

      // هایلایت کمیکی سفید روی هسته
      ctx.fillStyle = CREAM;
      ctx.beginPath();
      ctx.arc(rad * 0.0, -rad * 0.18, rad * 0.08, 0, Math.PI * 2);
      ctx.fill();

      // میتوکندری ساده
      ctx.strokeStyle = LIME;
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.ellipse(-rad * 0.45, rad * 0.28, rad * 0.18, rad * 0.09, 0.5, 0, Math.PI * 2);
      ctx.stroke();
    } else if (item.kind === 'neuron') {
      strokeWithOffset(() => {
        ctx.beginPath();
        for (let i = 0; i < 6; i++) {
          const a = (i / 6) * Math.PI * 2 + 0.3;
          if (Math.abs(a - Math.PI) < 0.45) continue;
          const x1 = Math.cos(a) * rad * 0.38;
          const y1 = Math.sin(a) * rad * 0.38;
          const x2 = Math.cos(a) * rad * 1.15;
          const y2 = Math.sin(a) * rad * 1.15;
          ctx.moveTo(x1, y1); ctx.lineTo(x2, y2);
          ctx.moveTo(x2, y2); ctx.lineTo(x2 + Math.cos(a + 0.4) * rad * 0.32, y2 + Math.sin(a + 0.4) * rad * 0.32);
        }
        ctx.moveTo(-rad * 0.4, 0); ctx.lineTo(-rad * 1.8, rad * 0.14);
      }, 2.0, 2.2, 2.2);

      // غلاف میلین
      ctx.fillStyle = LIME;
      ctx.strokeStyle = INK;
      ctx.lineWidth = 1.5;
      drawCapsule(ctx, -rad * 0.96, -rad * 0.08, rad * 0.36, rad * 0.18, 4); ctx.fill(); ctx.stroke();
      drawCapsule(ctx, -rad * 1.48, -rad * 0.04, rad * 0.36, rad * 0.18, 4); ctx.fill(); ctx.stroke();

      // جسم سلولی
      ctx.fillStyle = LIME;
      ctx.strokeStyle = INK;
      ctx.lineWidth = 2.0;
      ctx.beginPath(); ctx.arc(0, 0, rad * 0.42, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      drawHalftoneDots(ctx, 0, 0, rad * 0.4, LIME_DARK, 5.5);
      ctx.strokeStyle = CREAM;
      ctx.lineWidth = 2.0;
      ctx.beginPath(); ctx.arc(0, 0, rad * 0.42, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = CREAM;
      ctx.beginPath(); ctx.arc(-rad * 0.12, -rad * 0.14, rad * 0.09, 0, Math.PI * 2); ctx.fill();
    } else if (item.kind === 'virus') {
      strokeWithOffset(() => {
        ctx.beginPath();
        for (let i = 0; i < 10; i++) {
          const a = (i * Math.PI * 2) / 10;
          ctx.moveTo(Math.cos(a) * rad * 0.54, Math.sin(a) * rad * 0.54);
          ctx.lineTo(Math.cos(a) * rad * 0.94, Math.sin(a) * rad * 0.94);
        }
      }, 2.0, 2, 2);

      for (let i = 0; i < 10; i++) {
        const a = (i * Math.PI * 2) / 10;
        ctx.fillStyle = LIME;
        ctx.strokeStyle = INK;
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(Math.cos(a) * rad * 0.94, Math.sin(a) * rad * 0.94, 3.6, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
      ctx.fillStyle = LIME;
      ctx.strokeStyle = CREAM;
      ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.arc(0, 0, rad * 0.54, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      drawHalftoneDots(ctx, 0, 0, rad * 0.52, LIME_DARK, 5.2);
      ctx.fillStyle = CREAM;
      ctx.beginPath(); ctx.arc(-rad * 0.18, -rad * 0.18, rad * 0.1, 0, Math.PI * 2); ctx.fill();
    } else {
      // باکتری کپسولی کمیکی با پیلی و تاژک
      ctx.strokeStyle = LIME;
      ctx.lineWidth = 1.8;
      for (const fx of [-rad * 0.34, 0, rad * 0.34]) {
        ctx.beginPath(); ctx.moveTo(fx, -rad * 0.34); ctx.lineTo(fx, -rad * 0.56); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(fx, rad * 0.34); ctx.lineTo(fx, rad * 0.56); ctx.stroke();
      }
      ctx.strokeStyle = CREAM;
      ctx.lineWidth = 1.9;
      ctx.beginPath();
      ctx.moveTo(rad * 0.72, 0);
      ctx.bezierCurveTo(rad * 1.05, -rad * 0.25, rad * 1.25, rad * 0.28, rad * 1.55, 0);
      ctx.stroke();

      ctx.save();
      ctx.translate(3, 3);
      ctx.fillStyle = LIME;
      drawCapsule(ctx, -rad * 0.72, -rad * 0.34, rad * 1.44, rad * 0.68, rad * 0.34);
      ctx.fill();
      ctx.restore();

      ctx.fillStyle = '#121512';
      ctx.strokeStyle = CREAM;
      ctx.lineWidth = 2.2;
      drawCapsule(ctx, -rad * 0.72, -rad * 0.34, rad * 1.44, rad * 0.68, rad * 0.34);
      ctx.fill();
      ctx.stroke();
      drawHalftoneDots(ctx, 0, 0, rad * 0.55, LIME, 6.2);
    }
    ctx.restore();
  }

  function frame() {
    ctx.clearRect(0, 0, w, h);
    mouse.x += (mouse.tx - mouse.x) * 0.04;
    mouse.y += (mouse.ty - mouse.y) * 0.04;
    const ox = (mouse.x - 0.5) * 18;
    const oy = (mouse.y - 0.5) * 14;

    items.forEach((it, idx) => {
      if (!reduceMotion) {
        it.x += it.vx;
        it.y += it.vy;
        it.angle += it.spin;
        if (it.x < -80) it.x = w + 60;
        if (it.x > w + 80) it.x = -60;
        if (it.y < -80) it.y = h + 60;
        if (it.y > h + 80) it.y = -60;
      }
      if (isMobile() && !it.mobileShow) return;
      const depth = idx < 6 ? 1 : 0.55;
      const origR = it.r;
      const origA = it.alpha;
      if (isMobile()) { it.r = origR * 0.72; it.alpha = 0.16; }
      drawBioItem(it, it.x + ox * depth, it.y + oy * depth);
      it.r = origR;
      it.alpha = origA;
    });

    t++;
    if (!reduceMotion) rafId = requestAnimationFrame(frame);
  }
  frame();
}
"""


def render_page(title: str, description: str, body_html: str, canonical: str = "", json_ld: dict | None = None, asset_prefix: str = "", og_type: str = "website") -> str:
    ld_tag = ""
    if json_ld:
        ld_tag = f'<script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>'
    canonical_tag = f'<link rel="canonical" href="{html.escape(canonical, quote=True)}">' if canonical else ""
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description, quote=True)}">
  <meta name="theme-color" content="#0b0d0b">
  <meta property="og:title" content="{html.escape(title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:type" content="{og_type}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="manifest" href="{asset_prefix}manifest.json">
  {canonical_tag}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
  <style>{BASE_CSS}</style>
  {ld_tag}
</head>
<body>
  <canvas id="cellCanvas" aria-hidden="true"></canvas>
  <div class="paper-grain-base" aria-hidden="true"></div>
  <div class="lab-grid-overlay" aria-hidden="true"></div>
  {body_html}
  <script>{APP_JS}</script>
</body>
</html>
"""


def render_navbar(cfg: dict, home_href: str = "index.html") -> str:
    handle = html.escape(cfg.get("handle", "@bioment_lab"))
    raw_socials = cfg.get("socials", [])
    social_pairs = []
    if isinstance(raw_socials, dict):
        social_pairs = list(raw_socials.items())
    elif isinstance(raw_socials, list):
        for s in raw_socials:
            if isinstance(s, dict):
                social_pairs.append((s.get("name") or s.get("label") or "", s.get("url") or ""))
    social_btns = []
    for name, url in social_pairs:
        if not url:
            continue
        icon = SOCIAL_ICONS.get(name, SOCIAL_ICONS.get(name.title(), ""))
        social_btns.append(
            f'<a class="social-btn" href="{html.escape(url, quote=True)}" target="_blank" rel="noopener" aria-label="{html.escape(name)}">{icon}</a>'
        )
    return f"""
  <nav class="navbar">
    <div class="container navbar-inner">
      <div class="nav-links">
        <a href="{home_href}">خانه</a>
        <a href="{home_href}#feed">زیر میکروسکوپ</a>
      </div>
      <div class="social-cluster">
        <span class="handle-badge">{handle}</span>
        <div class="social-icons">{''.join(social_btns)}</div>
      </div>
    </div>
  </nav>
"""


def render_logo_html(logo_uri: str, brand_name: str) -> str:
    if logo_uri:
        return f'<img class="bioment-transparent-img" src="{logo_uri}" alt="{html.escape(brand_name)}">'
    # Fallback inline comic SVG emblem
    return """
    <svg class="bioment-transparent-img" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg" aria-label="BioMent Logo">
      <circle cx="106" cy="106" r="70" fill="none" stroke="#b8f332" stroke-width="11" stroke-dasharray="365 95" stroke-linecap="round"/>
      <circle cx="102" cy="102" r="70" fill="none" stroke="#f4efe1" stroke-width="11" stroke-dasharray="365 95" stroke-linecap="round"/>
      <path d="M52 46 C72 34, 82 58, 92 72 C102 86, 120 90, 108 108 C96 126, 76 112, 74 96 C72 80, 32 58, 52 46 Z" fill="#b8f332" stroke="#050605" stroke-width="5"/>
      <circle cx="62" cy="54" r="6" fill="#f4efe1"/>
    </svg>
    """


def render_admin_html(cfg: dict) -> str:
    brand = html.escape(cfg.get("brand_name", "BioMent"))
    repo_default = html.escape(cfg.get("github_repo", "imalitaheri2003/bioment"))
    branch_default = html.escape(cfg.get("github_branch", "main"))
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="robots" content="noindex, nofollow">
  <title>پنل مدیریت | {brand}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #0b0d0b;
      --surface: rgba(9, 16, 12, 0.9);
      --hairline: rgba(255, 255, 255, 0.1);
      --hairline-green: rgba(98, 255, 46, 0.28);
      --neon: #b8f332;
      --danger: #ff5c5c;
      --text: #f3f7f4;
      --text-muted: #8e9e95;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg);
      color: var(--text);
      font-family: 'Vazirmatn', system-ui, sans-serif;
      line-height: 1.7;
      padding: 28px 18px 64px;
    }}
    .wrap {{ max-width: 820px; margin: 0 auto; }}
    .topbar {{
      display: flex; align-items: center; justify-content: space-between;
      gap: 12px; padding-bottom: 18px; margin-bottom: 24px;
      border-bottom: 1px solid var(--hairline);
    }}
    .topbar h1 {{ font-size: 1.25rem; font-weight: 800; }}
    .topbar h1 span {{ color: var(--neon); }}
    .link-back {{
      font-size: 0.84rem; color: var(--neon); text-decoration: none;
      border: 1px solid var(--hairline-green); padding: 5px 14px; border-radius: 999px;
    }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--hairline);
      border-radius: 16px;
      padding: 22px;
      margin-bottom: 20px;
    }}
    .panel-title {{
      font-size: 0.98rem; font-weight: 700; margin-bottom: 14px;
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
    }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
    .field {{ margin-bottom: 14px; }}
    label {{ display: block; font-size: 0.8rem; color: var(--text-muted); margin-bottom: 6px; }}
    input, select, textarea {{
      width: 100%; background: rgba(255,255,255,0.03);
      border: 1px solid var(--hairline); color: var(--text);
      font-family: inherit; font-size: 0.88rem;
      padding: 9px 13px; border-radius: 10px; outline: none;
    }}
    input:focus, select:focus, textarea:focus {{ border-color: var(--neon); }}
    textarea {{ min-height: 130px; resize: vertical; }}
    .ltr {{ direction: ltr; text-align: left; }}
    .btn-row {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 8px; }}
    .btn {{
      border: none; border-radius: 999px; padding: 9px 20px;
      font-family: inherit; font-size: 0.86rem; font-weight: 700; cursor: pointer;
    }}
    .btn-primary {{ background: var(--neon); color: #030604; }}
    .btn-secondary {{
      background: transparent; color: var(--text);
      border: 1px solid var(--hairline);
    }}
    .btn-danger {{
      background: transparent; color: var(--danger);
      border: 1px solid rgba(255,92,92,0.35); padding: 4px 12px; font-size: 0.76rem;
    }}
    .btn-edit {{
      background: transparent; color: var(--neon);
      border: 1px solid var(--hairline-green); padding: 4px 12px; font-size: 0.76rem;
    }}
    .status {{
      margin-top: 12px; font-size: 0.84rem; padding: 10px 14px;
      border-radius: 10px; display: none;
    }}
    .status.ok {{ display: block; background: rgba(98,255,46,0.1); border: 1px solid var(--hairline-green); color: var(--neon); }}
    .status.err {{ display: block; background: rgba(255,92,92,0.1); border: 1px solid rgba(255,92,92,0.4); color: #ff9c9c; }}
    .post-item {{
      display: flex; align-items: center; justify-content: space-between; gap: 12px;
      padding: 12px 0; border-bottom: 1px solid var(--hairline);
    }}
    .post-item:last-child {{ border-bottom: none; }}
    .post-item h4 {{ font-size: 0.92rem; font-weight: 600; }}
    .post-item small {{ font-size: 0.76rem; color: var(--text-muted); }}
    .hint {{ font-size: 0.78rem; color: var(--text-muted); margin-top: 6px; }}
    @media (max-width: 640px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="topbar">
      <h1>پنل انتشار <span>{brand}</span></h1>
      <a href="index.html" class="link-back">مشاهده سایت ←</a>
    </div>

    <div class="panel">
      <div class="panel-title">
        <span>۱. اتصال به گیت‌هاب</span>
        <button type="button" id="loadBtn" class="btn btn-secondary" style="padding:5px 14px; font-size:0.78rem;">بارگذاری پست‌ها</button>
      </div>
      <div class="grid-2">
        <div class="field">
          <label>مخزن گیت‌هاب (owner/repo)</label>
          <input id="ghRepo" class="ltr" value="{repo_default}">
        </div>
        <div class="field">
          <label>شاخه (Branch)</label>
          <input id="ghBranch" class="ltr" value="{branch_default}">
        </div>
      </div>
      <div class="field">
        <label>توکن گیت‌هاب (GitHub Personal Access Token)</label>
        <input id="ghToken" type="password" class="ltr" placeholder="github_pat_...">
        <p class="hint">فقط در مرورگر خودت ذخیره می‌شود. در GitHub &gt; Settings &gt; Developer settings &gt; Fine-grained tokens یک توکن با دسترسی Contents (Read &amp; write) فقط برای همین مخزن بساز.</p>
      </div>
    </div>

    <div class="panel">
      <div class="panel-title">
        <span id="formHeading">۲. افزودن مطلب جدید</span>
        <button type="button" id="resetBtn" class="btn btn-secondary" style="padding:4px 12px; font-size:0.76rem; display:none;">انصراف از ویرایش</button>
      </div>
      <form id="postForm">
        <input type="hidden" id="editIndex" value="-1">
        <input type="hidden" id="pJalali">
        <div class="field">
          <label>عنوان مطلب</label>
          <input id="pTitle" required placeholder="مثلاً: کشف مکانیسم تازه ترمیم DNA در نورون‌ها">
        </div>
        <div class="field">
          <label>توضیحات / متن مطلب</label>
          <textarea id="pBody" style="min-height:130px;" required placeholder="متن یا توضیح مطلب را اینجا بنویس..."></textarea>
        </div>
        <div class="grid-2">
          <div class="field">
            <label>لینک (اختیاری)</label>
            <input id="pSourceUrl" class="ltr" placeholder="https://...">
          </div>
          <div class="field">
            <label>دسته‌بندی (اختیاری)</label>
            <select id="pType">
              <option value="news">تازه‌ها</option>
              <option value="analysis">مقاله‌خوانی</option>
            </select>
          </div>
        </div>
        <details style="margin:6px 0 14px; color:var(--text-muted); font-size:0.84rem;">
          <summary style="cursor:pointer; margin-bottom:10px;">گزینه‌های بیشتر (اختیاری: نام منبع، یوتیوب، برچسب، خلاصه مجزا)</summary>
          <div class="grid-2">
            <div class="field">
              <label>نام منبع</label>
              <input id="pSourceName" placeholder="مثلاً: Nature / BioMent">
            </div>
            <div class="field">
              <label>برچسب موضوعی</label>
              <input id="pHashtag" placeholder="مثلاً: علوم اعصاب">
            </div>
          </div>
          <div class="field">
            <label>لینک ویدیو یوتیوب</label>
            <input id="pYoutube" class="ltr" placeholder="https://youtube.com/...">
          </div>
          <div class="field">
            <label>خلاصه کوتاه مجزا برای صفحه اصلی (اگر خالی باشد خودکار از متن برداشته می‌شود)</label>
            <textarea id="pSummary" style="min-height:68px;" placeholder="اختیاری..."></textarea>
          </div>
        </details>
        <div class="btn-row">
          <button type="submit" class="btn btn-primary" id="publishBtn">انتشار در سایت</button>
          <button type="button" id="downloadBtn" class="btn btn-secondary">دانلود posts.json</button>
        </div>
        <div id="statusBox" class="status"></div>
      </form>
    </div>

    <div class="panel">
      <div class="panel-title">
        <span>۳. مطالب فعلی سایت (<span id="postCount">0</span>)</span>
      </div>
      <div id="postsList"><small style="color:var(--text-muted);">برای نمایش مطالب، توکن را وارد کن و «بارگذاری پست‌ها» را بزن.</small></div>
    </div>
  </div>

  <script>
    const FILE_PATH = 'archive/posts.json';
    let currentPosts = [];
    let currentSha = null;

    const el = id => document.getElementById(id);
    function todayJalali() {{
      try {{
        return new Intl.DateTimeFormat('fa-IR-u-ca-persian', {{ day: 'numeric', month: 'long', year: 'numeric' }}).format(new Date());
      }} catch {{ return ''; }}
    }}
    function todayIso() {{ return new Date().toISOString().slice(0, 10); }}
    el('pJalali').value = todayJalali();

    // بازیابی تنظیمات ذخیره‌شده
    el('ghToken').value = localStorage.getItem('bm_token') || '';
    if (localStorage.getItem('bm_repo')) el('ghRepo').value = localStorage.getItem('bm_repo');
    if (localStorage.getItem('bm_branch')) el('ghBranch').value = localStorage.getItem('bm_branch');

    function saveCreds() {{
      localStorage.setItem('bm_token', el('ghToken').value.trim());
      localStorage.setItem('bm_repo', el('ghRepo').value.trim());
      localStorage.setItem('bm_branch', el('ghBranch').value.trim() || 'main');
    }}

    function showStatus(msg, ok = true) {{
      const box = el('statusBox');
      box.className = 'status ' + (ok ? 'ok' : 'err');
      box.textContent = msg;
    }}

    function b64EncodeUnicode(str) {{
      return btoa(unescape(encodeURIComponent(str)));
    }}
    function b64DecodeUnicode(b64) {{
      return decodeURIComponent(escape(atob(b64.replace(/\\n/g, ''))));
    }}

    async function loadPosts() {{
      saveCreds();
      const token = el('ghToken').value.trim();
      const repo = el('ghRepo').value.trim();
      const branch = el('ghBranch').value.trim() || 'main';
      if (!token || !repo) return showStatus('لطفاً نام مخزن و توکن گیت‌هاب را وارد کن.', false);

      try {{
        const res = await fetch(`https://api.github.com/repos/${{repo}}/contents/${{FILE_PATH}}?ref=${{branch}}`, {{
          headers: {{ Authorization: `Bearer ${{token}}`, Accept: 'application/vnd.github+json' }}
        }});
        if (res.status === 404) {{
          currentPosts = []; currentSha = null;
          renderList();
          return showStatus('فایل archive/posts.json هنوز وجود ندارد؛ با اولین انتشار ساخته می‌شود.', true);
        }}
        if (!res.ok) throw new Error('خطا در اتصال به گیت‌هاب (' + res.status + ')');
        const data = await res.json();
        currentSha = data.sha;
        currentPosts = JSON.parse(b64DecodeUnicode(data.content));
        renderList();
        showStatus('مطالب با موفقیت از گیت‌هاب خوانده شد.', true);
      }} catch (err) {{
        showStatus(err.message, false);
      }}
    }}

    async function commitPosts(commitMsg) {{
      saveCreds();
      const token = el('ghToken').value.trim();
      const repo = el('ghRepo').value.trim();
      const branch = el('ghBranch').value.trim() || 'main';
      if (!token || !repo) throw new Error('توکن گیت‌هاب وارد نشده است.');

      const content = b64EncodeUnicode(JSON.stringify(currentPosts, null, 2) + '\\n');
      const body = {{ message: commitMsg, content, branch }};
      if (currentSha) body.sha = currentSha;

      const res = await fetch(`https://api.github.com/repos/${{repo}}/contents/${{FILE_PATH}}`, {{
        method: 'PUT',
        headers: {{
          Authorization: `Bearer ${{token}}`,
          Accept: 'application/vnd.github+json',
          'Content-Type': 'application/json'
        }},
        body: JSON.stringify(body)
      }});
      if (!res.ok) {{
        const e = await res.json().catch(() => ({{}}));
        throw new Error(e.message || ('خطا در ذخیره: ' + res.status));
      }}
      const out = await res.json();
      currentSha = out.content.sha;
      renderList();
    }}

    function renderList() {{
      el('postCount').textContent = currentPosts.length;
      const box = el('postsList');
      if (!currentPosts.length) {{
        box.innerHTML = '<small style="color:var(--text-muted);">هنوز مطلبی ثبت نشده است.</small>';
        return;
      }}
      box.innerHTML = currentPosts.map((p, i) => `
        <div class="post-item">
          <div>
            <h4>${{p.title || ''}}</h4>
            <small>${{p.type === 'analysis' ? 'مقاله‌خوانی' : 'تازه‌ها'}} • ${{p.date_jalali || p.date_iso || ''}}</small>
          </div>
          <div style="display:flex; gap:6px;">
            <button type="button" class="btn btn-edit" onclick="editPost(${{i}})">ویرایش</button>
            <button type="button" class="btn btn-danger" onclick="deletePost(${{i}})">حذف</button>
          </div>
        </div>
      `).join('');
    }}

    window.editPost = function(i) {{
      const p = currentPosts[i];
      el('editIndex').value = i;
      el('pTitle').value = p.title || '';
      el('pType').value = p.type || 'news';
      el('pHashtag').value = p.hashtag || '';
      el('pSummary').value = p.summary || '';
      el('pBody').value = p.body || '';
      el('pSourceName').value = p.source_name || '';
      el('pSourceUrl').value = p.source_url || '';
      el('pYoutube').value = p.youtube_url || '';
      el('pJalali').value = p.date_jalali || todayJalali();
      el('formHeading').textContent = '۲. ویرایش مطلب';
      el('resetBtn').style.display = 'inline-block';
      window.scrollTo({{ top: 0, behavior: 'smooth' }});
    }};

    window.deletePost = async function(i) {{
      if (!confirm('این مطلب حذف شود؟')) return;
      try {{
        currentPosts.splice(i, 1);
        await commitPosts('Remove post via BioMent Admin');
        showStatus('مطلب حذف شد و سایت تا ۳۰ ثانیه دیگر آپدیت می‌شود.', true);
      }} catch (err) {{
        showStatus(err.message, false);
      }}
    }};

    function resetForm() {{
      el('postForm').reset();
      el('editIndex').value = '-1';
      el('pJalali').value = todayJalali();
      el('formHeading').textContent = '۲. افزودن مطلب جدید';
      el('resetBtn').style.display = 'none';
    }}
    el('resetBtn').addEventListener('click', resetForm);
    el('loadBtn').addEventListener('click', loadPosts);

    el('downloadBtn').addEventListener('click', () => {{
      const blob = new Blob([JSON.stringify(currentPosts, null, 2)], {{ type: 'application/json' }});
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'posts.json';
      a.click();
    }});

    el('postForm').addEventListener('submit', async (e) => {{
      e.preventDefault();
      const idx = parseInt(el('editIndex').value, 10);
      if (currentSha === null && el('ghToken').value.trim()) {{
        await loadPosts();
      }}
      const existing = idx >= 0 ? currentPosts[idx] : null;
      const postObj = {{
        id: existing ? existing.id : ('post-' + Date.now().toString(36)),
        type: el('pType').value,
        hashtag: el('pHashtag').value.trim(),
        title: el('pTitle').value.trim(),
        summary: el('pSummary').value.trim() || (el('pBody').value.trim().slice(0, 160) + (el('pBody').value.trim().length > 160 ? '...' : '')),
        body: el('pBody').value.trim(),
        source_name: el('pSourceName').value.trim() || 'BioMent',
        source_url: el('pSourceUrl').value.trim() || '#',
        youtube_url: el('pYoutube').value.trim(),
        date_iso: existing ? (existing.date_iso || todayIso()) : todayIso(),
        date_jalali: el('pJalali').value.trim() || todayJalali()
      }};
      if (idx >= 0) currentPosts[idx] = postObj;
      else currentPosts.unshift(postObj);

      try {{
        el('publishBtn').disabled = true;
        await commitPosts((idx >= 0 ? 'Update: ' : 'Publish: ') + postObj.title);
        resetForm();
        showStatus('منتشر شد! گیت‌هاب تا حدود ۳۰ تا ۶۰ ثانیه سایت را خودکار آپدیت می‌کند.', true);
      }} catch (err) {{
        showStatus(err.message, false);
      }} finally {{
        el('publishBtn').disabled = false;
      }}
    }});

    if (el('ghToken').value.trim()) loadPosts();
  </script>
</body>
</html>"""



def build_site():
    cfg = load_json(
        CONFIG_PATH,
        {
            "site_name": "BioMent",
            "tagline": "زیست‌شناسی و فناوری با لنز گیک — ساده، دقیق و تصویرپذیر",
            "handle": "@bioment_lab",
            "site_url": "https://bioment-lab.pages.dev",
            "socials": {
                "Telegram": "https://t.me/bioment_lab",
                "YouTube": "https://youtube.com/@bioment_lab",
            },
        },
    )
    posts = load_json(ARCHIVE_PATH, [])
    if not isinstance(posts, list):
        posts = []

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    POSTS_DIR.mkdir(parents=True, exist_ok=True)

    site_url = cfg.get("site_url", "https://imalitaheri2003.github.io/bioment_lab").rstrip("/")
    brand = cfg.get("brand_name") or cfg.get("site_name") or "BioMent"
    tagline = cfg.get("hero_description") or cfg.get("tagline") or "سفری به تازه‌های بیوتکنولوژی و دنیای زیست‌شناسی"
    logo_uri = resolve_logo_data_uri()

    # Copy assets if present
    assets_src = ROOT / "assets"
    if assets_src.exists():
        shutil.copytree(assets_src, DIST_DIR / "assets", dirs_exist_ok=True)

    # Sort newest first (supports both date_iso and date)
    posts_sorted = sorted(posts, key=lambda p: str(p.get("date_iso") or p.get("date") or ""), reverse=True)

    row_items = []
    sitemap_urls = [f"{site_url}/"]

    for i, p in enumerate(posts_sorted, start=1):
        pid = p.get("id") or f"post-{i}"
        slug = slugify(pid)
        title = str(p.get("title") or "بدون عنوان")
        body = str(p.get("body") or p.get("summary") or p.get("what_happened") or "")
        raw_summary = str(p.get("summary") or p.get("what_happened") or "").strip()
        summary = raw_summary or (body[:160] + ("..." if len(body) > 160 else ""))
        date_display = str(p.get("date_jalali") or p.get("date") or p.get("date_iso") or "")
        date_iso = str(p.get("date_iso") or p.get("date") or "")
        is_analysis = str(p.get("type") or "").lower() in ("niche", "analysis", "deep")
        kind_label = "مقاله‌خوانی" if is_analysis else "تازه‌ها"
        category = str(p.get("category") or p.get("tag") or p.get("hashtag") or "").strip()
        badge_text = f"{kind_label} • {category}" if category else kind_label
        source_name = str(p.get("source_name") or p.get("source") or "BioMent")
        source_url = str(p.get("source_url") or p.get("link") or "").strip()
        if source_url == "#":
            source_url = ""
        youtube_url = str(p.get("youtube_url") or "").strip()
        pill_cls = "pill analysis" if is_analysis else "pill"
        post_href = f"posts/{slug}.html"

        row_items.append(
            f"""
        <a class="post-row" href="{post_href}">
          <div class="row-index">{i:02d}</div>
          <div class="row-content">
            <div class="row-top-meta">
              <span class="{pill_cls}">{html.escape(badge_text)}</span>
              {f'<span>{html.escape(date_display)}</span>' if date_display else ''}
              <span>{html.escape(source_name)}</span>
            </div>
            <h3>{html.escape(title)}</h3>
            <p>{html.escape(summary)}</p>
          </div>
          <span class="outline-cta">مطالعه ←</span>
        </a>"""
        )

        # Build individual article page
        yt_btn = (
            f'<a class="btn-primary" href="{html.escape(youtube_url, quote=True)}" target="_blank" rel="noopener">تماشای ویدیو در یوتیوب</a>'
            if youtube_url
            else ""
        )
        src_btn = (
            f'<a class="btn-primary" href="{html.escape(source_url, quote=True)}" target="_blank" rel="noopener">مشاهده منبع</a>'
            if source_url
            else ""
        )
        btns_html = f'<div style="display:flex; gap:10px; flex-wrap:wrap;">{yt_btn}{src_btn}</div>' if (yt_btn or src_btn) else ""
        article_html = f"""
  {render_navbar(cfg, home_href="../index.html")}
  <main class="container">
    <article class="article-wrap">
      <a class="back-link" href="../index.html#feed">بازگشت به زیر میکروسکوپ →</a>
      <div class="row-top-meta">
        <span class="{pill_cls}">{html.escape(badge_text)}</span>
        {f'<span>{html.escape(date_display)}</span>' if date_display else ''}
      </div>
      <h1>{html.escape(title)}</h1>
      <div class="article-body">{html.escape(body)}</div>
      <div class="source-box">
        <span>منبع: <strong>{html.escape(source_name)}</strong></span>
        {btns_html}
      </div>
    </article>
  </main>
  <footer class="site-footer container">{html.escape(brand)} — {html.escape(cfg.get("handle", "@bioment_lab"))}</footer>
"""
        article_ld = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": title,
            "datePublished": date_iso,
            "description": summary[:160],
            "publisher": {"@type": "Organization", "name": brand},
            "mainEntityOfPage": f"{site_url}/posts/{slug}.html",
        }
        (POSTS_DIR / f"{slug}.html").write_text(
            render_page(
                title=f"{title} | {brand}",
                description=summary[:160],
                body_html=article_html,
                canonical=f"{site_url}/posts/{slug}.html",
                json_ld=article_ld,
                asset_prefix="../",
                og_type="article",
            ),
            encoding="utf-8",
        )
        sitemap_urls.append(f"{site_url}/posts/{slug}.html")

    # Build index.html
    feed_html = "\n".join(row_items) if row_items else ""
    index_body = f"""
  {render_navbar(cfg, home_href="index.html")}
  <header class="hero">
    <div class="container">
      <div class="hero-hud-row">
        <span class="hud-tag">LAB // EDITION 02</span>
        <span>CELLULAR COMIC ARCHIVE</span>
      </div>
      <div class="hero-center">
        <div class="logo-orbit">
          {render_logo_html(logo_uri, brand)}
        </div>
        <h1 class="hero-wordmark">Bio<span class="ment">Ment</span></h1>
        <p class="hero-brand-fa">{html.escape(tagline)}</p>
      </div>
    </div>
  </header>

  <main class="container feed-section" id="feed">
    <div class="toolbar">
      <div class="section-heading">
        <span class="live-dot"></span>
        <span>زیر میکروسکوپ</span>
        <span class="section-count">{len(posts_sorted)}</span>
      </div>
      <div class="search-box">
        <input id="searchInput" type="search" placeholder="جستجو در مطالب..." aria-label="جستجو">
      </div>
    </div>

    <div class="post-list">{feed_html}</div>
    <div class="empty-state" id="emptyState">مطلبی با این عبارت پیدا نشد.</div>
  </main>

  <footer class="site-footer container">
    {html.escape(brand)} — {html.escape(cfg.get("handle", "@bioment_lab"))}
  </footer>
"""
    org_ld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": brand,
        "url": site_url,
        "description": tagline,
    }
    (DIST_DIR / "index.html").write_text(
        render_page(
            title=f"{brand} | {tagline}",
            description=tagline,
            body_html=index_body,
            canonical=f"{site_url}/",
            json_ld=org_ld,
        ),
        encoding="utf-8",
    )

    # admin.html
    (DIST_DIR / "admin.html").write_text(render_admin_html(cfg), encoding="utf-8")

    # manifest.json
    manifest = {
        "name": brand,
        "short_name": brand,
        "start_url": "./index.html",
        "display": "standalone",
        "background_color": "#0b0d0b",
        "theme_color": "#b8f332",
        "description": tagline,
    }
    (DIST_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # sitemap.xml
    urls_xml = "\n".join(f"  <url><loc>{html.escape(u)}</loc></url>" for u in sitemap_urls)
    sitemap = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls_xml}\n</urlset>\n'
    (DIST_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    # robots.txt
    robots = f"User-agent: *\nAllow: /\nDisallow: /admin.html\nSitemap: {site_url}/sitemap.xml\n"
    (DIST_DIR / "robots.txt").write_text(robots, encoding="utf-8")

    print(f"[OK] Built comic edition into {DIST_DIR} ({len(posts_sorted)} posts).")


if __name__ == "__main__":
    build_site()
