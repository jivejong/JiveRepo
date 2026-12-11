import test from "node:test";
import assert from "node:assert/strict";

import { GM_PROGRAMS, createMidiRouter } from "../static/js/midi.js";
import { createScheduler } from "../static/js/scheduler.js";
import { createSessionController } from "../static/js/session.js";
import { STARTER_GROOVE } from "../static/js/synth.js";
import {
  canonicalKey,
  chordChoices,
  clampBpm,
  defaultProgression,
  diatonicChords,
  editPhrase,
  parseChord,
  parseKey,
} from "../static/js/theory.js";

test("parseKey / canonicalKey accept common spellings and reject modes it cannot handle", () => {
  assert.deepEqual(parseKey("A minor"), { rootPc: 9, mode: "minor", flats: false });
  assert.deepEqual(parseKey("Bb Major"), { rootPc: 10, mode: "major", flats: true });
  assert.equal(parseKey("F#m").mode, "minor");
  assert.equal(parseKey("C").mode, "major");
  assert.equal(parseKey("F major").flats, true);
  assert.equal(canonicalKey("Gb major"), "F# major");
  assert.equal(canonicalKey("c MINOR"), "C minor");
  assert.equal(parseKey("D dorian"), null);
  assert.equal(parseKey(""), null);
});

test("diatonicChords lists the chords of the key (G major includes G, G7, Am, Am7, Bm, Bm7)", () => {
  assert.deepEqual(diatonicChords("G major"), [
    "G", "Gmaj7", "G7", "Am", "Am7", "Bm", "Bm7", "C", "Cmaj7", "D", "D7", "Em", "Em7", "F#dim", "F#m7b5",
  ]);
  for (const chord of ["G", "G7", "Am", "Am7", "Bm", "Bm7"]) assert.ok(diatonicChords("G major").includes(chord));
  assert.ok(diatonicChords("Eb major").includes("Bb7"), "flat keys spell chords with flats");
  assert.ok(diatonicChords("Eb major").includes("Abmaj7"));
  assert.ok(!diatonicChords("Eb major").some((chord) => chord.includes("#")));
  assert.deepEqual(diatonicChords("not a key"), []);
});

test("defaultProgression matches the starter groove for A minor and gives a major-key default", () => {
  assert.deepEqual(defaultProgression("A minor"), STARTER_GROOVE.chords);
  assert.deepEqual(defaultProgression("G major"), ["Gmaj7", "Em7", "Cmaj7", "D7"]);
  assert.deepEqual(defaultProgression("C minor"), ["Cm7", "Abmaj7", "Fm7", "G7"]);
  assert.equal(defaultProgression("D dorian"), null);
  for (const keyName of ["C major", "F# minor", "Bb major", "Eb minor"]) {
    const available = diatonicChords(keyName);
    for (const chord of defaultProgression(keyName)) assert.ok(available.includes(chord), `${chord} in ${keyName}`);
  }
});

test("chordChoices keeps a band-written chord that is outside the key selectable", () => {
  assert.ok(chordChoices("A minor", "Am7").includes("Am7"));
  const choices = chordChoices("A minor", "Am9");
  assert.equal(choices.at(-1), "Am9");
  assert.equal(chordChoices("D dorian", "Dm7").join(), "Dm7");
});

test("parseChord reads root and chord tones", () => {
  assert.deepEqual(parseChord("Cmaj7"), { rootPc: 0, intervals: [0, 4, 7, 11] });
  assert.deepEqual(parseChord("Am7"), { rootPc: 9, intervals: [0, 3, 7, 10] });
  assert.deepEqual(parseChord("E7"), { rootPc: 4, intervals: [0, 4, 7, 10] });
  assert.deepEqual(parseChord("F#m7b5"), { rootPc: 6, intervals: [0, 3, 6, 10] });
  assert.deepEqual(parseChord("Bdim"), { rootPc: 11, intervals: [0, 3, 6] });
  assert.deepEqual(parseChord("Bb"), { rootPc: 10, intervals: [0, 4, 7] });
  assert.equal(parseChord("???"), null);
});

test("clampBpm rounds, clamps to 70..160 and rejects blank or non-numeric input", () => {
  assert.equal(clampBpm("128.4"), 128);
  assert.equal(clampBpm(500), 160);
  assert.equal(clampBpm(10), 70);
  assert.equal(clampBpm(""), null);
  assert.equal(clampBpm("abc"), null);
  assert.equal(clampBpm(null), null);
});

test("editPhrase: key change loads default chords and moves bass, keys and guitar onto them", () => {
  const before = structuredClone(STARTER_GROOVE);
  const next = editPhrase(STARTER_GROOVE, { key: "G major" });
  assert.deepEqual(STARTER_GROOVE, before, "the input phrase is not mutated");
  assert.equal(next.key, "G major");
  assert.deepEqual(next.chords, ["Gmaj7", "Em7", "Cmaj7", "D7"]);
  assert.equal(next.tracks.bass.bars[0][0].note, "G2", "Am7 root -> Gmaj7 root");
  assert.deepEqual(next.tracks.keys.bars[0][0].notes, ["G3", "B3", "D4", "F#4"], "Am7 voicing -> Gmaj7 voicing");
  assert.equal(next.tracks.guitar.bars[0][0].note, "G4");
  assert.deepEqual(next.tracks.drums, before.tracks.drums);
});

test("editPhrase: a single chord edit only retargets that bar", () => {
  const next = editPhrase(STARTER_GROOVE, { chords: ["Am7", "Dm7", "Dm7", "E7"] });
  assert.deepEqual(next.chords, ["Am7", "Dm7", "Dm7", "E7"]);
  assert.deepEqual(next.tracks.bass.bars[0], STARTER_GROOVE.tracks.bass.bars[0]);
  assert.deepEqual(next.tracks.keys.bars[2], STARTER_GROOVE.tracks.keys.bars[2]);
  assert.equal(next.tracks.bass.bars[1][0].note, "D2", "bar 2 root F -> D");
  assert.equal(next.tracks.keys.bars[1][0].notes[0], "D3");
});

test("editPhrase: bpm is clamped, an invalid bpm is ignored, and unparseable keys keep their chords", () => {
  assert.equal(editPhrase(STARTER_GROOVE, { bpm: 999 }).bpm, 160);
  assert.equal(editPhrase(STARTER_GROOVE, { bpm: "" }).bpm, STARTER_GROOVE.bpm);
  const odd = editPhrase(STARTER_GROOVE, { key: "D dorian" });
  assert.equal(odd.key, "D dorian");
  assert.deepEqual(odd.chords, STARTER_GROOVE.chords);
});

test("every starter-groove guitar and bass pitch is valid for the server (A..G, optional #/b, octave 1..7)", () => {
  const pitch = /^[A-G](#|b)?[1-7]$/;
  for (const bar of [...STARTER_GROOVE.tracks.guitar.bars, ...STARTER_GROOVE.tracks.bass.bars]) {
    for (const evt of bar) assert.match(evt.note, pitch);
  }
  for (const key of ["C major", "Ab major", "F# minor", "Eb minor"]) {
    const edited = editPhrase(STARTER_GROOVE, { key });
    for (const bar of [...edited.tracks.guitar.bars, ...edited.tracks.bass.bars]) {
      for (const evt of bar) assert.match(evt.note, pitch, `${key}: ${evt.note}`);
    }
    for (const bar of edited.tracks.keys.bars) for (const evt of bar) for (const n of evt.notes) assert.match(n, pitch);
  }
});

function makePhrase(bpm) {
  const phrase = structuredClone(STARTER_GROOVE);
  phrase.bpm = bpm;
  return phrase;
}

test("scheduler.replaceActivePhrase changes tempo mid-phrase and drops a staged phrase", async () => {
  const ctx = { currentTime: 0 };
  const seen = [];
  const swaps = [];
  let scheduler;
  const synth = {
    ensureContext: async () => ctx,
    getContext: () => ctx,
    scheduleStep(phrase, bar, step, audioTime) {
      seen.push({ bpm: phrase.bpm, bar, step });
      if (seen.length === 3) {
        scheduler.stagePendingPhrase(makePhrase(150));
        scheduler.replaceActivePhrase(makePhrase(90));
      }
      if (seen.length < 70) ctx.currentTime = audioTime + 0.1;
      else scheduler.stop();
    },
  };
  scheduler = createScheduler({ synth, onVisualStep: () => {}, onBarOneStepZero: (d) => swaps.push(d) });
  await scheduler.start(makePhrase(120));
  scheduler.stop();
  assert.equal(seen[0].bpm, 120);
  assert.equal(seen[3].bpm, 90);
  assert.ok(seen.slice(3).every((s) => s.bpm === 90), "the staged 150 BPM phrase never plays");
  assert.equal(swaps[0].swapped, false);
  assert.equal(scheduler.getActivePhrase().bpm, 90);
});

test("session.notifyPhraseEdited aborts the in-flight cycle and the next cycle starts from the edited phrase", async () => {
  const statuses = [];
  const bodies = [];
  const fetchImpl = (_url, init) => {
    bodies.push(JSON.parse(init.body));
    return new Promise((_resolve, reject) => {
      init.signal.addEventListener("abort", () => reject(Object.assign(new Error("aborted"), { name: "AbortError" })));
    });
  };
  const scheduler = { isPlaying: () => true, getCurrentBar: () => 0, stagePendingPhrase() {} };
  const session = createSessionController({
    initialPhrase: STARTER_GROOVE,
    scheduler,
    fetchImpl,
    onStatusChange: (text) => statuses.push(text),
  });
  const first = session.triggerCycle("");
  assert.equal(bodies.length, 1);
  assert.equal(bodies[0].key, "A minor");

  const edited = editPhrase(STARTER_GROOVE, { key: "G major", bpm: 130 });
  session.notifyPhraseEdited(edited);
  await first;
  assert.ok(statuses.includes("EDIT APPLIED // PENDING CYCLE DISCARDED"));

  const second = session.triggerCycle("");
  assert.equal(bodies.length, 2);
  assert.equal(bodies[1].key, "G major");
  assert.equal(bodies[1].bpm, 130);
  assert.deepEqual(bodies[1].chords, ["Gmaj7", "Em7", "Cmaj7", "D7"]);
  assert.ok(bodies[1].tracks.guitar.bars.length === 4);
  session.abortInFlight();
  await second;
});

function sseResponse(events) {
  const text = events.map(([name, data]) => `event: ${name}
data: ${JSON.stringify(data)}

`).join("");
  const body = new ReadableStream({
    start(controller) {
      controller.enqueue(new TextEncoder().encode(text));
      controller.close();
    },
  });
  return { ok: true, status: 200, body };
}

async function runCycleWith(events) {
  const staged = [];
  const scheduler = { isPlaying: () => true, getCurrentBar: () => 0, stagePendingPhrase: (p) => staged.push(p) };
  const session = createSessionController({
    initialPhrase: STARTER_GROOVE,
    scheduler,
    fetchImpl: async () => sseResponse(events),
  });
  await session.triggerCycle("");
  assert.equal(staged.length, 1);
  return staged[0];
}

test("a held guitar line follows the new key, and a server that omits guitar does not silence it", async () => {
  const cMinor = ["Cm7", "Abmaj7", "Fm7", "G7"];
  const tracks = structuredClone(STARTER_GROOVE.tracks);
  delete tracks.guitar;
  const ready = ["cycle_ready", { target_cycle: 2, bpm: 112, key: "C minor", chords: cMinor, tracks }];

  const noGuitar = await runCycleWith([ready]);
  assert.equal(noGuitar.tracks.guitar.bars.length, 4, "guitar kept");
  assert.equal(noGuitar.tracks.guitar.bars[0][0].note, "C5", "A4 over Am7 -> C5 over Cm7 (root, nearest octave)");

  const withHeld = await runCycleWith([
    ["agent_update", { target_cycle: 2, instrument: "guitar", band_note: "held", fallback: true }],
    ["cycle_ready", { ...ready[1], tracks: { ...tracks, guitar: structuredClone(STARTER_GROOVE.tracks.guitar) } }],
  ]);
  assert.equal(withHeld.tracks.guitar.bars[0][0].note, "C5");
  assert.equal(withHeld.tracks.bass.bars[0][0].note, "A2", "agents that succeeded are not retargeted");

  const fresh = await runCycleWith([
    ["agent_update", { target_cycle: 2, instrument: "guitar", band_note: "new line", fallback: false }],
    ["cycle_ready", { ...ready[1], tracks: { ...tracks, guitar: structuredClone(STARTER_GROOVE.tracks.guitar) } }],
  ]);
  assert.equal(fresh.tracks.guitar.bars[0][0].note, "A4", "a line the agent just wrote is used as sent");
});

test("midi router sends the guitar on channel 3 and Program Change for each patch", async () => {
  const sent = [];
  const port = { id: "p1", name: "Synth", send: (bytes) => sent.push([...bytes]) };
  const originalRequest = globalThis.navigator.requestMIDIAccess;
  globalThis.navigator.requestMIDIAccess = async () => ({ outputs: new Map([["p1", port]]) });
  try {
    const router = createMidiRouter();
    await router.initMidi();
    assert.equal(router.setEnabled(true), true);
    assert.deepEqual(sent.slice(0, 4), [[0xc0, 80], [0xc1, 38], [0xc2, 27], [0xc9, 25]], "defaults match the default patches");

    sent.length = 0;
    router.setProgram("drums", GM_PROGRAMS.drums.acoustic);
    assert.ok(sent.some((m) => m[0] === 0xc9 && m[1] === 0), "acoustic kit -> GM Standard kit on channel 10");

    sent.length = 0;
    router.setProgram("guitar", GM_PROGRAMS.guitar.distorted);
    router.setProgram("keys", GM_PROGRAMS.keys.organ);
    assert.ok(sent.some((m) => m[0] === 0xc2 && m[1] === 30), "guitar -> program 30");
    assert.ok(sent.some((m) => m[0] === 0xc0 && m[1] === 16), "keys -> program 16");

    sent.length = 0;
    const phrase = structuredClone(STARTER_GROOVE);
    router.scheduleStep({ phrase, barIdx: 0, stepIdx: 0, cowbellVel: 0 }, 1, 0.125, 0);
    const noteOns = sent.filter((m) => (m[0] & 0xf0) === 0x90);
    const guitarOn = noteOns.find((m) => (m[0] & 0x0f) === 2);
    assert.ok(guitarOn, "guitar note-on on channel index 2");
    assert.equal(guitarOn[1], 69, "A4");
    assert.ok(noteOns.some((m) => (m[0] & 0x0f) === 1), "bass still on channel index 1");
  } finally {
    globalThis.navigator.requestMIDIAccess = originalRequest;
  }
});
