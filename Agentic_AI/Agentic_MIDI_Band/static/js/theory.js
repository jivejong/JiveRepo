export const MIN_BPM = 70;
export const MAX_BPM = 160;

const SHARP_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
const FLAT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"];
const LETTER_PC = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const MAJOR_ROOTS = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"];
const MINOR_ROOTS = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"];
const FLAT_MAJOR_PCS = new Set([1, 3, 5, 8, 10]);
const FLAT_MINOR_PCS = new Set([0, 2, 3, 5, 7, 10]);

const MODES = {
  major: {
    scale: [0, 2, 4, 5, 7, 9, 11],
    triads: ["", "m", "m", "", "", "m", "dim"],
    sevenths: ["maj7", "m7", "m7", "maj7", "7", "m7", "m7b5"],
    extras: { 0: ["7"] },
    defaults: [
      [0, "maj7"],
      [5, "m7"],
      [3, "maj7"],
      [4, "7"],
    ],
  },
  minor: {
    scale: [0, 2, 3, 5, 7, 8, 10],
    triads: ["m", "dim", "", "m", "m", "", ""],
    sevenths: ["m7", "m7b5", "maj7", "m7", "m7", "maj7", "7"],
    extras: { 4: ["", "7"] },
    defaults: [
      [0, "m7"],
      [5, "maj7"],
      [3, "m7"],
      [4, "7"],
    ],
  },
};

// Every key offered in the UI, e.g. "A minor".
export const KEY_NAMES = SHARP_NAMES.flatMap((_, pc) => [
  `${MAJOR_ROOTS[pc]} major`,
  `${MINOR_ROOTS[pc]} minor`,
]);

export function noteName(pc, flats) {
  return (flats ? FLAT_NAMES : SHARP_NAMES)[((pc % 12) + 12) % 12];
}

// "A minor", "Bb Major", "F#m", "C" -> { rootPc, mode, flats }, or null when the text is not a plain major/minor key.
export function parseKey(text) {
  const match = /^\s*([A-G])\s*([#b♯♭]?)\s*(major|minor|maj|min|m)?\s*$/i.exec(String(text ?? ""));
  if (!match) return null;
  const letter = match[1].toUpperCase();
  const accidental = match[2] === "♯" ? "#" : match[2] === "♭" || match[2] === "B" ? "b" : match[2];
  const rootPc = (LETTER_PC[letter] + (accidental === "#" ? 1 : accidental === "b" ? -1 : 0) + 12) % 12;
  const modeWord = (match[3] || "major").toLowerCase();
  const mode = modeWord.startsWith("min") || modeWord === "m" ? "minor" : "major";
  const flats = accidental === "b" || (accidental === "" && (mode === "major" ? FLAT_MAJOR_PCS : FLAT_MINOR_PCS).has(rootPc));
  return { rootPc, mode, flats: accidental === "#" ? false : flats };
}

// Maps any parseable key text onto the UI's canonical spelling ("Gb major" -> "F# major"), else null.
export function canonicalKey(text) {
  const key = parseKey(text);
  if (!key) return null;
  return `${(key.mode === "major" ? MAJOR_ROOTS : MINOR_ROOTS)[key.rootPc]} ${key.mode}`;
}

function chordSymbol(rootPc, suffix, flats) {
  return `${noteName(rootPc, flats)}${suffix}`;
}

// Chords that belong to a key: diatonic triads and sevenths, plus I7 in major and V / V7 in minor.
export function diatonicChords(keyText) {
  const key = parseKey(keyText);
  if (!key) return [];
  const mode = MODES[key.mode];
  const out = [];
  mode.scale.forEach((offset, degree) => {
    const rootPc = (key.rootPc + offset) % 12;
    const suffixes = [mode.triads[degree], mode.sevenths[degree], ...(mode.extras[degree] || [])];
    for (const suffix of suffixes) out.push(chordSymbol(rootPc, suffix, key.flats));
  });
  return [...new Set(out)];
}

export function defaultProgression(keyText) {
  const key = parseKey(keyText);
  if (!key) return null;
  const mode = MODES[key.mode];
  return mode.defaults.map(([degree, suffix]) =>
    chordSymbol((key.rootPc + mode.scale[degree]) % 12, suffix, key.flats),
  );
}

// Dropdown contents for one chord slot: the key's chords, plus the current chord if it is not one of them
// (the band can write chords such as "Am9" that are not in the list).
export function chordChoices(keyText, currentChord) {
  const choices = diatonicChords(keyText);
  if (currentChord && !choices.includes(currentChord)) choices.push(currentChord);
  return choices;
}

// "Cmaj7" -> { rootPc: 0, intervals: [0, 4, 7, 11] } (root, third, fifth, optional seventh), or null.
export function parseChord(symbol) {
  const match = /^([A-G])([#b]?)(.*)$/.exec(String(symbol ?? "").trim());
  if (!match) return null;
  const rootPc = (LETTER_PC[match[1]] + (match[2] === "#" ? 1 : match[2] === "b" ? -1 : 0) + 12) % 12;
  const quality = match[3].split("/")[0];
  const isDim = /^(dim|°|o)/.test(quality);
  const isHalfDim = /^(m7b5|ø)/.test(quality);
  const isMinor = !/^(maj|M|Δ)/.test(quality) && /^(min|m|-)/.test(quality);
  let third = isMinor || isDim || isHalfDim ? 3 : 4;
  if (/sus2/.test(quality)) third = 2;
  else if (/sus/.test(quality)) third = 5;
  let fifth = 7;
  if (isDim || isHalfDim || /b5/.test(quality)) fifth = 6;
  else if (/^(aug|\+)/.test(quality) || /#5/.test(quality)) fifth = 8;
  let seventh = null;
  if (/dim7|°7/.test(quality)) seventh = 9;
  else if (/(maj|M|Δ)(7|9|11|13)/.test(quality)) seventh = 11;
  else if (/(7|9|11|13)/.test(quality)) seventh = 10;
  const intervals = [0, third, fifth];
  if (seventh !== null) intervals.push(seventh);
  return { rootPc, intervals };
}

export function pitchToMidi(pitch) {
  const match = /^([A-G])(#|b)?([1-7])$/.exec(pitch);
  if (!match) return null;
  const accidental = match[2] === "#" ? 1 : match[2] === "b" ? -1 : 0;
  return (Number(match[3]) + 1) * 12 + LETTER_PC[match[1]] + accidental;
}

export function midiToPitch(midi, flats) {
  const clamped = Math.min(107, Math.max(24, midi));
  return `${noteName(clamped, flats)}${Math.floor(clamped / 12) - 1}`;
}

// Moves a note from one chord to another: chord tones map to the same chord tone of the new chord
// (root -> root, third -> third, ...), other notes keep their distance from the root. The closest octave wins.
function retargetMidi(midi, from, to) {
  const interval = (((midi % 12) - from.rootPc) % 12 + 12) % 12;
  const toneIdx = from.intervals.indexOf(interval);
  const targetInterval = toneIdx >= 0 ? to.intervals[toneIdx % to.intervals.length] : interval;
  const targetPc = (to.rootPc + targetInterval) % 12;
  const base = midi - (midi % 12) + targetPc;
  return [base - 12, base, base + 12].reduce((best, c) => (Math.abs(c - midi) < Math.abs(best - midi) ? c : best));
}

function retargetPitch(pitch, from, to, flats) {
  const midi = pitchToMidi(pitch);
  return midi === null ? pitch : midiToPitch(retargetMidi(midi, from, to), flats);
}

// Rounds and clamps to 70..160; null for blank or non-numeric input so the caller can revert.
export function clampBpm(raw) {
  if (raw === null || raw === undefined || String(raw).trim() === "") return null;
  const value = Math.round(Number(raw));
  if (!Number.isFinite(value)) return null;
  return Math.min(MAX_BPM, Math.max(MIN_BPM, value));
}

const RETARGET_INSTRUMENTS = ["bass", "keys", "guitar"];

function retargetBar(tracks, barIdx, from, to, flats, instruments) {
  for (const name of ["bass", "guitar"]) {
    if (!instruments.includes(name)) continue;
    for (const evt of tracks[name]?.bars?.[barIdx] || []) evt.note = retargetPitch(evt.note, from, to, flats);
  }
  if (!instruments.includes("keys")) return;
  for (const evt of tracks.keys?.bars?.[barIdx] || []) {
    evt.notes = [...new Set(evt.notes.map((n) => retargetPitch(n, from, to, flats)))];
  }
}

// Moves `tracks` (edited in place) from one chord progression onto another, bar by bar, for the named
// instruments. Used when the user edits chords, and when an agent failed and its previous line is held.
export function retargetTracks(tracks, fromChords, toChords, key, instruments = RETARGET_INSTRUMENTS) {
  const flats = parseKey(key)?.flats ?? false;
  toChords.forEach((chord, barIdx) => {
    const from = parseChord(fromChords[barIdx]);
    const to = parseChord(chord);
    if (chord !== fromChords[barIdx] && from && to) retargetBar(tracks, barIdx, from, to, flats, instruments);
  });
}

// Returns a copy of `phrase` with the user's edit applied. Changing the key without naming chords swaps in
// that key's default progression. Whenever a bar's chord changes, its bass, guitar and keys notes follow it
// so the band does not keep playing the old harmony.
export function editPhrase(phrase, edit) {
  const next = structuredClone(phrase);
  if (edit.bpm !== undefined) {
    const bpm = clampBpm(edit.bpm);
    if (bpm !== null) next.bpm = bpm;
  }
  let chords = edit.chords ? [...edit.chords] : null;
  if (edit.key !== undefined && edit.key !== phrase.key) {
    next.key = edit.key;
    chords = chords ?? defaultProgression(edit.key);
  }
  if (!chords) return next;
  retargetTracks(next.tracks, phrase.chords, chords, next.key);
  next.chords = chords;
  return next;
}
