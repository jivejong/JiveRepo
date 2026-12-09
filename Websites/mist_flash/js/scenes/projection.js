import { images, regions } from '../regions.js';
import { place } from '../stage.js';
import { awardKeyframe, addFail } from '../state.js';

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const TARGET_INDEX = 84;
const STAGE1_INDEX = 27;
const STEP_MS = 120;
const MOVE_MS = 3000;
const STALL_MS = 1200;
let stopActiveGame = null;
const BUILDINGS = [
  [0, 56, 86], [54, 72, 108], [122, 48, 78], [166, 62, 98],
  [224, 52, 84], [272, 74, 112], [342, 58, 92], [396, 84, 104],
];

function formatMonth(index) {
  return `${MONTHS[index % 12]} ${2008 + Math.floor(index / 12)}`;
}

function regionById(id) {
  return regions.projection.find((region) => region.id === id);
}

function drawWindows(ctx, bx, bw, bh, horizon, i) {
  ctx.fillStyle = '#d9b56b';
  for (let wy = horizon - bh + 10; wy < horizon - 14; wy += 18) {
    for (let wx = bx + 8; wx < bx + bw - 10; wx += 16) {
      if ((wx + wy + i) % 3 === 0) ctx.fillRect(wx, wy, 6, 8);
    }
  }
}

function drawSkylineAndRain(ctx, w, h, i) {
  const horizon = Math.round(h * 0.72);
  const sky = ctx.createLinearGradient(0, 0, 0, horizon);
  sky.addColorStop(0, '#09111a');
  sky.addColorStop(1, '#1a2d3d');
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, w, horizon);

  for (const [bx, bw, bh] of BUILDINGS) {
    ctx.fillStyle = '#0b131b';
    ctx.fillRect(bx, horizon - bh, bw, bh);
    drawWindows(ctx, bx, bw, bh, horizon, i);
  }

  ctx.fillStyle = '#121922';
  ctx.fillRect(0, horizon, w, h - horizon);
  ctx.strokeStyle = 'rgba(180, 215, 240, 0.32)';
  ctx.lineWidth = 1;
  ctx.beginPath();
  for (let r = 0; r < 42; r++) {
    const rx = ((r * 53 + i * 19) % (w + 30)) - 15;
    const ry = (r * 37 + i * 29) % h;
    ctx.moveTo(rx, ry);
    ctx.lineTo(rx - 5, ry + 14);
  }
  ctx.stroke();
}

export function drawFrame(ctx, i) {
  const { width: w, height: h } = ctx.canvas;
  ctx.clearRect(0, 0, w, h);
  drawSkylineAndRain(ctx, w, h, i);

  const ballX = (((i * 37) % 96) / 96) * (w - 28) + 14;
  const bounce = Math.abs(Math.sin(i * 0.6));
  const ballY = h * 0.74 - bounce * (h * 0.48);

  ctx.fillStyle = 'rgba(242, 184, 75, 0.28)';
  ctx.beginPath();
  ctx.ellipse(ballX, h * 0.84, 14 - bounce * 4, 4, 0, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = '#f2b84b';
  ctx.beginPath();
  ctx.arc(ballX, ballY, 10, 0, Math.PI * 2);
  ctx.fill();
}

function buildPluginChrome() {
  const titlebar = document.createElement('div');
  titlebar.className = 'plugin-titlebar';
  const title = document.createElement('span');
  title.textContent = 'Plugin Player 9';
  const winBtns = document.createElement('span');
  winBtns.className = 'plugin-winbtns';
  winBtns.textContent = '_ □ ×';
  titlebar.append(title, winBtns);

  const toolbar = document.createElement('div');
  toolbar.className = 'plugin-toolbar';
  for (const item of ['File', 'View', 'Help']) {
    const span = document.createElement('span');
    span.textContent = item;
    toolbar.appendChild(span);
  }
  return { titlebar, toolbar };
}

function buildSpinner() {
  const spinner = document.createElement('div');
  spinner.className = 'plugin-spinner';
  for (let d = 0; d < 8; d++) {
    const dot = document.createElement('span');
    dot.style.setProperty('--deg', `${d * 45}deg`);
    dot.style.opacity = String(0.25 + (d / 7) * 0.75);
    spinner.appendChild(dot);
  }
  return spinner;
}

function buildBars() {
  const pluginBar = document.createElement('div');
  pluginBar.className = 'plugin-bar';
  const pIcons = document.createElement('span');
  pIcons.textContent = '▶  ■';
  const pTrack = document.createElement('div');
  pTrack.className = 'plugin-track';
  const pluginFill = document.createElement('div');
  pluginFill.className = 'plugin-progress-fill';
  pTrack.appendChild(pluginFill);
  const pVol = document.createElement('span');
  pVol.textContent = '🔊';
  pluginBar.append(pIcons, pTrack, pVol);

  const nativeBar = document.createElement('div');
  nativeBar.className = 'native-bar';
  const nPlay = document.createElement('span');
  nPlay.textContent = '▶';
  const nTrack = document.createElement('div');
  nTrack.className = 'native-track';
  const nativeFill = document.createElement('div');
  nativeFill.className = 'native-progress-fill';
  nTrack.appendChild(nativeFill);
  const nVol = document.createElement('span');
  nVol.textContent = '🔊';
  nativeBar.append(nPlay, nTrack, nVol);

  return { pluginBar, pluginFill, nativeBar, nativeFill };
}

function buildPlayerDom() {
  const player = document.createElement('div');
  player.className = 'projection-player';
  player.dataset.era = 'plugin';
  place(player, regionById('widget.player'));

  const { titlebar, toolbar } = buildPluginChrome();
  const viewport = document.createElement('div');
  viewport.className = 'player-viewport';

  const canvas = document.createElement('canvas');
  canvas.className = 'player-canvas';
  canvas.width = 480;
  canvas.height = 240;

  const caption = document.createElement('span');
  caption.className = 'player-caption';
  const message = document.createElement('p');
  message.className = 'projection-message';

  const { pluginBar, pluginFill, nativeBar, nativeFill } = buildBars();
  viewport.append(canvas, buildSpinner(), caption, message, nativeBar);
  player.append(titlebar, toolbar, viewport, pluginBar);

  return { player, ctx: canvas.getContext('2d'), caption, message, pluginFill, nativeFill };
}

function buildScrubber() {
  const scrubber = document.createElement('div');
  scrubber.className = 'projection-scrubber';
  place(scrubber, regionById('widget.scrubber'));
  const label = document.createElement('div');
  label.className = 'scrubber-label';
  const range = document.createElement('input');
  range.type = 'range';
  range.min = '0';
  range.max = '95';
  range.step = '1';
  range.setAttribute('aria-label', 'Scrubber month');
  scrubber.append(label, range);
  return { scrubber, label, range };
}

function makeHotspot(id, ariaLabel, onClick) {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'hotspot';
  btn.dataset.region = id;
  btn.setAttribute('aria-label', ariaLabel);
  place(btn, regionById(id));
  btn.addEventListener('click', onClick);
  return btn;
}

function advanceTiming(timing, dt, getIndex, setIndex) {
  if (timing.stallLeft > 0) {
    timing.stallLeft = Math.max(0, timing.stallLeft - dt);
    return;
  }
  timing.moveSinceStall += dt;
  timing.moveAccum += dt;
  while (timing.moveAccum >= STEP_MS) {
    timing.moveAccum -= STEP_MS;
    setIndex((getIndex() + 1) % 96);
  }
  if (timing.moveSinceStall >= MOVE_MS) {
    timing.moveSinceStall = 0;
    timing.stallLeft = STALL_MS;
  }
}

function createTimingGame({ getIndex, setIndex, range, message }) {
  const timing = { running: false, stage: 1, rafId: 0, lastNow: 0, moveAccum: 0, moveSinceStall: 0, stallLeft: 0 };

  function tick(now) {
    const dt = Math.max(0, now - timing.lastNow);
    timing.lastNow = now;
    advanceTiming(timing, dt, getIndex, setIndex);
    if (timing.running) timing.rafId = requestAnimationFrame(tick);
  }

  function beginRun() {
    timing.running = true;
    range.disabled = true;
    timing.moveAccum = 0;
    timing.moveSinceStall = 0;
    timing.stallLeft = 0;
    timing.lastNow = performance.now();
    timing.rafId = requestAnimationFrame(tick);
  }

  function cancel() {
    timing.running = false;
    cancelAnimationFrame(timing.rafId);
    timing.rafId = 0;
    range.disabled = false;
  }

  function start() {
    if (timing.running) return;
    message.textContent = timing.stage === 1 ? 'Stop on April 2010.' : 'Stop on January 2015.';
    beginRun();
  }

  function stop() {
    if (!timing.running) return;
    const current = getIndex();
    cancel();
    if (timing.stage === 1 && current === STAGE1_INDEX) {
      timing.stage = 2;
      message.textContent = 'April 2010: the letter. Now find the end.';
      beginRun();
      return;
    }
    if (timing.stage === 2 && current === TARGET_INDEX) {
      timing.stage = 1;
      message.textContent = 'Timing game won!';
      return;
    }
    timing.stage = 1;
    message.textContent = 'Missed. Back to April 2010.';
  }

  return { start, stop, cancel };
}

export function enter(stageEl) {
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.src = images.projection;
  img.alt = 'Projection Room';

  const { player, ctx, caption, message, pluginFill, nativeFill } = buildPlayerDom();
  const { scrubber, label, range } = buildScrubber();

  function setIndex(i) {
    range.value = String(i);
    label.textContent = formatMonth(i);
    player.dataset.era = i < TARGET_INDEX ? 'plugin' : 'native';
    caption.textContent = `Frame ${i + 1}`;
    const pct = `${(i / 95) * 100}%`;
    pluginFill.style.width = pct;
    nativeFill.style.width = pct;
    drawFrame(ctx, i);
  }

  const timingGame = createTimingGame({ getIndex: () => Number(range.value), setIndex, range, message });
  stopActiveGame = timingGame.cancel;
  range.addEventListener('input', () => setIndex(Number(range.value)));

  const playBtn = makeHotspot('btn.play', 'Play timing game', timingGame.start);
  const stopBtn = makeHotspot('btn.stop', 'Stop timing game', timingGame.stop);
  const confirmBtn = makeHotspot('btn.keyframe', 'Confirm keyframe', () => {
    timingGame.cancel();
    if (Number(range.value) === TARGET_INDEX) {
      message.textContent = 'January 27, 2015';
      awardKeyframe(4);
      return;
    }
    message.textContent = 'No switch that month.';
    setIndex(0);
    addFail('projection');
  });

  setIndex(0);
  stageEl.append(img, player, scrubber, confirmBtn, playBtn, stopBtn);
}

export function leave() {
  if (stopActiveGame) {
    stopActiveGame();
    stopActiveGame = null;
  }
}
