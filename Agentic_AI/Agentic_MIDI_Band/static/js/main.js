import { STARTER_GROOVE, createSynth } from "./synth.js";
import { GM_PROGRAMS, createMidiRouter } from "./midi.js";
import { createScheduler } from "./scheduler.js";
import { createSessionController } from "./session.js";
import { detectEasterEgg } from "./easter.js";
import { createMidiFilePlayer } from "./midifile.js";
import { KEY_NAMES, canonicalKey, chordChoices, clampBpm, editPhrase } from "./theory.js";

const playBtn = document.getElementById("play-btn");
const stopBtn = document.getElementById("stop-btn");
const evolveBtn = document.getElementById("evolve-btn");
const autoJamBtn = document.getElementById("autojam-btn");
const modeDisplay = document.getElementById("mode-display");
const barDisplay = document.getElementById("bar-display");
const stepDisplay = document.getElementById("step-display");
const bpmInput = document.getElementById("bpm-input");
const keySelect = document.getElementById("key-select");
const chordSelects = Array.from(document.querySelectorAll(".slot-chord-select"));
const chordSlots = Array.from(document.querySelectorAll(".chord-slot"));
const stepGrid = document.getElementById("step-grid");
const transportStatus = document.getElementById("transport-status");
const promptForm = document.getElementById("prompt-form");
const promptInput = document.getElementById("prompt-input");
const promptError = document.getElementById("prompt-error");
const queuedBadge = document.getElementById("queued-badge");
const chatterFeed = document.getElementById("chatter-feed");
const muteButtons = Array.from(document.querySelectorAll(".btn-mute"));
const masterVolumeInput = document.getElementById("master-volume");
const masterVolumeValue = document.getElementById("master-volume-value");
const midiToggleBtn = document.getElementById("midi-toggle-btn");
const midiPortSelect = document.getElementById("midi-port-select");
const midiStatus = document.getElementById("midi-status");
const cowbellStrip = document.getElementById("strip-cowbell");
const cowbellMuteBtn = document.getElementById("mute-cowbell-btn");

// What PLAY starts from. It is the starter groove until the user edits BPM / key / chords while stopped.
let idlePhrase = structuredClone(STARTER_GROOVE);

function buildStepCells() {
  const cells = [];
  for (let i = 0; i < 16; i += 1) {
    const cell = document.createElement("div");
    cell.className = "step-cell";
    cell.dataset.step = String(i);
    cell.dataset.bank = String(Math.floor(i / 4));
    const led = document.createElement("span");
    led.className = "step-led";
    const num = document.createElement("span");
    num.textContent = String(i + 1).padStart(2, "0");
    cell.append(led, num);
    stepGrid.appendChild(cell);
    cells.push(cell);
  }
  return cells;
}

const stepCells = buildStepCells();

for (const name of KEY_NAMES) keySelect.append(new Option(name, name));

// Editors the user has committed a value in. A focused editor is only left alone while the user is still
// working in it (dropdown open, number being typed); once settled it follows the band again.
const settledEditors = new WeakSet();
const editors = [bpmInput, keySelect, ...chordSelects];
for (const el of editors) {
  el.addEventListener("pointerdown", () => settledEditors.delete(el));
  el.addEventListener("input", () => settledEditors.delete(el));
}

// Shows bpm / key / chords in the editable controls, except ones the user is mid-edit in, unless `force`
// is set (used right after an edit).
function syncEditors({ bpm, key, chords }, { force = false } = {}) {
  const idle = (el) => force || document.activeElement !== el || settledEditors.has(el);
  if (idle(bpmInput)) bpmInput.value = String(bpm);
  if (idle(keySelect)) {
    const shown = canonicalKey(key) ?? key;
    for (const opt of Array.from(keySelect.options)) if (opt.dataset.custom && opt.value !== shown) opt.remove();
    if (!Array.from(keySelect.options).some((opt) => opt.value === shown)) {
      const custom = new Option(shown, shown);
      custom.dataset.custom = "1";
      keySelect.append(custom);
    }
    keySelect.value = shown;
  }
  chordSelects.forEach((select, idx) => {
    if (!idle(select) || !chords[idx]) return;
    const wanted = chordChoices(key, chords[idx]);
    const have = Array.from(select.options, (opt) => opt.value);
    if (wanted.length !== have.length || wanted.some((chord, i) => chord !== have[i])) {
      select.replaceChildren(...wanted.map((chord) => new Option(chord, chord)));
    }
    select.value = chords[idx];
  });
}

function renderTelemetry({ bar, step, bpm, key, chords }) {
  barDisplay.textContent = `${bar + 1} / 4`;
  stepDisplay.textContent = `${String(step + 1).padStart(2, "0")} / 16`;
  syncEditors({ bpm, key, chords });

  chordSlots.forEach((slot, idx) => {
    slot.classList.toggle("active", idx === bar);
  });

  stepCells.forEach((cell, idx) => {
    cell.classList.toggle("active", idx === step);
  });
}

function resetReadout() {
  renderTelemetry({
    bar: 0,
    step: 0,
    bpm: idlePhrase.bpm,
    key: idlePhrase.key,
    chords: idlePhrase.chords,
  });
  stepCells.forEach((cell) => cell.classList.remove("active"));
}

const MAX_CHATTER_ITEMS = 30;

function setStatus(text, tone = "idle") {
  transportStatus.textContent = text;
  transportStatus.className = tone === "idle" ? "status-led" : `status-led status-${tone}`;
}

function appendChatter({ target_cycle, instrument, band_note, fallback }) {
  const empty = document.getElementById("chatter-empty");
  if (empty) empty.remove();

  const item = document.createElement("li");
  item.className = "chatter-item";

  const cycleSpan = document.createElement("span");
  cycleSpan.className = "chatter-cycle";
  cycleSpan.textContent = `[C${target_cycle}]`;

  const instTag = document.createElement("span");
  instTag.className = `chatter-tag tag-${instrument}`;
  instTag.textContent = String(instrument).toUpperCase();

  item.append(cycleSpan, instTag);
  if (fallback) {
    const fbTag = document.createElement("span");
    fbTag.className = "chatter-tag tag-fallback";
    fbTag.textContent = "FALLBACK";
    item.appendChild(fbTag);
  }

  const msg = document.createElement("span");
  msg.textContent = band_note;
  item.appendChild(msg);

  chatterFeed.appendChild(item);
  while (chatterFeed.children.length > MAX_CHATTER_ITEMS) {
    chatterFeed.firstElementChild.remove();
  }
  chatterFeed.scrollTop = chatterFeed.scrollHeight;
}

const synth = createSynth();
let midiEnabled = false;
function renderMidiState({ supported, enabled, selectedPortId, ports, statusText }) {
  midiEnabled = enabled;
  midiToggleBtn.disabled = !supported || ports.length === 0;
  midiToggleBtn.textContent = `MIDI OUT: ${enabled ? "ON" : "OFF"}`;
  midiToggleBtn.setAttribute("aria-pressed", String(enabled));
  midiToggleBtn.classList.toggle("active", enabled);
  midiPortSelect.replaceChildren();
  let options = ports;
  if (!supported) options = [{ id: "", name: "WEB MIDI UNSUPPORTED" }];
  else if (ports.length === 0) options = [{ id: "", name: "NO MIDI PORTS DETECTED" }];
  for (const port of options) {
    const opt = document.createElement("option");
    opt.value = port.id;
    opt.textContent = port.name;
    midiPortSelect.appendChild(opt);
  }
  midiPortSelect.disabled = !supported || ports.length === 0;
  midiPortSelect.value = selectedPortId;
  midiStatus.textContent = statusText;
}

const midi = createMidiRouter({
  isInstrumentMuted: synth.isInstrumentMuted,
  onStateChange: renderMidiState,
});
let session = null;
const scheduler = createScheduler({
  synth,
  midi,
  onVisualStep: renderTelemetry,
  onBarOneStepZero: (downbeat) => session.handleBarOneStepZero(downbeat),
});

function renderCycleState({ inFlight, staged, queuedRequest, autoJamEnabled, autoJamRemaining }) {
  evolveBtn.disabled = !scheduler.isPlaying() || inFlight || staged;
  if (inFlight) evolveBtn.textContent = "EVOLVING...";
  else if (staged) evolveBtn.textContent = "STAGED...";
  else evolveBtn.textContent = "EVOLVE";
  autoJamBtn.textContent = `AUTO-JAM: ${autoJamEnabled ? "ON" : "OFF"} (${autoJamRemaining})`;
  autoJamBtn.setAttribute("aria-pressed", String(autoJamEnabled));
  autoJamBtn.classList.toggle("active", autoJamEnabled);
  modeDisplay.textContent = autoJamEnabled
    ? `MODE: AUTO-JAM (${autoJamRemaining} LEFT)`
    : "MODE: REQUEST-DRIVEN";
  queuedBadge.hidden = !queuedRequest;
  queuedBadge.textContent = queuedRequest ? `QUEUED FOR BAR 1: "${queuedRequest}"` : "";
}

async function loadConfig() {
  try {
    const res = await fetch("/api/config");
    if (!res.ok) return;
    const cfg = await res.json();
    if (Number.isInteger(cfg?.auto_jam_cap) && cfg.auto_jam_cap >= 1) {
      session.setAutoJamCap(cfg.auto_jam_cap);
    }
  } catch {
    // Keep default Auto-Jam cap when config fetch fails.
  }
}

session = createSessionController({
  initialPhrase: STARTER_GROOVE,
  scheduler,
  onAgentUpdate: appendChatter,
  onStatusChange: setStatus,
  onCycleStateChange: renderCycleState,
});

// Back to the untouched starter groove (what STOP and the rickroll leave behind).
function resetIdlePhrase() {
  idlePhrase = structuredClone(STARTER_GROOVE);
  session.reset(idlePhrase);
  resetReadout();
}

// Applies a user edit (bpm / key / chords) to the phrase that is playing, or to the one PLAY will start from.
function applyEdit(edit, message) {
  const playing = scheduler.isPlaying();
  const next = editPhrase(playing ? scheduler.getActivePhrase() : idlePhrase, edit);
  setStatus(playing ? message : `${message} // PRESS PLAY`, "ok");
  if (playing) {
    scheduler.replaceActivePhrase(next);
    session.notifyPhraseEdited(next);
  } else {
    idlePhrase = next;
    resetReadout();
  }
  syncEditors(next, { force: true });
}

function currentPhrase() {
  return scheduler.isPlaying() ? scheduler.getActivePhrase() : idlePhrase;
}

const rickroll = createMidiFilePlayer({
  synth,
  url: "/static/rickroll.mid",
  onEnd: () => {
    playBtn.disabled = false;
    stopBtn.disabled = true;
    setStatus("STOPPED // STARTER GROOVE READY", "idle");
  },
});

function enableCowbell() {
  scheduler.setCowbell(true);
  cowbellStrip.hidden = false;
  if (synth.isInstrumentMuted("cowbell")) cowbellMuteBtn.click();
  appendChatter({
    target_cycle: "--",
    instrument: "cowbell",
    band_note: "I got a fever, and the only prescription is more cowbell!",
    fallback: false,
  });
  setStatus(scheduler.isPlaying() ? "MORE COWBELL ADDED" : "COWBELL ARMED // PRESS PLAY", "ok");
}

async function startRickroll() {
  session.abortInFlight();
  scheduler.stop();
  resetIdlePhrase();
  playBtn.disabled = true;
  stopBtn.disabled = false;
  evolveBtn.disabled = true;
  evolveBtn.textContent = "EVOLVE";
  setStatus("BAND STOPPED // NOW PLAYING RICKROLL.MID", "ok");
  try {
    await rickroll.start();
  } catch (err) {
    playBtn.disabled = false;
    stopBtn.disabled = true;
    setStatus(`RICKROLL FAILED (${err?.message || "load error"}) // STARTER GROOVE READY`, "warn");
  }
}

playBtn.addEventListener("click", async () => {
  playBtn.disabled = true;
  stopBtn.disabled = false;
  const startPhrase = structuredClone(idlePhrase);
  session.reset(startPhrase, { preserveAutoJam: true });
  setStatus("PLAYING // OPENING GROOVE (0 LLM CALLS)", "ok");
  await scheduler.start(startPhrase);
  evolveBtn.disabled = false;
  evolveBtn.textContent = "EVOLVE";
  session.handlePlaybackStarted();
});

stopBtn.addEventListener("click", () => {
  rickroll.stop();
  session.abortInFlight();
  scheduler.stop();
  resetIdlePhrase();
  playBtn.disabled = false;
  stopBtn.disabled = true;
  evolveBtn.disabled = true;
  evolveBtn.textContent = "EVOLVE";
  promptError.textContent = "";
  setStatus("STOPPED // STARTER GROOVE READY", "idle");
});

evolveBtn.addEventListener("click", () => {
  session.triggerCycle("");
});

autoJamBtn.addEventListener("click", () => {
  session.toggleAutoJam();
});

promptForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const egg = detectEasterEgg(promptInput.value);
  if (egg) {
    promptError.textContent = "";
    promptInput.value = "";
    if (egg === "cowbell") enableCowbell();
    else startRickroll();
    return;
  }
  const result = session.submitUserRequest(promptInput.value);
  if (!result.ok) {
    promptError.textContent = result.error;
    return;
  }
  promptError.textContent = "";
  promptInput.value = "";
});

muteButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    const instrument = btn.dataset.instrument;
    const nextMuted = synth.setInstrumentMute(instrument, !synth.isInstrumentMuted(instrument));
    btn.classList.toggle("muted", nextMuted);
    btn.setAttribute("aria-pressed", String(nextMuted));
    btn.textContent = `${instrument.toUpperCase()}: ${nextMuted ? "MUTE" : "ON"}`;
  });
});

for (const slider of document.querySelectorAll(".strip-slider")) {
  slider.addEventListener("input", () => {
    const pct = Math.min(100, Math.max(0, Math.round(Number(slider.value) || 0)));
    synth.setInstrumentVolume(slider.dataset.instrument, pct / 100);
    slider.parentElement.querySelector(".strip-value").textContent = `${pct}%`;
  });
}

for (const select of document.querySelectorAll(".patch-select")) {
  const instrument = select.dataset.instrument;
  select.value = synth.getPatch(instrument);
  select.addEventListener("change", () => {
    if (!synth.setPatch(instrument, select.value)) return;
    midi.setProgram(instrument, GM_PROGRAMS[instrument][select.value]);
  });
}

bpmInput.addEventListener("change", () => {
  settledEditors.add(bpmInput);
  const bpm = clampBpm(bpmInput.value);
  const phrase = currentPhrase();
  if (bpm === null || bpm === phrase.bpm) {
    syncEditors(phrase, { force: true });
    return;
  }
  applyEdit({ bpm }, `BPM SET TO ${bpm}`);
});

keySelect.addEventListener("change", () => {
  settledEditors.add(keySelect);
  const key = keySelect.value;
  if (key === currentPhrase().key) return;
  applyEdit({ key }, `KEY SET TO ${key.toUpperCase()} // DEFAULT CHORDS LOADED`);
});

chordSelects.forEach((select, barIdx) => {
  select.addEventListener("change", () => {
    settledEditors.add(select);
    const chords = [...currentPhrase().chords];
    chords[barIdx] = select.value;
    applyEdit({ chords }, `BAR ${barIdx + 1} CHORD SET TO ${select.value}`);
  });
});

masterVolumeInput.addEventListener("input", () => {
  const pct = Math.min(100, Math.max(0, Math.round(Number(masterVolumeInput.value) || 0)));
  synth.setMasterVolume(pct / 100);
  masterVolumeValue.textContent = `${pct}%`;
});

midiToggleBtn.addEventListener("click", () => {
  midi.setEnabled(!midiEnabled);
});

midiPortSelect.addEventListener("change", () => {
  midi.selectPort(midiPortSelect.value);
});

resetReadout();
loadConfig();
midi.initMidi();
