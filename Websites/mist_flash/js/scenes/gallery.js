import { images, regions } from '../regions.js';
import { place } from '../stage.js';
import { state, awardKeyframe } from '../state.js';

const TRAIL_LIFE_MS = 600;
const FPS_WINDOW = 30;
const CANVAS_W = 720;
const CANVAS_H = 540;
const TRAIL_COLORS = ['#00f5ff', '#ff2bd6', '#9bff00'];

const FLYER_W = 640;
const FLYER_H = 320;
const SHIP_X = 160;
const SHIP_R = 8;
const GAP_H = 128;
const SCROLL_SPEED = 180;
const GRAVITY = 900;
const THRUST = 1400;
const FLYER_WIN_S = 30;

let activeSession = null;

function regionById(id) {
  return regions.gallery.find((region) => region.id === id);
}

function tunnelCenter(worldX) {
  return 160 + Math.sin(worldX * 0.0055) * 44 + Math.sin(worldX * 0.013) * 24;
}

function buildHeader() {
  const head = document.createElement('div');
  head.className = 'gallery-head';
  const title = document.createElement('span');
  title.className = 'gallery-title';
  title.textContent = "Neon Vector Studio '04";
  const fpsEl = document.createElement('span');
  fpsEl.className = 'gallery-fps';
  fpsEl.hidden = true;
  fpsEl.textContent = 'Frame: 0.0 ms';
  head.append(title, fpsEl);
  return { head, fpsEl };
}

function buildNav(onTab) {
  const nav = document.createElement('div');
  nav.className = 'gallery-nav';
  const tabs = [
    { key: 'home', label: 'Home' },
    { key: 'lab', label: 'Lab' },
    { key: 'options', label: 'Options' },
  ];
  for (const tab of tabs) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'gallery-btn';
    btn.dataset.tab = tab.key;
    btn.textContent = tab.label;
    btn.addEventListener('click', () => onTab(tab.key));
    nav.appendChild(btn);
  }
  return nav;
}

function buildHomePanel(onTab) {
  const panel = document.createElement('div');
  panel.className = 'gallery-panel';
  panel.dataset.view = 'home';

  const heading = document.createElement('h2');
  heading.textContent = 'Interactive Vector Showcase';
  const copy = document.createElement('p');
  copy.textContent = 'Pure timeline-free vector graphics, spring menus, and cursor trails.';

  const actions = document.createElement('div');
  actions.className = 'gallery-home-actions';
  for (const [tab, label] of [['lab', 'Enter Lab'], ['options', 'Open Options']]) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'gallery-btn';
    btn.textContent = label;
    btn.addEventListener('click', () => onTab(tab));
    actions.appendChild(btn);
  }

  panel.append(heading, copy, actions);
  return panel;
}

function drawFlyer(flyer) {
  const ctx = flyer.ctx;
  ctx.fillStyle = '#05070f';
  ctx.fillRect(0, 0, FLYER_W, FLYER_H);

  ctx.fillStyle = 'rgba(0, 245, 255, 0.16)';
  ctx.strokeStyle = '#00f5ff';
  ctx.lineWidth = 2;

  ctx.beginPath();
  ctx.moveTo(0, 0);
  for (let x = 0; x <= FLYER_W; x += 8) {
    ctx.lineTo(x, tunnelCenter(flyer.scrollX + x) - GAP_H / 2);
  }
  ctx.lineTo(FLYER_W, 0);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  ctx.beginPath();
  ctx.moveTo(0, FLYER_H);
  for (let x = 0; x <= FLYER_W; x += 8) {
    ctx.lineTo(x, tunnelCenter(flyer.scrollX + x) + GAP_H / 2);
  }
  ctx.lineTo(FLYER_W, FLYER_H);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = '#ff2bd6';
  ctx.beginPath();
  ctx.arc(SHIP_X, flyer.y, SHIP_R, 0, Math.PI * 2);
  ctx.fill();
}

function resetFlight(flyer, running) {
  flyer.running = running;
  flyer.time = 0;
  flyer.scrollX = 0;
  flyer.y = tunnelCenter(SHIP_X);
  flyer.vy = 0;
  flyer.timerEl.textContent = 't: 0.0 s';
  flyer.statusEl.textContent = '';
  drawFlyer(flyer);
}

function buildLabPanel() {
  const panel = document.createElement('div');
  panel.className = 'gallery-panel';
  panel.dataset.view = 'lab';

  const heading = document.createElement('h2');
  heading.textContent = 'Flyer';
  const stage = document.createElement('div');
  stage.className = 'gallery-lab-stage';

  const bar = document.createElement('div');
  bar.className = 'flyer-bar';
  const startBtn = document.createElement('button');
  startBtn.type = 'button';
  startBtn.className = 'gallery-btn flyer-start';
  startBtn.textContent = 'Start flight';
  const timerEl = document.createElement('span');
  timerEl.className = 'flyer-timer';
  const statusEl = document.createElement('span');
  statusEl.className = 'flyer-status';
  bar.append(startBtn, timerEl, statusEl);

  const canvas = document.createElement('canvas');
  canvas.className = 'flyer-canvas';
  canvas.width = FLYER_W;
  canvas.height = FLYER_H;

  const flyer = {
    canvas, ctx: canvas.getContext('2d'), startBtn, timerEl, statusEl,
    running: false, time: 0, scrollX: 0, y: tunnelCenter(SHIP_X), vy: 0,
    keyDown: false, pointerDown: false,
  };

  stage.append(bar, canvas);
  panel.append(heading, stage);
  resetFlight(flyer, false);
  return { panel, flyer };
}

function bindFlyerInputs(flyer) {
  const onPointerDown = () => { flyer.pointerDown = true; };
  const onPointerUp = () => { flyer.pointerDown = false; };
  const onKeyDown = (ev) => {
    if (ev.code !== 'Space' || !flyer.running) return;
    ev.preventDefault();
    flyer.keyDown = true;
  };
  const onKeyUp = (ev) => {
    if (ev.code === 'Space') flyer.keyDown = false;
  };

  flyer.startBtn.addEventListener('click', () => {
    flyer.startBtn.blur();
    resetFlight(flyer, true);
  });
  flyer.canvas.addEventListener('pointerdown', onPointerDown);
  window.addEventListener('pointerup', onPointerUp);
  window.addEventListener('pointercancel', onPointerUp);
  window.addEventListener('keydown', onKeyDown);
  window.addEventListener('keyup', onKeyUp);

  return () => {
    window.removeEventListener('pointerup', onPointerUp);
    window.removeEventListener('pointercancel', onPointerUp);
    window.removeEventListener('keydown', onKeyDown);
    window.removeEventListener('keyup', onKeyUp);
  };
}

function updateFlyer(flyer, dt) {
  if (!flyer.running) return;
  flyer.time += dt;
  if (flyer.time >= FLYER_WIN_S) {
    flyer.time = FLYER_WIN_S;
    flyer.running = false;
    flyer.timerEl.textContent = 't: 30.0 s';
    flyer.statusEl.textContent = 'Flight complete: 30 seconds!';
    drawFlyer(flyer);
    return;
  }

  const stepDt = Math.min(dt, 0.05);
  const accel = flyer.keyDown || flyer.pointerDown ? GRAVITY - THRUST : GRAVITY;
  flyer.vy += accel * stepDt;
  flyer.y += flyer.vy * stepDt;
  flyer.scrollX += SCROLL_SPEED * stepDt;

  const center = tunnelCenter(flyer.scrollX + SHIP_X);
  if (flyer.y - SHIP_R <= center - GAP_H / 2 || flyer.y + SHIP_R >= center + GAP_H / 2) {
    resetFlight(flyer, true);
    return;
  }
  flyer.timerEl.textContent = `t: ${flyer.time.toFixed(1)} s`;
  drawFlyer(flyer);
}

function buildOptionRow(opt, session) {
  const row = document.createElement('label');
  row.className = 'gallery-opt';
  const input = document.createElement('input');
  input.type = 'checkbox';
  input.dataset.opt = opt.key;
  if (opt.key === 'frametime') {
    input.addEventListener('change', () => {
      session.showFrameTime = input.checked;
      session.fpsEl.hidden = !input.checked;
      if (input.checked) awardKeyframe(2);
    });
  }
  const text = document.createElement('span');
  text.textContent = opt.label;
  row.append(input, text);
  return row;
}

function buildOptionsPanel(session) {
  const panel = document.createElement('div');
  panel.className = 'gallery-panel';
  panel.dataset.view = 'options';

  const heading = document.createElement('h2');
  heading.textContent = 'Options';
  panel.appendChild(heading);

  const options = [
    { key: 'quality', label: 'High quality' },
    { key: 'loop', label: 'Loop intro' },
    { key: 'frametime', label: 'Show frame time' },
  ];
  for (const opt of options) panel.appendChild(buildOptionRow(opt, session));
  return panel;
}

function openTab(session, tabName) {
  for (const [key, panel] of session.panels) {
    const active = key === tabName;
    panel.hidden = !active;
    panel.classList.toggle('open', active);
  }
}

function spawnTrail(session, ev) {
  if (state.reducedMotion) return;
  const rect = session.trailCanvas.getBoundingClientRect();
  if (!rect.width || !rect.height) return;
  const x = ((ev.clientX - rect.left) / rect.width) * CANVAS_W;
  const y = ((ev.clientY - rect.top) / rect.height) * CANVAS_H;
  for (let i = 0; i < 2; i += 1) {
    session.particles.push({
      x,
      y,
      vx: (Math.random() - 0.5) * 0.08,
      vy: (Math.random() - 0.5) * 0.08,
      age: 0,
      color: TRAIL_COLORS[Math.floor(Math.random() * TRAIL_COLORS.length)],
    });
  }
}

function updateTrail(session, dtMs) {
  const ctx = session.trailCtx;
  if (state.reducedMotion) {
    if (!session.particles.length && !session.trailDirty) return;
    session.particles.length = 0;
    ctx.clearRect(0, 0, CANVAS_W, CANVAS_H);
    session.trailDirty = false;
    return;
  }
  if (!session.particles.length && !session.trailDirty) return;

  ctx.clearRect(0, 0, CANVAS_W, CANVAS_H);
  const alive = [];
  for (const p of session.particles) {
    p.age += dtMs;
    if (p.age >= TRAIL_LIFE_MS) continue;
    p.x += p.vx * dtMs;
    p.y += p.vy * dtMs;
    ctx.globalAlpha = 1 - p.age / TRAIL_LIFE_MS;
    ctx.fillStyle = p.color;
    ctx.beginPath();
    ctx.arc(p.x, p.y, 4, 0, Math.PI * 2);
    ctx.fill();
    alive.push(p);
  }
  ctx.globalAlpha = 1;
  session.particles = alive;
  session.trailDirty = alive.length > 0;
}

function updateFps(session, dtMs) {
  session.deltas.push(dtMs);
  if (session.deltas.length > FPS_WINDOW) session.deltas.shift();
  if (!session.showFrameTime || !session.deltas.length) return;
  const sum = session.deltas.reduce((acc, v) => acc + v, 0);
  const avg = sum / session.deltas.length;
  session.fpsEl.textContent = `Frame: ${avg.toFixed(1)} ms`;
}

function tickGallery(session, now) {
  const dtMs = Math.max(0, now - session.lastNow);
  session.lastNow = now;
  updateFps(session, dtMs);
  updateTrail(session, dtMs);
  updateFlyer(session.flyer, dtMs / 1000);
  session.rafId = requestAnimationFrame((t) => tickGallery(session, t));
}

export function enter(stageEl) {
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.src = images.gallery;
  img.alt = 'Vector Gallery';

  const microsite = document.createElement('div');
  microsite.className = 'gallery-microsite';
  place(microsite, regionById('widget.microsite'));

  const { head, fpsEl } = buildHeader();
  const { panel: lab, flyer } = buildLabPanel();
  const session = {
    fpsEl, flyer, unbindFlyer: bindFlyerInputs(flyer),
    panels: new Map(), showFrameTime: false,
    deltas: [], particles: [], trailDirty: false,
    trailCanvas: null, trailCtx: null,
    lastNow: performance.now(), rafId: 0,
  };

  const nav = buildNav((tab) => openTab(session, tab));
  const body = document.createElement('div');
  body.className = 'gallery-body';
  const home = buildHomePanel((tab) => openTab(session, tab));
  const options = buildOptionsPanel(session);
  session.panels.set('home', home);
  session.panels.set('lab', lab);
  session.panels.set('options', options);
  body.append(home, lab, options);

  const canvas = document.createElement('canvas');
  canvas.className = 'gallery-trail';
  canvas.width = CANVAS_W;
  canvas.height = CANVAS_H;
  session.trailCanvas = canvas;
  session.trailCtx = canvas.getContext('2d');

  microsite.addEventListener('pointermove', (ev) => spawnTrail(session, ev));
  microsite.append(head, nav, body, canvas);

  activeSession = session;
  openTab(session, 'home');
  session.rafId = requestAnimationFrame((t) => tickGallery(session, t));
  stageEl.append(img, microsite);
}

export function leave() {
  if (!activeSession) return;
  cancelAnimationFrame(activeSession.rafId);
  activeSession.unbindFlyer();
  activeSession = null;
}
