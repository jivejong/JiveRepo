const CH_KEYS = 0;
const CH_BASS = 1;
const CH_GUITAR = 2;
const CH_DRUMS = 9;
const ACTIVE_CHANNELS = [CH_KEYS, CH_BASS, CH_GUITAR, CH_DRUMS];
const PROGRAM_CHANNELS = { keys: CH_KEYS, bass: CH_BASS, guitar: CH_GUITAR, drums: CH_DRUMS };
// General MIDI program sent for each synth patch so an external instrument matches the on-screen choice.
export const GM_PROGRAMS = {
  drums: { "808": 25, acoustic: 0 },
  keys: { piano: 0, organ: 16, synth: 80 },
  bass: { electric: 33, synth: 38 },
  guitar: { clean: 27, distorted: 30 },
};
const DRUM_NOTES = { kick: 36, snare: 38, hat: 42, perc: 39 };
const DRUM_VEL = { kick: 112, snare: 104, hat: 84, perc: 92 };
const DRUM_DUR_MS = 60;
const COWBELL_NOTE = 56;
const SEMITONES = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };

function pitchToMidi(pitch) {
  const match = /^([A-G])(#|b)?([1-7])$/.exec(pitch);
  if (!match) return null;
  const [, letter, accidental, octaveStr] = match;
  let semi = SEMITONES[letter];
  if (accidental === "#") semi += 1;
  if (accidental === "b") semi -= 1;
  return (Number(octaveStr) + 1) * 12 + semi;
}

function toMidiVelocity(vel) {
  return Math.max(1, Math.min(127, Math.round(vel * 127)));
}

function sendNote(port, activeNotes, ch, note, vel, onMs, offMs) {
  port.send([0x90 | ch, note, vel], onMs);
  port.send([0x80 | ch, note, 0], offMs);
  activeNotes.set((ch << 7) | note, offMs);
}

function scheduleDrums(port, activeNotes, drumBar, stepIdx, onMs) {
  if (!drumBar) return;
  for (const [part, note] of Object.entries(DRUM_NOTES)) {
    if (drumBar[part]?.includes(stepIdx)) {
      sendNote(port, activeNotes, CH_DRUMS, note, DRUM_VEL[part], onMs, onMs + DRUM_DUR_MS);
    }
  }
}

function scheduleNotes(port, activeNotes, ch, bar, stepIdx, onMs, stepDurSec) {
  for (const evt of bar) {
    if (evt.step !== stepIdx) continue;
    const midi = pitchToMidi(evt.note);
    if (midi === null) continue;
    const durMs = Math.max(40, evt.dur * stepDurSec * 920);
    sendNote(port, activeNotes, ch, midi, toMidiVelocity(evt.vel), onMs, onMs + durMs);
  }
}

function scheduleKeys(port, activeNotes, keysTrack, barIdx, stepIdx, onMs, stepDurSec) {
  const bar = keysTrack.bars[barIdx] || [];
  for (const evt of bar) {
    if (evt.step !== stepIdx) continue;
    const notes = evt.notes || [];
    if (notes.length === 0) continue;
    const durMs = Math.max(40, evt.dur * stepDurSec * 920);
    const arpStepMs = keysTrack.style === "arp" ? Math.min(75, durMs / notes.length) : 0;
    const vel = toMidiVelocity(evt.vel);
    notes.forEach((pitch, idx) => {
      const midi = pitchToMidi(pitch);
      if (midi !== null) sendNote(port, activeNotes, CH_KEYS, midi, vel, onMs + idx * arpStepMs, onMs + durMs);
    });
  }
}

export function createMidiRouter({ isInstrumentMuted = () => false, onStateChange = () => {} } = {}) {
  let access = null;
  let outputs = new Map();
  let selectedPortId = "";
  let supported = false;
  let enabled = false;
  let statusText = "MIDI // INITIALIZING";
  const activeNotes = new Map();
  const programs = {
    keys: GM_PROGRAMS.keys.synth,
    bass: GM_PROGRAMS.bass.synth,
    guitar: GM_PROGRAMS.guitar.clean,
    drums: GM_PROGRAMS.drums["808"],
  };

  const getSelectedPort = () => outputs.get(selectedPortId) || null;
  const listPorts = () => Array.from(outputs.values(), (p) => ({ id: p.id, name: p.name || p.id }));

  function emitState() {
    onStateChange({ supported, enabled, selectedPortId, ports: listPorts(), statusText });
  }

  function readyStatus() {
    if (enabled) return "MIDI ACTIVE // CH1 KEYS / CH2 BASS / CH3 GUITAR / CH10 DRUMS";
    return selectedPortId ? "MIDI READY // SELECT PORT & ENABLE" : "NO MIDI PORTS DETECTED // WEB AUDIO ACTIVE";
  }

  function refreshPorts() {
    outputs = new Map();
    if (access) {
      for (const port of access.outputs.values()) outputs.set(port.id, port);
    }
    if (!outputs.has(selectedPortId)) {
      selectedPortId = outputs.keys().next().value || "";
      if (!selectedPortId) enabled = false;
    }
    statusText = readyStatus();
    emitState();
  }

  function allNotesOff() {
    const port = getSelectedPort();
    if (!port) {
      activeNotes.clear();
      return;
    }
    if (typeof port.clear === "function") port.clear();
    for (const key of activeNotes.keys()) {
      port.send([0x80 | (key >> 7), key & 0x7f, 0]);
    }
    activeNotes.clear();
    for (const ch of ACTIVE_CHANNELS) {
      port.send([0xb0 | ch, 123, 0]);
      port.send([0xb0 | ch, 120, 0]);
    }
  }

  async function initMidi() {
    if (typeof globalThis.navigator === "undefined" || typeof globalThis.navigator.requestMIDIAccess !== "function") {
      supported = false;
      enabled = false;
      statusText = "MIDI UNSUPPORTED IN THIS BROWSER // WEB AUDIO ACTIVE";
      emitState();
      return { supported: false, ports: [] };
    }
    try {
      access = await globalThis.navigator.requestMIDIAccess({ sysex: false });
      supported = true;
      access.onstatechange = refreshPorts;
      refreshPorts();
      return { supported: true, ports: listPorts() };
    } catch {
      supported = false;
      enabled = false;
      statusText = "MIDI ACCESS DENIED // WEB AUDIO ACTIVE";
      emitState();
      return { supported: false, ports: [] };
    }
  }

  function sendPrograms() {
    const port = getSelectedPort();
    if (!enabled || !port) return;
    for (const [instrument, ch] of Object.entries(PROGRAM_CHANNELS)) port.send([0xc0 | ch, programs[instrument]]);
  }

  function setProgram(instrument, program) {
    if (!(instrument in PROGRAM_CHANNELS) || !Number.isInteger(program)) return;
    programs[instrument] = program;
    sendPrograms();
  }

  function setEnabled(nextEnabled) {
    const want = Boolean(nextEnabled);
    if (!want) {
      if (enabled) allNotesOff();
      enabled = false;
      if (supported) statusText = readyStatus();
      emitState();
      return false;
    }
    if (!supported || !getSelectedPort()) {
      enabled = false;
      emitState();
      return false;
    }
    enabled = true;
    statusText = readyStatus();
    sendPrograms();
    emitState();
    return true;
  }

  function selectPort(portId) {
    if (portId === selectedPortId) return selectedPortId;
    if (enabled) allNotesOff();
    selectedPortId = outputs.has(portId) ? portId : "";
    if (!selectedPortId) enabled = false;
    statusText = readyStatus();
    sendPrograms();
    emitState();
    return selectedPortId;
  }

  function scheduleStep(events, audioTime, stepDurSec, ctxNow) {
    if (!enabled) return;
    const port = getSelectedPort();
    if (!port) return;
    const perfNow = performance.now();
    for (const [key, offMs] of activeNotes.entries()) {
      if (offMs <= perfNow) activeNotes.delete(key);
    }
    const onMs = perfNow + (audioTime - ctxNow) * 1000;
    const { phrase, barIdx, stepIdx } = events;
    if (!isInstrumentMuted("drums")) scheduleDrums(port, activeNotes, phrase.tracks.drums.bars[barIdx], stepIdx, onMs);
    if (!isInstrumentMuted("bass")) scheduleNotes(port, activeNotes, CH_BASS, phrase.tracks.bass.bars[barIdx] || [], stepIdx, onMs, stepDurSec);
    if (!isInstrumentMuted("guitar")) {
      scheduleNotes(port, activeNotes, CH_GUITAR, phrase.tracks.guitar?.bars[barIdx] || [], stepIdx, onMs, stepDurSec);
    }
    if (events.cowbellVel > 0 && !isInstrumentMuted("cowbell")) {
      sendNote(port, activeNotes, CH_DRUMS, COWBELL_NOTE, toMidiVelocity(events.cowbellVel), onMs, onMs + DRUM_DUR_MS);
    }
    if (!isInstrumentMuted("keys")) scheduleKeys(port, activeNotes, phrase.tracks.keys, barIdx, stepIdx, onMs, stepDurSec);
  }

  return { initMidi, setEnabled, selectPort, setProgram, scheduleStep, allNotesOff };
}
