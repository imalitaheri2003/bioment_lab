#!/usr/bin/env python3
"""
BioMent Static Site & SEO Generator — Deep Cellular Neon Edition (Clean Linear)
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
    "Telegram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M21.5 4.5L2.5 11.8l6.8 2.4 2.6 6.8 3.6-4.1 4.6 3.3 1.4-15.7z"/><path d="M9.3 14.2l8.2-6.7"/></svg>',
    "Instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>',
    "YouTube": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="5.5" width="19" height="13" rx="4"/><polygon points="10,9 15.5,12 10,15" fill="currentColor" stroke="none"/></svg>',
    "X": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4l16 16M20 4L4 20"/></svg>',
    "LinkedIn": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 11v5M8 8v.01M12 16v-5M16 16v-3a2 2 0 0 0-4 0"/></svg>',
}


def slugify(post_id: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(post_id)).strip("-").lower()
    return s or "post"


def load_json(path: Path, default):
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


BASE_CSS = """
:root {
  --bg: #030604;
  --bg-panel: rgba(5, 11, 7, 0.72);
  --bg-hover: rgba(98, 255, 46, 0.05);
  --hairline: rgba(255, 255, 255, 0.09);
  --hairline-green: rgba(98, 255, 46, 0.25);
  --neon: #62ff2e;
  --emerald: #10b981;
  --text: #f3f7f4;
  --text-muted: #8e9e95;
  --text-dim: #55635b;
  --max-w: 940px;
}

* { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; }
body {
  background-color: var(--bg);
  color: var(--text);
  font-family: 'Vazirmatn', system-ui, -apple-system, sans-serif;
  line-height: 1.75;
  -webkit-font-smoothing: antialiased;
  overflow-x: hidden;
  min-height: 100vh;
}
a { color: inherit; text-decoration: none; }

#cellCanvas {
  position: fixed;
  inset: 0;
  width: 100vw;
  height: 100vh;
  pointer-events: none;
  z-index: 0;
}

.lab-grid-overlay {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 1;
  background:
    radial-gradient(circle at 50% 24%, rgba(98, 255, 46, 0.05) 0%, rgba(3, 6, 4, 0.35) 38%, rgba(3, 6, 4, 0.78) 100%);
}

.container {
  position: relative;
  z-index: 2;
  max-width: var(--max-w);
  margin: 0 auto;
  padding: 0 24px;
}

.navbar {
  position: sticky;
  top: 0;
  z-index: 50;
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  background: rgba(3, 6, 4, 0.78);
  border-bottom: 1px solid var(--hairline);
}
.navbar-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  gap: 16px;
}
.nav-links {
  display: flex;
  align-items: center;
  gap: 22px;
  font-size: 0.85rem;
  color: var(--text-muted);
}
.nav-links a { transition: color 0.18s ease; }
.nav-links a:hover { color: var(--neon); }

.social-cluster {
  display: flex;
  align-items: center;
  gap: 10px;
}
.handle-badge {
  font-size: 0.82rem;
  font-weight: 500;
  color: var(--text);
  opacity: 0.88;
  padding-inline-start: 4px;
  direction: ltr;
}
.social-icons { display: flex; align-items: center; gap: 6px; }
.social-btn {
  width: 30px;
  height: 30px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 999px;
  color: var(--text-muted);
  border: 1px solid var(--hairline);
  transition: all 0.2s ease;
}
.social-btn svg { width: 14px; height: 14px; }
.social-btn:hover {
  color: var(--neon);
  border-color: var(--neon);
  background: rgba(98, 255, 46, 0.08);
  transform: translateY(-1px);
}

/* هدر با فاصله تنفس کافی از بخش مطالب */
.hero {
  position: relative;
  padding: 74px 0 78px;
  border-bottom: 1px solid var(--hairline);
}
.hero-hud-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 0.72rem;
  letter-spacing: 0.08em;
  color: var(--text-dim);
  margin-bottom: 32px;
  direction: ltr;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}
.hud-tag {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}
.hud-tag::before {
  content: '';
  width: 18px;
  height: 1px;
  background: var(--hairline-green);
}

.hero-center {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 12px;
}
.logo-orbit {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 6px;
}
.bioment-transparent-img {
  display: block;
  width: 158px;
  height: auto;
  filter: drop-shadow(0 0 26px rgba(98, 255, 46, 0.28));
  animation: breatheCell 6s ease-in-out infinite;
}
@keyframes breatheCell {
  0%, 100% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-4px) scale(1.02); }
}

.hero-wordmark {
  font-size: clamp(2.1rem, 4.5vw, 2.9rem);
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1.15;
}
.hero-wordmark .ment {
  color: var(--neon);
  text-shadow: 0 0 26px rgba(98, 255, 46, 0.25);
}
.hero-brand-fa {
  font-size: 1rem;
  font-weight: 400;
  color: var(--text-muted);
  max-width: 540px;
}

/* بخش یکپارچه «زیر میکروسکوپ» */
.feed-section {
  padding: 58px 0 88px;
}
.toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding-bottom: 20px;
}
.section-heading {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--text);
}
.live-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--neon);
  box-shadow: 0 0 12px var(--neon);
  animation: pulseDot 2.4s ease-in-out infinite;
}
@keyframes pulseDot {
  0%, 100% { opacity: 0.65; transform: scale(0.92); }
  50% { opacity: 1; transform: scale(1.15); }
}
.section-count {
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--neon);
  background: rgba(98, 255, 46, 0.08);
  border: 1px solid var(--hairline-green);
  padding: 1px 9px;
  border-radius: 999px;
}

.search-box { position: relative; flex: 1 1 220px; max-width: 280px; }
.search-box input {
  width: 100%;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--hairline);
  color: var(--text);
  font-family: inherit;
  font-size: 0.84rem;
  padding: 8px 16px;
  border-radius: 999px;
  outline: none;
  transition: border-color 0.2s ease, background 0.2s ease;
}
.search-box input:focus {
  border-color: var(--neon);
  background: rgba(98, 255, 46, 0.04);
}
.search-box input::placeholder { color: var(--text-dim); }

.post-list {
  border-top: 1px solid var(--hairline);
}
.post-row {
  display: grid;
  grid-template-columns: 64px 1fr auto;
  align-items: center;
  gap: 20px;
  padding: 24px 14px;
  border-bottom: 1px solid var(--hairline);
  transition: background 0.2s ease, padding-inline 0.2s ease, border-color 0.2s ease;
}
.post-row:hover {
  background: var(--bg-hover);
  border-bottom-color: var(--hairline-green);
  padding-inline: 20px;
}
.row-index {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--text-dim);
  direction: ltr;
  text-align: center;
  transition: color 0.2s ease;
}
.post-row:hover .row-index { color: var(--neon); }

.row-content { min-width: 0; }
.row-top-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  font-size: 0.76rem;
  color: var(--text-muted);
  margin-bottom: 6px;
}
.pill {
  padding: 2px 10px;
  border-radius: 999px;
  background: rgba(98, 255, 46, 0.08);
  color: var(--neon);
  border: 1px solid var(--hairline-green);
  font-weight: 600;
  font-size: 0.72rem;
}
.pill.analysis {
  background: rgba(255, 255, 255, 0.06);
  color: var(--text);
  border-color: var(--hairline);
}
.row-content h3 {
  font-size: 1.06rem;
  font-weight: 700;
  line-height: 1.5;
  margin-bottom: 5px;
  transition: color 0.2s ease;
}
.post-row:hover .row-content h3 { color: var(--neon); }
.row-content p {
  font-size: 0.88rem;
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
  padding: 8px 17px;
  border-radius: 999px;
  border: 1px solid var(--hairline-green);
  color: var(--neon);
  font-size: 0.82rem;
  font-weight: 600;
  white-space: nowrap;
  transition: all 0.2s ease;
}
.post-row:hover .outline-cta {
  background: var(--neon);
  color: #030604;
  border-color: var(--neon);
}

.article-wrap {
  max-width: 760px;
  margin: 56px auto 76px;
  padding: 36px 28px;
  background: var(--bg-panel);
  backdrop-filter: blur(16px);
  border: 1px solid var(--hairline);
  border-top-color: var(--hairline-green);
  border-radius: 18px;
}
.back-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--neon);
  font-size: 0.86rem;
  font-weight: 600;
  margin-bottom: 22px;
}
.article-wrap h1 { font-size: clamp(1.5rem, 3vw, 2.1rem); line-height: 1.4; margin-bottom: 16px; }
.article-body { color: #dce4df; font-size: 1.02rem; white-space: pre-line; margin: 24px 0 32px; }
.source-box {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 16px 20px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--hairline);
  font-size: 0.88rem;
}
.btn-primary {
  display: inline-flex;
  align-items: center;
  padding: 8px 18px;
  border-radius: 999px;
  background: var(--neon);
  color: #030604;
  font-weight: 700;
  font-size: 0.84rem;
}
.empty-state { text-align: center; padding: 48px 20px; color: var(--text-muted); display: none; }

@media (prefers-reduced-motion: reduce) {
  .bioment-transparent-img, .live-dot { animation: none; }
}

@media (max-width: 720px) {
  .nav-links { display: none; }
  .navbar-inner { justify-content: center; }
  .hero { padding: 54px 0 58px; }
  .feed-section { padding: 42px 0 68px; }
  .post-row { grid-template-columns: 1fr; gap: 12px; padding: 18px 8px; }
  .row-index { text-align: right; }
  .hero-hud-row { font-size: 0.65rem; }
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

// ۲) بوم زنده المان‌های کاملاً قابل تشخیص زیست‌شناسی (DNA، نورون، سلول با اندامک، ویروس، باکتری)
const canvas = document.getElementById('cellCanvas');
if (canvas) {
  const ctx = canvas.getContext('2d');
  const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let w = 0, h = 0, rafId = null, t = 0;
  const mouse = { x: 0.5, y: 0.5, tx: 0.5, ty: 0.5 };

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

  // چیدمان متعادل در سمت چپ و راست تا مرکز زیر لوگو کاملاً تمیز بماند
  const bioSpecs = [
    { kind: 'dna', side: 'left', xF: 0.11, yF: 0.24, r: 34, angle: -0.42 },
    { kind: 'neuron', side: 'right', xF: 0.87, yF: 0.23, r: 36, angle: 0.2 },
    { kind: 'cell', side: 'left', xF: 0.15, yF: 0.58, r: 38, angle: 0.1 },
    { kind: 'virus', side: 'right', xF: 0.85, yF: 0.56, r: 29, angle: -0.25 },
    { kind: 'bacterium', side: 'left', xF: 0.09, yF: 0.84, r: 30, angle: 0.35 },
    { kind: 'dna', side: 'right', xF: 0.90, yF: 0.83, r: 30, angle: 0.48 },
    { kind: 'cell', side: 'right', xF: 0.77, yF: 0.39, r: 24, angle: -0.15 },
    { kind: 'virus', side: 'left', xF: 0.22, yF: 0.38, r: 22, angle: 0.3 }
  ];

  const items = bioSpecs.map((sp, i) => ({
    x: sp.xF * w,
    y: sp.yF * h,
    vx: (Math.random() - 0.5) * 0.18,
    vy: (Math.random() - 0.5) * 0.18,
    r: sp.r,
    kind: sp.kind,
    angle: sp.angle,
    spin: (Math.random() - 0.5) * 0.0022,
    phase: i * 1.1,
    alpha: i < 6 ? 0.32 : 0.20
  }));

  function drawBioItem(item, cx, cy) {
    const s = item.r;
    const pulse = 1 + Math.sin(t * 0.018 + item.phase) * 0.035;
    const rad = s * pulse;

    // هاله نئونی ملایم پشت هر المان زیستی
    const glow = ctx.createRadialGradient(cx, cy, rad * 0.1, cx, cy, rad * 1.55);
    glow.addColorStop(0, `rgba(98, 255, 46, ${item.alpha * 0.35})`);
    glow.addColorStop(0.55, `rgba(16, 185, 129, ${item.alpha * 0.14})`);
    glow.addColorStop(1, 'rgba(3, 6, 4, 0)');
    ctx.fillStyle = glow;
    ctx.beginPath();
    ctx.arc(cx, cy, rad * 1.55, 0, Math.PI * 2);
    ctx.fill();

    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(item.angle);
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    const neon = `rgba(98, 255, 46, ${item.alpha + 0.16})`;
    const emerald = `rgba(16, 185, 129, ${item.alpha + 0.1})`;
    const white = `rgba(243, 247, 244, ${item.alpha * 0.95})`;

    if (item.kind === 'dna') {
      // مارپیچ دوتایی DNA کاملاً واضح با پله‌های جفت‌باز
      const len = rad * 1.65;
      const amp = rad * 0.42;
      ctx.lineWidth = 2.0;
      for (let dir = -1; dir <= 1; dir += 2) {
        ctx.strokeStyle = dir === 1 ? neon : white;
        ctx.beginPath();
        for (let x = -len; x <= len; x += 4) {
          const y = Math.sin(x * 0.11 + t * 0.025) * amp * dir;
          if (x === -len) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      ctx.strokeStyle = emerald;
      ctx.lineWidth = 1.3;
      for (let x = -len + 8; x <= len - 8; x += 11) {
        const y = Math.sin(x * 0.11 + t * 0.025) * amp;
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(x, -y);
        ctx.stroke();
      }
    } else if (item.kind === 'cell') {
      // سلول زیستی با غشا، هسته، هستک و میتوکندری
      ctx.strokeStyle = white;
      ctx.fillStyle = `rgba(16, 185, 129, ${item.alpha * 0.25})`;
      ctx.lineWidth = 1.7;
      ctx.beginPath();
      for (let i = 0; i <= 36; i++) {
        const a = (i / 36) * Math.PI * 2;
        const rWob = rad + Math.sin(a * 4 + t * 0.02 + item.phase) * (rad * 0.05);
        const px = Math.cos(a) * rWob, py = Math.sin(a) * rWob;
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      // هسته و هستک
      ctx.fillStyle = `rgba(98, 255, 46, ${item.alpha * 0.55})`;
      ctx.strokeStyle = neon;
      ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.arc(rad * 0.1, -rad * 0.06, rad * 0.35, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = neon;
      ctx.beginPath(); ctx.arc(rad * 0.14, -rad * 0.08, rad * 0.12, 0, Math.PI * 2); ctx.fill();

      // اندامک‌های بیضی داخل سیتوپلاسم
      ctx.strokeStyle = emerald;
      ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.ellipse(-rad * 0.46, rad * 0.28, rad * 0.18, rad * 0.09, 0.5, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(-rad * 0.35, -rad * 0.42, rad * 0.14, rad * 0.08, -0.4, 0, Math.PI * 2); ctx.stroke();
    } else if (item.kind === 'neuron') {
      // یاخته عصبی با جسم سلولی، هسته، دندریت‌ها و آکسون بلند
      ctx.strokeStyle = neon;
      ctx.lineWidth = 1.5;
      // دندریت‌های شاخه‌دار
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2 + 0.3;
        if (Math.abs(a - Math.PI) < 0.45) continue;
        const x1 = Math.cos(a) * rad * 0.38;
        const y1 = Math.sin(a) * rad * 0.38;
        const x2 = Math.cos(a) * rad * 1.15;
        const y2 = Math.sin(a) * rad * 1.15;
        ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(x2, y2); ctx.lineTo(x2 + Math.cos(a + 0.4) * rad * 0.35, y2 + Math.sin(a + 0.4) * rad * 0.35); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(x2, y2); ctx.lineTo(x2 + Math.cos(a - 0.4) * rad * 0.35, y2 + Math.sin(a - 0.4) * rad * 0.35); ctx.stroke();
      }
      // آکسون و غلاف میلین
      ctx.strokeStyle = white;
      ctx.lineWidth = 1.7;
      ctx.beginPath(); ctx.moveTo(-rad * 0.4, 0); ctx.lineTo(-rad * 1.85, rad * 0.15); ctx.stroke();
      ctx.fillStyle = `rgba(98, 255, 46, ${item.alpha * 0.45})`;
      drawCapsule(ctx, -rad * 0.95, -rad * 0.08, rad * 0.38, rad * 0.18, 4); ctx.fill();
      drawCapsule(ctx, -rad * 1.48, -rad * 0.04, rad * 0.38, rad * 0.18, 4); ctx.fill();

      // جسم سلولی و هسته
      ctx.fillStyle = `rgba(16, 185, 129, ${item.alpha * 0.45})`;
      ctx.strokeStyle = white;
      ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.arc(0, 0, rad * 0.42, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = neon;
      ctx.beginPath(); ctx.arc(0, 0, rad * 0.18, 0, Math.PI * 2); ctx.fill();
    } else if (item.kind === 'virus') {
      // ویروس کروی با شاخک‌های پروتئینی مشخص
      ctx.strokeStyle = neon;
      ctx.fillStyle = `rgba(98, 255, 46, ${item.alpha * 0.18})`;
      ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.arc(0, 0, rad * 0.56, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      for (let i = 0; i < 10; i++) {
        const a = (i * Math.PI * 2) / 10;
        const x1 = Math.cos(a) * rad * 0.56;
        const y1 = Math.sin(a) * rad * 0.56;
        const x2 = Math.cos(a) * rad * 0.95;
        const y2 = Math.sin(a) * rad * 0.95;
        ctx.strokeStyle = white;
        ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
        ctx.fillStyle = neon;
        ctx.beginPath(); ctx.arc(x2, y2, 3.0, 0, Math.PI * 2); ctx.fill();
      }
      ctx.strokeStyle = white;
      ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.arc(0, 0, rad * 0.25, 0, Math.PI * 1.4); ctx.stroke();
    } else {
      // باکتری کپسولی با پیلی و تاژک‌های موج‌دار
      ctx.strokeStyle = white;
      ctx.fillStyle = `rgba(16, 185, 129, ${item.alpha * 0.22})`;
      ctx.lineWidth = 1.6;
      drawCapsule(ctx, -rad * 0.72, -rad * 0.34, rad * 1.44, rad * 0.68, rad * 0.34);
      ctx.fill();
      ctx.stroke();

      ctx.strokeStyle = neon;
      ctx.lineWidth = 1.3;
      for (let fx of [-rad * 0.34, 0, rad * 0.34]) {
        ctx.beginPath(); ctx.moveTo(fx, -rad * 0.34); ctx.lineTo(fx, -rad * 0.52); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(fx, rad * 0.34); ctx.lineTo(fx, rad * 0.52); ctx.stroke();
      }
      // تاژک موج‌دار
      ctx.beginPath();
      ctx.moveTo(-rad * 0.72, -rad * 0.08);
      ctx.quadraticCurveTo(-rad * 1.15, -rad * 0.38, -rad * 1.5, -rad * 0.04);
      ctx.moveTo(-rad * 0.72, rad * 0.1);
      ctx.quadraticCurveTo(-rad * 1.1, rad * 0.42, -rad * 1.45, rad * 0.18);
      ctx.stroke();
    }

    ctx.restore();
  }

  function drawFrame(animate) {
    if (animate) t++;
    mouse.x += (mouse.tx - mouse.x) * 0.05;
    mouse.y += (mouse.ty - mouse.y) * 0.05;

    ctx.clearRect(0, 0, w, h);

    const heroClearX = w * 0.5;
    const heroClearY = h * 0.26;
    const clearRadius = Math.min(w, h) * 0.28;

    items.forEach((item, idx) => {
      if (animate) {
        const dx = item.x - heroClearX;
        const dy = item.y - heroClearY;
        const dist = Math.hypot(dx, dy);
        if (dist < clearRadius && dist > 1) {
          item.vx += (dx / dist) * 0.02;
          item.vy += (dy / dist) * 0.015;
        }
        item.vx = Math.max(-0.28, Math.min(0.28, item.vx));
        item.vy = Math.max(-0.28, Math.min(0.28, item.vy));

        item.x += item.vx;
        item.y += item.vy;
        item.angle += item.spin;

        const pad = item.r * 2.0;
        if (item.x < -pad) item.x = w + pad;
        if (item.x > w + pad) item.x = -pad;
        if (item.y < -pad) item.y = h + pad;
        if (item.y > h + pad) item.y = -pad;
      }

      const parallax = ((idx % 3) + 1) * 14;
      const px = item.x + (mouse.x - 0.5) * -parallax;
      const py = item.y + (mouse.y - 0.5) * -parallax;
      drawBioItem(item, px, py);
    });
  }

  function tick() {
    if (!document.hidden) {
      drawFrame(true);
    }
    rafId = requestAnimationFrame(tick);
  }

  if (reduceMotion) {
    drawFrame(false);
  } else {
    document.addEventListener('visibilitychange', () => {
      if (document.hidden && rafId !== null) {
        cancelAnimationFrame(rafId);
        rafId = null;
      } else if (!document.hidden && rafId === null) {
        tick();
      }
    });
    tick();
  }
}
"""


def resolve_og_image(cfg: dict) -> str:
    explicit = cfg.get("og_image", "").strip()
    if explicit:
        return explicit
    site_url = cfg.get("site_url", "").rstrip("/")
    logo_rel = cfg.get("logo_image", "assets/logo_transparent.png").strip().lstrip("/")
    if site_url and logo_rel:
        return f"{site_url}/{logo_rel}"
    return ""


def render_wordmark_html(brand_name: str) -> str:
    if brand_name == "BioMent":
        return 'Bio<span class="ment">Ment</span>'
    return html.escape(brand_name)


def render_navbar(cfg: dict, root_prefix: str = "") -> str:
    nav_html = []
    for item in cfg.get("nav_links", []):
        href = item["href"]
        if root_prefix and href.startswith("#"):
            href = f"{root_prefix}index.html{href}"
        nav_html.append(f'<a href="{html.escape(href)}">{html.escape(item["label"])}</a>')

    icons_html = []
    for soc in cfg.get("socials", []):
        svg = SOCIAL_ICONS.get(soc["name"], "")
        icons_html.append(
            f'<a href="{html.escape(soc["url"])}" target="_blank" rel="noopener" '
            f'class="social-btn" aria-label="{html.escape(soc["name"])}" title="{html.escape(soc["name"])}">{svg}</a>'
        )

    handle = cfg.get("handle", "@bioment_lab")
    return f"""
<header class="navbar">
  <div class="container navbar-inner">
    <nav class="nav-links">
      {''.join(nav_html)}
    </nav>
    <div class="social-cluster">
      <div class="social-icons">
        {''.join(icons_html)}
      </div>
      <span class="handle-badge">{html.escape(handle)}</span>
    </div>
  </div>
</header>"""


def render_page_shell(
    title: str,
    description: str,
    body_html: str,
    cfg: dict,
    canonical: str = "",
    json_ld: str = "",
    root_prefix: str = "",
    inline_assets: bool = False,
    og_type: str = "website",
) -> str:
    head_extra = f'<link rel="canonical" href="{html.escape(canonical)}">\n' if canonical else ""
    og_image = resolve_og_image(cfg)
    if og_image:
        head_extra += (
            f'<meta property="og:image" content="{html.escape(og_image)}">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="twitter:image" content="{html.escape(og_image)}">\n'
        )
    if json_ld:
        head_extra += f'<script type="application/ld+json">{json_ld}</script>\n'
    manifest_link = f'<link rel="manifest" href="{root_prefix}manifest.json">' if not inline_assets else ""
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#030604">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(description)}">
  <meta property="og:type" content="{html.escape(og_type)}">
  {manifest_link}
  {head_extra}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  <style>{BASE_CSS}</style>
</head>
<body id="top">
  <canvas id="cellCanvas"></canvas>
  <div class="lab-grid-overlay"></div>
  {render_navbar(cfg, root_prefix=root_prefix)}
  <main class="container">
    {body_html}
  </main>
  <script>{APP_JS}</script>
</body>
</html>"""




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
      --bg: #030604;
      --surface: rgba(9, 16, 12, 0.9);
      --hairline: rgba(255, 255, 255, 0.1);
      --hairline-green: rgba(98, 255, 46, 0.28);
      --neon: #62ff2e;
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


def build(inline_preview_path: Path | None = None):
    cfg = load_json(CONFIG_PATH, {})
    posts = load_json(ARCHIVE_PATH, [])
    posts = sorted(posts, key=lambda x: x.get("date_iso", ""), reverse=True)

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    logo_rel = cfg.get("logo_image", "assets/logo_transparent.png").strip()
    if logo_rel and (ROOT / logo_rel).exists():
        dest_logo = DIST_DIR / logo_rel
        dest_logo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / logo_rel, dest_logo)

    sitemap_urls = [cfg.get("site_url", "").rstrip("/") + "/"]
    for p in posts:
        slug = slugify(p.get("id", p.get("title", "post")))
        p["_slug"] = slug
        canonical = f"{cfg.get('site_url', '').rstrip('/')}/posts/{slug}.html"
        sitemap_urls.append(canonical)

        kind_label = "مقاله‌خوانی" if p.get("type") == "analysis" else "تازه‌ها"
        ld = json.dumps({
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": p.get("title", ""),
            "description": p.get("summary", ""),
            "datePublished": p.get("date_iso", ""),
            "publisher": {"@type": "Organization", "name": cfg.get("brand_name", "BioMent")},
            "mainEntityOfPage": canonical,
        }, ensure_ascii=False)

        article_html = f"""
        <article class="article-wrap">
          <a href="../index.html" class="back-link">→ بازگشت به صفحه اصلی</a>
          <div class="card-meta" style="display:flex; justify-content:space-between; margin-bottom:14px; font-size:0.82rem; color:var(--text-muted);">
            <span class="pill {'analysis' if p.get('type') == 'analysis' else ''}">{kind_label}{(' • ' + html.escape(p.get('hashtag', ''))) if p.get('hashtag') else ''}</span>
            <span>{html.escape(p.get('date_jalali', ''))}</span>
          </div>
          <h1>{html.escape(p.get('title', ''))}</h1>
          <div class="article-body">{html.escape(p.get('body', p.get('summary', '')))}</div>
          <div class="source-box">
            <span>منبع: <strong>{html.escape(p.get('source_name', 'منبع اصلی'))}</strong></span>
            <div style="display:flex; gap:10px; flex-wrap:wrap;">
              {(f'<a href="{html.escape(p["youtube_url"])}" target="_blank" rel="noopener" class="btn-primary">تماشای ویدیو در یوتیوب</a>') if p.get('youtube_url') else ''}
              <a href="{html.escape(p.get('source_url', '#'))}" target="_blank" rel="noopener" class="btn-primary">مطالعه منبع اصلی</a>
            </div>
          </div>
        </article>"""

        full_post_page = render_page_shell(
            title=f"{p.get('title', '')} | {cfg.get('brand_name', 'BioMent')}",
            description=p.get("summary", ""),
            body_html=article_html,
            cfg=cfg,
            canonical=canonical,
            json_ld=ld,
            root_prefix="../",
            og_type="article",
        )
        (POSTS_DIR / f"{slug}.html").write_text(full_post_page, encoding="utf-8")

    def build_index_html(inline_logo: bool = False) -> str:
        logo_rel = cfg.get("logo_image", "assets/logo_transparent.png").strip()
        logo_src = logo_rel
        if inline_logo and logo_rel and (ROOT / logo_rel).exists():
            b64 = base64.b64encode((ROOT / logo_rel).read_bytes()).decode("ascii")
            logo_src = f"data:image/png;base64,{b64}"

        rows_html = []
        for idx, p in enumerate(posts, start=1):
            ptype = p.get("type", "news")
            kind_label = "مقاله‌خوانی" if ptype == "analysis" else "تازه‌ها"
            pill_cls = "pill analysis" if ptype == "analysis" else "pill"
            rows_html.append(f"""
            <a href="posts/{p['_slug']}.html" class="post-row" data-type="{html.escape(ptype)}">
              <span class="row-index">{idx:02d}</span>
              <div class="row-content">
                <div class="row-top-meta">
                  <span class="{pill_cls}">{kind_label}{(' • ' + html.escape(p.get('hashtag', ''))) if p.get('hashtag') else ''}</span>
                  <span>{html.escape(p.get('date_jalali', ''))}</span>
                  <span>• {html.escape(p.get('source_name', ''))}</span>
                </div>
                <h3>{html.escape(p.get('title', ''))}</h3>
                <p>{html.escape(p.get('summary', ''))}</p>
              </div>
              <span class="outline-cta">مشاهده ←</span>
            </a>""")

        brand_name = cfg.get("brand_name", "BioMent")
        tagline = cfg.get("hero_description") or "سفری به تازه‌های بیوتکنولوژی و دنیای زیست‌شناسی"
        tagline_html = f'<p class="hero-brand-fa">{html.escape(tagline)}</p>' if tagline else ""

        index_body = f"""
        <section class="hero">
          <div class="hero-hud-row">
            <span class="hud-tag">CELLULAR // ACTIVE</span>
            <span class="hud-tag">NEURAL // SYNC</span>
          </div>
          <div class="hero-center">
            <div class="logo-orbit">
              <img src="{html.escape(logo_src)}" alt="{html.escape(brand_name)}" class="bioment-transparent-img">
            </div>
            <h1 class="hero-wordmark">{render_wordmark_html(brand_name)}</h1>
            {tagline_html}
          </div>
        </section>

        <section id="feed" class="feed-section">
          <div class="toolbar">
            <h2 class="section-heading">
              <span class="live-dot"></span>
              <span>زیر میکروسکوپ</span>
              <span class="section-count">{len(posts)}</span>
            </h2>
            <div class="search-box">
              <input id="searchInput" type="search" placeholder="جستجو در مطالب...">
            </div>
          </div>

          <div class="post-list">
            {''.join(rows_html)}
          </div>
          <div id="emptyState" class="empty-state">موردی پیدا نشد.</div>
        </section>
        """

        return render_page_shell(
            title=f"{brand_name} | {cfg.get('brand_fa', 'بایومنت')}",
            description=tagline,
            body_html=index_body,
            cfg=cfg,
            canonical=cfg.get("site_url", "").rstrip("/") + "/",
            inline_assets=inline_logo,
        )

    (DIST_DIR / "index.html").write_text(build_index_html(inline_logo=False), encoding="utf-8")
    (DIST_DIR / "admin.html").write_text(render_admin_html(cfg), encoding="utf-8")
    if inline_preview_path:
        inline_preview_path.parent.mkdir(parents=True, exist_ok=True)
        inline_preview_path.write_text(build_index_html(inline_logo=True), encoding="utf-8")

    manifest = {
        "name": f"{cfg.get('brand_name', 'BioMent')} | {cfg.get('brand_fa', 'بایومنت')}",
        "short_name": cfg.get("brand_name", "BioMent"),
        "start_url": "/index.html",
        "display": "standalone",
        "background_color": "#030604",
        "theme_color": "#030604",
        "description": cfg.get("hero_description", "سفری به تازه‌های بیوتکنولوژی و دنیای زیست‌شناسی"),
        "dir": "rtl",
        "lang": "fa"
    }
    (DIST_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    urls_xml = "\n".join(f"  <url><loc>{html.escape(u)}</loc></url>" for u in sitemap_urls)
    sitemap = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls_xml}\n</urlset>\n'
    (DIST_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (DIST_DIR / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nDisallow: /admin.html\nSitemap: {cfg.get('site_url', '').rstrip('/')}/sitemap.xml\n",
        encoding="utf-8"
    )
    print(f"Built {len(posts)} posts into {DIST_DIR}")


if __name__ == "__main__":
    import sys
    preview = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    build(inline_preview_path=preview)
