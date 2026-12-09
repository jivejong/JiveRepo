import { images, regions } from '../regions.js';
import { place } from '../stage.js';
import { awardKeyframe, addFail } from '../state.js';
import { popupLines } from '../content.js';

const DURATION_S = 30;
const SPAWN_INTERVAL_S = 0.8;
const REMIND_DELAY_S = 3;
const TARGET_CLOSES = 15;

let activeSession = null;

function regionById(id) {
  return regions.server.find((region) => region.id === id);
}

function buildBrowserDom() {
  const browser = document.createElement('div');
  browser.className = 'server-browser';
  place(browser, regionById('widget.browser'));

  const bar = document.createElement('div');
  bar.className = 'server-bar';
  const title = document.createElement('span');
  title.textContent = 'Patch Browser 9.0';
  const closedEl = document.createElement('span');
  closedEl.className = 'server-closed';
  bar.append(title, closedEl);

  const arena = document.createElement('div');
  arena.className = 'server-arena';

  const crashEl = document.createElement('div');
  crashEl.className = 'server-crash';
  crashEl.hidden = true;
  const crashMsg = document.createElement('p');
  crashMsg.textContent = 'The browser has stopped responding.';
  const restartBtn = document.createElement('button');
  restartBtn.type = 'button';
  restartBtn.className = 'server-restart';
  restartBtn.textContent = 'Restart browser';
  crashEl.append(crashMsg, restartBtn);

  browser.append(bar, arena, crashEl);
  return { browser, closedEl, arena, crashEl, restartBtn };
}

function buildMeterDom() {
  const meter = document.createElement('div');
  meter.className = 'server-meter';
  place(meter, regionById('widget.meter'));

  const dial = document.createElement('div');
  dial.className = 'server-dial';
  const needle = document.createElement('div');
  needle.className = 'server-needle';
  const hub = document.createElement('div');
  hub.className = 'server-hub';
  const pctEl = document.createElement('span');
  pctEl.className = 'server-meter-pct';

  dial.append(needle, hub, pctEl);
  meter.appendChild(dial);
  return { meter, needle, pctEl };
}

function buildStartButton() {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'hotspot server-start';
  btn.dataset.region = 'btn.start';
  btn.textContent = 'Start';
  place(btn, regionById('btn.start'));
  return btn;
}

function buildPopupNode(line, onInstall, onRemind, onClose) {
  const popup = document.createElement('div');
  popup.className = 'server-popup';

  const head = document.createElement('div');
  head.className = 'server-popup-head';
  const heading = document.createElement('span');
  heading.textContent = 'Critical update required';
  const closeBtn = document.createElement('button');
  closeBtn.type = 'button';
  closeBtn.className = 'server-popup-close';
  closeBtn.setAttribute('aria-label', 'Close');
  closeBtn.textContent = '✕';
  closeBtn.addEventListener('click', onClose);
  head.append(heading, closeBtn);

  const text = document.createElement('p');
  text.className = 'server-popup-text';
  text.textContent = line;

  const actions = document.createElement('div');
  actions.className = 'server-popup-actions';
  const installBtn = document.createElement('button');
  installBtn.type = 'button';
  installBtn.className = 'server-popup-btn';
  installBtn.textContent = 'Install now';
  installBtn.addEventListener('click', onInstall);

  const remindBtn = document.createElement('button');
  remindBtn.type = 'button';
  remindBtn.className = 'server-popup-btn';
  remindBtn.textContent = 'Remind me later';
  remindBtn.addEventListener('click', onRemind);

  actions.append(installBtn, remindBtn);
  popup.append(head, text, actions);
  return popup;
}

function renderMeter(session) {
  const angle = -120 + (session.stability / 100) * 240;
  session.meterUi.needle.style.transform = `rotate(${angle}deg)`;
  session.meterUi.pctEl.textContent = `${Math.round(session.stability)}%`;
}

function renderClosed(session) {
  session.browserUi.closedEl.textContent = `Closed: ${session.closed}/${TARGET_CLOSES}`;
}

function resetToPreStart(session) {
  cancelAnimationFrame(session.rafId);
  session.rafId = 0;
  session.running = false;
  session.finished = false;
  session.stability = 100;
  session.closed = 0;
  session.elapsed = 0;
  session.spawnAccum = 0;
  session.pendingReminds = [];
  session.browserUi.arena.replaceChildren();
  session.browserUi.crashEl.hidden = true;
  session.startBtn.disabled = false;
  renderClosed(session);
  renderMeter(session);
}

function handleWin(session) {
  session.running = false;
  session.finished = true;
  cancelAnimationFrame(session.rafId);
  session.rafId = 0;
  session.pendingReminds = [];
  session.browserUi.arena.replaceChildren();
  awardKeyframe(5);
}

function handleCrash(session) {
  session.running = false;
  cancelAnimationFrame(session.rafId);
  session.rafId = 0;
  session.pendingReminds = [];
  session.browserUi.arena.replaceChildren();
  session.browserUi.crashEl.hidden = false;
  addFail('server');
}

function spawnPopup(session, fixedLine) {
  if (!session.running) return;
  const line = fixedLine ?? popupLines[Math.floor(Math.random() * popupLines.length)];
  const popup = buildPopupNode(
    line,
    () => {
      if (!session.running) return;
      popup.remove();
      spawnPopup(session);
      spawnPopup(session);
    },
    () => {
      if (!session.running) return;
      popup.remove();
      session.pendingReminds.push({ dueAt: session.elapsed + REMIND_DELAY_S, line });
    },
    () => {
      if (!session.running) return;
      popup.remove();
      session.closed += 1;
      renderClosed(session);
      if (session.closed >= TARGET_CLOSES) handleWin(session);
    }
  );
  const { arena } = session.browserUi;
  arena.appendChild(popup);
  const maxX = Math.max(0, arena.clientWidth - popup.offsetWidth);
  const maxY = Math.max(0, arena.clientHeight - popup.offsetHeight);
  popup.style.left = `${Math.floor(Math.random() * (maxX + 1))}px`;
  popup.style.top = `${Math.floor(Math.random() * (maxY + 1))}px`;
}

function spawnDuePopups(session, dt) {
  session.spawnAccum += dt;
  while (session.spawnAccum >= SPAWN_INTERVAL_S) {
    session.spawnAccum -= SPAWN_INTERVAL_S;
    spawnPopup(session);
  }
  const remaining = [];
  for (const item of session.pendingReminds) {
    if (item.dueAt <= session.elapsed) spawnPopup(session, item.line);
    else remaining.push(item);
  }
  session.pendingReminds = remaining;
}

function tickSession(session, now) {
  const dt = Math.max(0, (now - session.lastNow) / 1000);
  session.lastNow = now;
  session.elapsed += dt;
  session.stability = Math.max(0, session.stability - (100 / DURATION_S) * dt);
  renderMeter(session);
  if (session.stability <= 0) {
    handleCrash(session);
    return;
  }
  spawnDuePopups(session, dt);
  if (session.running) session.rafId = requestAnimationFrame((t) => tickSession(session, t));
}

export function enter(stageEl) {
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.src = images.server;
  img.alt = 'Server Ward';

  const session = {
    browserUi: buildBrowserDom(),
    meterUi: buildMeterDom(),
    startBtn: buildStartButton(),
    running: false,
    finished: false,
    stability: 100,
    closed: 0,
    elapsed: 0,
    spawnAccum: 0,
    pendingReminds: [],
    rafId: 0,
    lastNow: 0,
  };

  session.startBtn.addEventListener('click', () => {
    if (session.running || session.finished) return;
    session.running = true;
    session.startBtn.disabled = true;
    session.lastNow = performance.now();
    spawnPopup(session);
    session.rafId = requestAnimationFrame((t) => tickSession(session, t));
  });

  session.browserUi.restartBtn.addEventListener('click', () => resetToPreStart(session));

  activeSession = session;
  resetToPreStart(session);
  stageEl.append(img, session.browserUi.browser, session.meterUi.meter, session.startBtn);
}

export function leave() {
  if (!activeSession) return;
  cancelAnimationFrame(activeSession.rafId);
  activeSession.pendingReminds = [];
  activeSession.running = false;
  activeSession = null;
}
