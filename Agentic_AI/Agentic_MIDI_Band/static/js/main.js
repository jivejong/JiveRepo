import { STARTER_GROOVE, createSynth } from "./synth.js";
import { createMidiRouter } from "./midi.js";
import { createScheduler } from "./scheduler.js";
import { createSessionController } from "./session.js";

const playBtn = document.getElementById("play-btn");
const stopBtn = document.getElementById("stop-btn");
const evolveBtn = document.getElementById("evolve-btn");
const autoJamBtn = document.getElementById("autojam-btn");
const modeDisplay = document.getElementById("mode-display");
const barDisplay = document.getElementById("bar-display");
const stepDisplay = document.getElementById("step-display");
const bpmDisplay = document.getElementById("bpm-display");
const keyDisplay = document.getElementById("key-display");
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

function renderTelemetry({ bar, step, bpm, key, chords }) {
  barDisplay.textContent = `${bar + 1} / 4`;
  stepDisplay.textContent = `${String(step + 1).padStart(2, "0")} / 16`;
  bpmDisplay.textContent = String(bpm);
  keyDisplay.textContent = key;

  chordSlots.forEach((slot, idx) => {
    slot.classList.toggle("active", idx === bar);
    const label = slot.querySelector(".slot-chord");
    if (label && chords[idx]) label.textContent = chords[idx];
  });

  stepCells.forEach((cell, idx) => {
    cell.classList.toggle("active", idx === step);
  });
}

function resetReadout() {
  renderTelemetry({
    bar: 0,
    step: 0,
    bpm: STARTER_GROOVE.bpm,
    key: STARTER_GROOVE.key,
    chords: STARTER_GROOVE.chords,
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

playBtn.addEventListener("click", async () => {
  playBtn.disabled = true;
  stopBtn.disabled = false;
  session.reset(STARTER_GROOVE, { preserveAutoJam: true });
  setStatus("PLAYING // STARTER GROOVE (0 LLM CALLS)", "ok");
  await scheduler.start(STARTER_GROOVE);
  evolveBtn.disabled = false;
  evolveBtn.textContent = "EVOLVE";
  session.handlePlaybackStarted();
});

stopBtn.addEventListener("click", () => {
  session.abortInFlight();
  scheduler.stop();
  session.reset(STARTER_GROOVE);
  playBtn.disabled = false;
  stopBtn.disabled = true;
  evolveBtn.disabled = true;
  evolveBtn.textContent = "EVOLVE";
  promptError.textContent = "";
  setStatus("STOPPED // STARTER GROOVE READY", "idle");
  resetReadout();
});

evolveBtn.addEventListener("click", () => {
  session.triggerCycle("");
});

autoJamBtn.addEventListener("click", () => {
  session.toggleAutoJam();
});

promptForm.addEventListener("submit", (event) => {
  event.preventDefault();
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
