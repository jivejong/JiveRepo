import { images, regions } from '../regions.js';
import { place } from '../stage.js';
import { awardKeyframe, addFail } from '../state.js';
import { voice } from '../audio.js';
import { indictments, letterUrl } from '../content.js';

const HOTSPOTS = [
  { id: 'hot.cabinet', key: 'lockin', needsPlugin: false, label: 'Filing cabinet' },
  { id: 'hot.letter', key: 'touchscreens', needsPlugin: false, label: 'Desk letter' },
  { id: 'hot.crt', key: 'crashes', needsPlugin: true, label: 'CRT monitor' },
  { id: 'hot.tape', key: 'battery', needsPlugin: true, label: 'Tape recorder' },
];

const DRAIN_OFF = 100 / 90;
const DRAIN_ON = 100 / 30;
const COVERED_TEXT = '■■■■■';
const SUMMARY_BY_KEY = new Map(indictments.map((item) => [item.key, item.summary]));

let activeSession = null;

function regionById(id) {
  return regions.memo.find((region) => region.id === id);
}

function buildBatteryDom() {
  const box = document.createElement('div');
  box.className = 'memo-battery';
  place(box, regionById('widget.battery'));

  const header = document.createElement('div');
  header.className = 'memo-battery-head';
  const label = document.createElement('span');
  label.textContent = 'Battery';
  const pct = document.createElement('span');
  pct.className = 'memo-battery-pct';
  header.append(label, pct);

  const bar = document.createElement('div');
  bar.className = 'memo-battery-bar';
  const fill = document.createElement('div');
  fill.className = 'memo-battery-fill';
  bar.appendChild(fill);

  box.append(header, bar);
  return { box, pct, fill };
}

function buildPanelDom() {
  const panel = document.createElement('div');
  panel.className = 'memo-panel';
  place(panel, regionById('widget.panel'));

  const top = document.createElement('div');
  top.className = 'memo-panel-top';
  const startBtn = document.createElement('button');
  startBtn.type = 'button';
  startBtn.className = 'memo-start';
  startBtn.textContent = 'Start';
  const statusEl = document.createElement('p');
  statusEl.className = 'memo-status';
  top.append(startBtn, statusEl);

  const slots = new Map();
  const list = document.createElement('ul');
  list.className = 'memo-slots';
  for (const item of indictments) {
    const li = document.createElement('li');
    li.dataset.key = item.key;
    li.textContent = COVERED_TEXT;
    slots.set(item.key, li);
    list.appendChild(li);
  }

  const link = document.createElement('a');
  link.className = 'memo-link';
  link.href = letterUrl;
  link.target = '_blank';
  link.rel = 'noopener';
  link.textContent = 'Read the original letter (2010)';

  panel.append(top, list, link);
  return { panel, startBtn, statusEl, slots };
}

function buildPluginToggle() {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'hotspot memo-plugin';
  btn.dataset.region = 'toggle.plugin';
  btn.setAttribute('aria-pressed', 'false');
  place(btn, regionById('toggle.plugin'));

  const badge = document.createElement('span');
  badge.className = 'memo-plugin-badge';
  btn.appendChild(badge);
  return { btn, badge };
}

function renderBattery(session) {
  const shownPct = session.battery > 0 ? Math.ceil(session.battery) : 0;
  session.batteryUi.pct.textContent = `${shownPct}%`;
  session.batteryUi.fill.style.width = `${session.battery}%`;
}

function setPlugin(session, nextOn) {
  session.pluginOn = nextOn;
  session.pluginUi.btn.setAttribute('aria-pressed', String(nextOn));
  session.pluginUi.badge.textContent = nextOn ? 'Legacy Plugin: ON' : 'Legacy Plugin: OFF';
  if (nextOn) {
    if (!session.fanHandle) session.fanHandle = voice('fan');
    return;
  }
  if (!session.fanHandle) return;
  session.fanHandle.stop();
  session.fanHandle = null;
}

function resetSession(session) {
  session.deadTimer = 0;
  session.started = false;
  session.finished = false;
  session.battery = 100;
  session.uncovered.clear();
  setPlugin(session, false);
  session.panelUi.startBtn.hidden = false;
  session.panelUi.statusEl.textContent = '';
  for (const li of session.panelUi.slots.values()) li.textContent = COVERED_TEXT;
  renderBattery(session);
}

function handleBatteryDead(session) {
  cancelAnimationFrame(session.rafId);
  session.rafId = 0;
  session.started = false;
  setPlugin(session, false);
  session.panelUi.statusEl.textContent = 'Battery dead.';
  addFail('memo');
  session.deadTimer = setTimeout(() => resetSession(session), 2000);
}

function tickSession(session, now) {
  const dt = Math.max(0, (now - session.lastNow) / 1000);
  session.lastNow = now;
  const rate = session.pluginOn ? DRAIN_ON : DRAIN_OFF;
  session.battery = Math.max(0, session.battery - rate * dt);
  renderBattery(session);
  if (session.battery <= 0) {
    handleBatteryDead(session);
    return;
  }
  if (session.started && !session.finished) {
    session.rafId = requestAnimationFrame((t) => tickSession(session, t));
  }
}

function selectHotspot(session, spot) {
  if (!session.started || session.finished) return;
  if (spot.needsPlugin && !session.pluginOn) {
    session.panelUi.statusEl.textContent = 'Plugin required.';
    return;
  }
  if (session.uncovered.has(spot.key)) return;
  session.uncovered.add(spot.key);
  session.panelUi.slots.get(spot.key).textContent = SUMMARY_BY_KEY.get(spot.key);
  session.panelUi.statusEl.textContent = '';
  if (session.uncovered.size === indictments.length) {
    session.finished = true;
    cancelAnimationFrame(session.rafId);
    session.rafId = 0;
    awardKeyframe(1);
  }
}

function makeHotspot(spot, session) {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'hotspot';
  btn.dataset.region = spot.id;
  btn.setAttribute('aria-label', spot.label);
  place(btn, regionById(spot.id));
  btn.addEventListener('click', () => selectHotspot(session, spot));
  return btn;
}

export function enter(stageEl) {
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.src = images.memo;
  img.alt = 'Memo Study';

  const session = {
    batteryUi: buildBatteryDom(),
    panelUi: buildPanelDom(),
    pluginUi: buildPluginToggle(),
    started: false,
    finished: false,
    battery: 100,
    pluginOn: false,
    rafId: 0,
    deadTimer: 0,
    lastNow: 0,
    fanHandle: null,
    uncovered: new Set(),
  };

  session.panelUi.startBtn.addEventListener('click', () => {
    if (session.started || session.finished || session.deadTimer) return;
    session.started = true;
    session.panelUi.startBtn.hidden = true;
    session.panelUi.statusEl.textContent = '';
    session.lastNow = performance.now();
    session.rafId = requestAnimationFrame((t) => tickSession(session, t));
  });

  session.pluginUi.btn.addEventListener('click', () => {
    if (session.deadTimer) return;
    setPlugin(session, !session.pluginOn);
  });

  activeSession = session;
  resetSession(session);
  const hotspotBtns = HOTSPOTS.map((spot) => makeHotspot(spot, session));
  stageEl.append(img, session.batteryUi.box, session.panelUi.panel, session.pluginUi.btn, ...hotspotBtns);
}

export function leave() {
  if (!activeSession) return;
  cancelAnimationFrame(activeSession.rafId);
  clearTimeout(activeSession.deadTimer);
  setPlugin(activeSession, false);
  activeSession = null;
}
