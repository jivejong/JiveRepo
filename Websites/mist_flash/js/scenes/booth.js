import { images, regions } from '../regions.js';
import { place } from '../stage.js';
import { awardKeyframe } from '../state.js';
import { voice } from '../audio.js';

const PADS = [
  { key: 'click', label: 'Sci-fi Click', cue: '♪ Sci-fi click' },
  { key: 'whoosh', label: 'Whoosh', cue: '♪ Whoosh' },
  { key: 'loop', label: 'Techno Loop', cue: '♪ Techno loop: playing' },
];

const SIMON_PADS = [
  { id: 'red', label: 'Red', hz: 262 },
  { id: 'blue', label: 'Blue', hz: 330 },
  { id: 'yellow', label: 'Yellow', hz: 392 },
  { id: 'green', label: 'Green', hz: 523 },
];

const SIMON_WIN_LEN = 5;
const TONE_MS = 400;
const STEP_MS = 600;

let activeSession = null;

function regionById(id) {
  return regions.booth.find((region) => region.id === id);
}

function recordTrigger(session, padKey) {
  session.triggered.add(padKey);
  if (session.triggered.size === PADS.length) awardKeyframe(3);
}

function showTransientCue(session, text) {
  clearTimeout(session.captionTimer);
  session.captionEl.textContent = text;
  session.captionTimer = setTimeout(() => {
    session.captionTimer = 0;
    session.captionEl.textContent = session.loopPlaying ? PADS[2].cue : '';
  }, 1500);
}

function toggleLoop(session, btn) {
  if (session.loopPlaying) {
    session.loopHandle.stop();
    session.loopHandle = null;
    session.loopPlaying = false;
    btn.setAttribute('aria-pressed', 'false');
    clearTimeout(session.captionTimer);
    session.captionTimer = 0;
    session.captionEl.textContent = '';
    return;
  }
  session.loopPlaying = true;
  btn.setAttribute('aria-pressed', 'true');
  session.loopHandle = voice('loop');
  clearTimeout(session.captionTimer);
  session.captionTimer = 0;
  session.captionEl.textContent = PADS[2].cue;
  recordTrigger(session, 'loop');
}

function buildPadButton(pad, session) {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'booth-pad';
  btn.dataset.pad = pad.key;
  btn.textContent = pad.label;
  if (pad.key === 'loop') btn.setAttribute('aria-pressed', 'false');
  btn.addEventListener('click', () => {
    if (pad.key === 'loop') {
      toggleLoop(session, btn);
      return;
    }
    voice(pad.key);
    showTransientCue(session, pad.cue);
    recordTrigger(session, pad.key);
  });
  return btn;
}

function buildSoundboard(session) {
  const board = document.createElement('div');
  board.className = 'booth-soundboard';
  place(board, regionById('widget.soundboard'));

  const padsEl = document.createElement('div');
  padsEl.className = 'booth-pads';
  for (const pad of PADS) padsEl.appendChild(buildPadButton(pad, session));

  const captionEl = document.createElement('p');
  captionEl.className = 'booth-caption';
  captionEl.setAttribute('aria-live', 'polite');

  board.append(padsEl, captionEl);
  session.captionEl = captionEl;
  return board;
}

function randomSimonPad() {
  return SIMON_PADS[Math.floor(Math.random() * SIMON_PADS.length)];
}

function clearSimonTimers(simon) {
  for (const id of simon.timers) clearTimeout(id);
  simon.timers = [];
  for (const btn of simon.pads.values()) btn.classList.remove('lit');
}

function scheduleSimon(simon, fn, ms) {
  simon.timers.push(setTimeout(fn, ms));
}

function playSequence(simon) {
  clearSimonTimers(simon);
  simon.playing = true;
  simon.awaitingInput = false;
  simon.inputIndex = 0;

  simon.sequence.forEach((pad, i) => {
    const startMs = i * STEP_MS;
    scheduleSimon(simon, () => {
      simon.pads.get(pad.id).classList.add('lit');
      simon.cueEl.textContent = pad.label;
      voice('tone', { hz: pad.hz });
    }, startMs);
    scheduleSimon(simon, () => {
      simon.pads.get(pad.id).classList.remove('lit');
      simon.cueEl.textContent = '';
    }, startMs + TONE_MS);
  });

  scheduleSimon(simon, () => {
    simon.playing = false;
    simon.awaitingInput = true;
    simon.cueEl.textContent = 'Your turn';
  }, simon.sequence.length * STEP_MS);
}

function startSimon(simon) {
  clearSimonTimers(simon);
  simon.sequence = [randomSimonPad()];
  playSequence(simon);
}

function pressSimonPad(simon, pad) {
  if (!simon.awaitingInput || simon.playing) return;
  voice('tone', { hz: pad.hz });
  if (pad.id !== simon.sequence[simon.inputIndex].id) {
    simon.awaitingInput = false;
    clearSimonTimers(simon);
    simon.cueEl.textContent = 'Wrong. Back to one.';
    scheduleSimon(simon, () => startSimon(simon), 900);
    return;
  }

  const btn = simon.pads.get(pad.id);
  btn.classList.add('lit');
  simon.cueEl.textContent = pad.label;
  scheduleSimon(simon, () => btn.classList.remove('lit'), 250);

  simon.inputIndex += 1;
  if (simon.inputIndex < simon.sequence.length) return;
  simon.awaitingInput = false;

  if (simon.sequence.length === SIMON_WIN_LEN) {
    clearSimonTimers(simon);
    simon.cueEl.textContent = 'Simon says: you win!';
    return;
  }
  simon.sequence.push(randomSimonPad());
  scheduleSimon(simon, () => playSequence(simon), STEP_MS);
}

function buildSimonPanel(simon) {
  const panel = document.createElement('div');
  panel.className = 'simon-panel';
  place(panel, regionById('widget.simon'));

  const head = document.createElement('div');
  head.className = 'simon-head';
  const title = document.createElement('span');
  title.textContent = 'Simon';
  const startBtn = document.createElement('button');
  startBtn.type = 'button';
  startBtn.className = 'simon-start';
  startBtn.textContent = 'Start';
  startBtn.addEventListener('click', () => startSimon(simon));
  head.append(title, startBtn);

  const cueEl = document.createElement('p');
  cueEl.className = 'simon-cue';
  cueEl.setAttribute('aria-live', 'polite');
  simon.cueEl = cueEl;

  const grid = document.createElement('div');
  grid.className = 'simon-grid';
  for (const pad of SIMON_PADS) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'simon-pad';
    btn.dataset.color = pad.id;
    btn.textContent = pad.label;
    btn.addEventListener('click', () => pressSimonPad(simon, pad));
    simon.pads.set(pad.id, btn);
    grid.appendChild(btn);
  }

  panel.append(head, cueEl, grid);
  return panel;
}

export function enter(stageEl) {
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.src = images.booth;
  img.alt = 'Audio Booth';

  const session = {
    triggered: new Set(),
    loopHandle: null,
    loopPlaying: false,
    captionTimer: 0,
    captionEl: null,
    simon: {
      sequence: [],
      inputIndex: 0,
      playing: false,
      awaitingInput: false,
      timers: [],
      pads: new Map(),
      cueEl: null,
    },
  };

  activeSession = session;
  stageEl.append(img, buildSoundboard(session), buildSimonPanel(session.simon));
}

export function leave() {
  if (!activeSession) return;
  clearTimeout(activeSession.captionTimer);
  clearSimonTimers(activeSession.simon);
  if (activeSession.loopHandle) {
    activeSession.loopHandle.stop();
    activeSession.loopHandle = null;
  }
  activeSession = null;
}
