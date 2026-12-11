const LOOKAHEAD_MS = 50;
const SCHEDULE_AHEAD_SEC = 0.5;
const START_DELAY_SEC = 0.15;
const DEFAULT_US_PER_BEAT = 500000;
const DEFAULT_CHANNEL_VOLUME = 100;

function readVlq(view, pos) {
  let value = 0;
  for (;;) {
    const byte = view.getUint8(pos);
    pos += 1;
    value = (value << 7) | (byte & 0x7f);
    if (!(byte & 0x80)) return [value, pos];
  }
}

function readTrack(view, pos, end, events) {
  let tick = 0;
  let status = 0;
  while (pos < end) {
    let delta;
    [delta, pos] = readVlq(view, pos);
    tick += delta;
    const first = view.getUint8(pos);
    if (first === 0xff) {
      const type = view.getUint8(pos + 1);
      let len;
      [len, pos] = readVlq(view, pos + 2);
      if (type === 0x51 && len === 3) {
        const usPerBeat = (view.getUint8(pos) << 16) | (view.getUint8(pos + 1) << 8) | view.getUint8(pos + 2);
        events.push({ tick, kind: "tempo", usPerBeat });
      }
      pos += len;
      if (type === 0x2f) return;
      continue;
    }
    if (first === 0xf0 || first === 0xf7) {
      let len;
      [len, pos] = readVlq(view, pos + 1);
      pos += len;
      continue;
    }
    if (first & 0x80) {
      status = first;
      pos += 1;
    }
    const type = status & 0xf0;
    const ch = status & 0x0f;
    if (type === 0xc0 || type === 0xd0) {
      if (type === 0xc0) events.push({ tick, kind: "program", ch, value: view.getUint8(pos) });
      pos += 1;
      continue;
    }
    const a = view.getUint8(pos);
    const b = view.getUint8(pos + 1);
    pos += 2;
    if (type === 0x90 && b > 0) events.push({ tick, kind: "on", ch, note: a, vel: b });
    else if (type === 0x90 || type === 0x80) events.push({ tick, kind: "off", ch, note: a });
    else if (type === 0xb0 && a === 7) events.push({ tick, kind: "volume", ch, value: b });
  }
}

// Parses a Standard MIDI File (format 0 or 1, PPQ timing) into absolute-time notes:
// { time, dur, ch, note, vel (0..1), program } plus the total duration in seconds.
export function parseMidiFile(buffer) {
  const view = new DataView(buffer);
  if (view.byteLength < 14 || view.getUint32(0) !== 0x4d546864) throw new Error("Not a MIDI file");
  const headerLen = view.getUint32(4);
  const trackCount = view.getUint16(10);
  const division = view.getUint16(12);
  if (division & 0x8000) throw new Error("SMPTE timing is not supported");

  const events = [];
  let pos = 8 + headerLen;
  for (let t = 0; t < trackCount && pos + 8 <= view.byteLength; t += 1) {
    const len = view.getUint32(pos + 4);
    const end = Math.min(view.byteLength, pos + 8 + len);
    if (view.getUint32(pos) === 0x4d54726b) readTrack(view, pos + 8, end, events);
    pos = end;
  }
  events.sort((x, y) => x.tick - y.tick);

  const notes = [];
  const open = new Map();
  const programs = new Array(16).fill(0);
  const volumes = new Array(16).fill(DEFAULT_CHANNEL_VOLUME);
  let usPerBeat = DEFAULT_US_PER_BEAT;
  let lastTick = 0;
  let sec = 0;
  for (const evt of events) {
    sec += ((evt.tick - lastTick) * usPerBeat) / (division * 1e6);
    lastTick = evt.tick;
    if (evt.kind === "tempo") usPerBeat = evt.usPerBeat;
    else if (evt.kind === "program") programs[evt.ch] = evt.value;
    else if (evt.kind === "volume") volumes[evt.ch] = evt.value;
    else if (evt.kind === "on") {
      const note = {
        time: sec,
        dur: 0,
        ch: evt.ch,
        note: evt.note,
        vel: (evt.vel / 127) * (volumes[evt.ch] / 127),
        program: programs[evt.ch],
      };
      notes.push(note);
      const key = evt.ch * 128 + evt.note;
      if (!open.has(key)) open.set(key, []);
      open.get(key).push(note);
    } else {
      const queue = open.get(evt.ch * 128 + evt.note);
      const note = queue?.shift();
      if (note) note.dur = sec - note.time;
    }
  }
  for (const queue of open.values()) {
    for (const note of queue) note.dur = Math.max(0.1, sec - note.time);
  }
  const duration = notes.reduce((max, n) => Math.max(max, n.time + n.dur), 0);
  return { notes, duration };
}

// Plays a parsed .mid through the synth's aux bus, scheduling a short window ahead
// so stop() can cut it off cleanly. Starting again restarts from the top.
export function createMidiFilePlayer({ synth, url, fetchImpl = globalThis.fetch, onEnd }) {
  let song = null;
  let timerId = null;
  let bus = null;
  let runId = 0;

  function halt() {
    runId += 1;
    if (timerId !== null) globalThis.clearInterval(timerId);
    timerId = null;
    if (bus) bus.release();
    bus = null;
  }

  async function loadSong() {
    if (song) return song;
    const response = await fetchImpl(url);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    song = parseMidiFile(await response.arrayBuffer());
    return song;
  }

  async function start() {
    halt();
    const myRun = runId;
    const loaded = await loadSong();
    const ctx = await synth.ensureContext();
    if (myRun !== runId) return false;

    bus = synth.createAuxBus();
    const startTime = ctx.currentTime + START_DELAY_SEC;
    let next = 0;
    function tick() {
      const horizon = ctx.currentTime + SCHEDULE_AHEAD_SEC - startTime;
      while (next < loaded.notes.length && loaded.notes[next].time <= horizon) {
        const n = loaded.notes[next];
        synth.playGmNote(bus, {
          channel: n.ch,
          program: n.program,
          note: n.note,
          vel: n.vel,
          time: startTime + n.time,
          durSec: n.dur,
        });
        next += 1;
      }
      if (next >= loaded.notes.length && ctx.currentTime >= startTime + loaded.duration + 0.5) {
        halt();
        onEnd?.();
      }
    }
    tick();
    if (myRun !== runId) return true;
    timerId = globalThis.setInterval(tick, LOOKAHEAD_MS);
    return true;
  }

  return { start, stop: halt, isPlaying: () => timerId !== null };
}
