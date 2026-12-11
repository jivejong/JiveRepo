import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

import { cowbellVelocity, detectEasterEgg } from "../static/js/easter.js";
import { createMidiFilePlayer, parseMidiFile } from "../static/js/midifile.js";
import { createScheduler } from "../static/js/scheduler.js";

function toArrayBuffer(bytes) {
  return Uint8Array.from(bytes).buffer;
}

// Format 0, 480 PPQ, tempo 500000 us/beat (120 BPM): C4 for one beat, then a kick on ch10 one beat later.
function tinyMidi({ withTempo = true } = {}) {
  const track = [];
  if (withTempo) track.push(0x00, 0xff, 0x51, 0x03, 0x07, 0xa1, 0x20);
  track.push(0x00, 0xc0, 0x05); // program 5 on ch1
  track.push(0x00, 0x90, 60, 100); // note on at tick 0
  track.push(0x83, 0x60, 0x80, 60, 0); // delta 480, note off
  track.push(0x83, 0x60, 0x99, 36, 90); // delta 480, drum note on (ch10)
  track.push(0x10, 0x89, 36, 0); // delta 16, drum note off
  track.push(0x00, 0xff, 0x2f, 0x00);
  const header = [0x4d, 0x54, 0x68, 0x64, 0, 0, 0, 6, 0, 0, 0, 1, 0x01, 0xe0];
  const len = track.length;
  return toArrayBuffer([...header, 0x4d, 0x54, 0x72, 0x6b, 0, 0, (len >> 8) & 0xff, len & 0xff, ...track]);
}

test("detectEasterEgg matches the whole prompt, ignoring case and punctuation", () => {
  for (const text of ["more cowbell", "More Cowbell!", "  MORE   cowbell  "]) {
    assert.equal(detectEasterEgg(text), "cowbell", text);
  }
  for (const text of ["rick roll", "rickroll", "Rick Astley", "RICKROLL!!"]) {
    assert.equal(detectEasterEgg(text), "rickroll", text);
  }
  for (const text of ["", "evolve with more cowbell energy", "play a rick astley style bassline", "cowbell", null]) {
    assert.equal(detectEasterEgg(text), null, String(text));
  }
});

test("cowbellVelocity accents the downbeat and rests on most off-steps", () => {
  assert.equal(cowbellVelocity(0, 0), 1);
  assert.equal(cowbellVelocity(1, 4), 0.8);
  assert.equal(cowbellVelocity(0, 10), 0.55);
  assert.equal(cowbellVelocity(0, 14), 0);
  assert.equal(cowbellVelocity(3, 14), 0.5);
  assert.equal(cowbellVelocity(0, 3), 0);
});

test("parseMidiFile converts ticks to seconds and pairs note on/off", () => {
  const song = parseMidiFile(tinyMidi());
  assert.equal(song.notes.length, 2);
  const [melody, drum] = song.notes;
  assert.equal(melody.ch, 0);
  assert.equal(melody.program, 5);
  assert.equal(melody.time, 0);
  assert.ok(Math.abs(melody.dur - 0.5) < 1e-9);
  assert.equal(drum.ch, 9);
  assert.ok(Math.abs(drum.time - 1.0) < 1e-9);
  assert.ok(song.duration > 1.0);
});

test("parseMidiFile defaults to 120 BPM when the file has no tempo event and rejects non-MIDI", () => {
  const song = parseMidiFile(tinyMidi({ withTempo: false }));
  assert.ok(Math.abs(song.notes[1].time - 1.0) < 1e-9);
  assert.throws(() => parseMidiFile(toArrayBuffer([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14])), /Not a MIDI file/);
});

test("static/rickroll.mid parses to a few minutes of notes", () => {
  const bytes = readFileSync(new URL("../static/rickroll.mid", import.meta.url));
  const song = parseMidiFile(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
  assert.ok(song.notes.length > 1000);
  assert.ok(song.duration > 60 && song.duration < 600, `duration ${song.duration}`);
  assert.ok(song.notes.every((n) => n.dur >= 0 && Number.isFinite(n.time)));
});

test("midi file player schedules notes on an aux bus, ends on its own, and stops on demand", async () => {
  const ctx = { currentTime: 10 };
  const played = [];
  const released = [];
  const synth = {
    ensureContext: async () => ctx,
    createAuxBus: () => ({ release: () => released.push(true) }),
    playGmNote: (_bus, evt) => played.push(evt),
  };
  const fetchImpl = async () => ({ ok: true, status: 200, arrayBuffer: async () => tinyMidi() });

  let ended = 0;
  const player = createMidiFilePlayer({ synth, url: "/x.mid", fetchImpl, onEnd: () => (ended += 1) });
  assert.equal(await player.start(), true);
  assert.equal(player.isPlaying(), true);
  assert.equal(played.length, 1, "only the first note is inside the lookahead window");

  ctx.currentTime = 20;
  await new Promise((resolve) => setTimeout(resolve, 150));
  assert.equal(played.length, 2);
  assert.equal(ended, 1);
  assert.equal(player.isPlaying(), false);
  assert.equal(released.length, 1);

  ctx.currentTime = 30;
  assert.equal(await player.start(), true);
  player.stop();
  assert.equal(player.isPlaying(), false);
  assert.equal(released.length, 2);
  assert.equal(ended, 1, "an explicit stop does not fire onEnd");
});

test("midi file player surfaces a failed fetch", async () => {
  const synth = { ensureContext: async () => ({ currentTime: 0 }) };
  const fetchImpl = async () => ({ ok: false, status: 404 });
  const player = createMidiFilePlayer({ synth, url: "/missing.mid", fetchImpl });
  await assert.rejects(player.start(), /HTTP 404/);
});

test("scheduler passes cowbell velocity to synth and midi only after setCowbell(true)", async () => {
  const ctx = { currentTime: 0 };
  const synthCalls = [];
  const midiCalls = [];
  let scheduler;
  const synth = {
    ensureContext: async () => ctx,
    getContext: () => ctx,
    scheduleStep(_p, bar, step, audioTime, _stepSec, extras) {
      synthCalls.push({ bar, step, vel: extras.cowbellVel });
      if (synthCalls.length < 20) ctx.currentTime = audioTime + 0.05;
      else scheduler.stop();
    },
  };
  const midi = { scheduleStep: (events) => midiCalls.push(events.cowbellVel), allNotesOff() {} };
  scheduler = createScheduler({ synth, midi, onVisualStep: () => {} });
  const phrase = {
    target_cycle: 1,
    bpm: 120,
    key: "A minor",
    chords: ["Am7", "Fmaj7", "Dm7", "E7"],
    tracks: { drums: { bars: [{}, {}, {}, {}] }, bass: { bars: [[], [], [], []] }, keys: { style: "stabs", bars: [[], [], [], []] } },
  };

  await scheduler.start(phrase);
  scheduler.stop();
  assert.ok(synthCalls.length >= 1);
  assert.ok(synthCalls.every((c) => c.vel === 0));

  synthCalls.length = 0;
  midiCalls.length = 0;
  ctx.currentTime = 0;
  scheduler.setCowbell(true);
  await scheduler.start(phrase);
  scheduler.stop();
  assert.equal(synthCalls[0].vel, 1, "bar 1 step 0 is the accented cowbell hit");
  assert.deepEqual(midiCalls.slice(0, synthCalls.length), synthCalls.map((c) => c.vel));
  assert.ok(synthCalls.some((c) => c.step === 4 && c.vel === 0.8));
});
