import { test } from "node:test";
import assert from "node:assert/strict";
import { createRng } from "../rng.js";
import magic8, { ANSWERS } from "../oracles/magic8.js";
import runes, { RUNES } from "../oracles/runes.js";
import iching, { HEXAGRAMS } from "../oracles/iching.js";
import tarot, { DECK } from "../oracles/tarot.js";
import astrology, { FALLBACKS, sunSign } from "../oracles/astrology.js";
import tea from "../oracles/tea.js";
import crystal, { VISIONS } from "../oracles/crystal.js";

// An rng that replays the given integers in order.
const scripted = (...values) => createRng(() => values.shift());

test("rng discards words that would bias the result", () => {
  // 2^32 - 1 is past the last full multiple of 3, so it is skipped.
  assert.equal(scripted(2 ** 32 - 1, 4).int(3), 1);
});

test("8 Ball has 10 positive, 5 noncommittal and 5 negative answers", () => {
  assert.deepEqual(Object.values(ANSWERS).map((list) => list.length), [10, 5, 5]);
  assert.equal(new Set(Object.values(ANSWERS).flat()).size, 20);
  assert.equal(magic8.cast(scripted(0)).answer, ANSWERS.positive[0]);
});

test("there are 24 runes and exactly the specified ones cannot be reversed", () => {
  assert.equal(RUNES.length, 24);
  assert.deepEqual(
    RUNES.filter((rune) => !rune.reversed).map((rune) => rune.name),
    ["Gebo", "Hagalaz", "Nauthiz", "Isa", "Jera", "Eihwaz", "Sowilo", "Ingwaz", "Dagaz"],
  );
});

test("a reversible rune can land reversed", () => {
  const result = runes.cast(scripted(0, 1));
  assert.equal(result.isReversed, true);
  assert.equal(result.text, RUNES[0].reversed);
});

test("a non-reversible rune never uses the reversal draw", () => {
  const gebo = RUNES.findIndex((rune) => rune.name === "Gebo");
  assert.equal(runes.cast(scripted(gebo)).isReversed, false);
});

test("64 distinct hexagrams, paired as the King Wen sequence requires", () => {
  assert.equal(new Set(HEXAGRAMS.map((h) => h.lines)).size, 64);
  const flip = (lines) => [...lines].reverse().join("");
  const invert = (lines) => [...lines].map((bit) => 1 - bit).join("");
  for (let i = 0; i < 64; i += 2) {
    const first = HEXAGRAMS[i].lines;
    const partner = flip(first) === first ? invert(first) : flip(first);
    assert.equal(HEXAGRAMS[i + 1].lines, partner, `pair starting at ${i + 1}`);
  }
});

test("stable lines give one hexagram", () => {
  // Coins 1,0,0 sum to 7 (stable yang) on every line.
  const result = iching.cast(scripted(...Array(6).fill([1, 0, 0]).flat()));
  assert.equal(result.primary.number, 1);
  assert.equal(result.becoming, null);
});

test("all old yang lines change Heaven into Earth", () => {
  const result = iching.cast(scripted(...Array(18).fill(1)));
  assert.deepEqual(result.sums, [9, 9, 9, 9, 9, 9]);
  assert.equal(result.primary.number, 1);
  assert.equal(result.becoming.number, 2);
});

test("only the changing line flips, counted from the bottom", () => {
  // Bottom line 6 (old yin), the other five 7: hexagram 44 becomes 1.
  const coins = [0, 0, 0, ...Array(5).fill([1, 0, 0]).flat()];
  const result = iching.cast(scripted(...coins));
  assert.equal(result.primary.number, 44);
  assert.equal(result.becoming.number, 1);
});

test("the tarot deck has 78 distinct cards", () => {
  assert.equal(new Set(DECK.map((card) => card.name)).size, 78);
});

test("a spread never repeats a card, even when the same number is drawn", () => {
  const { spread } = tarot.cast(scripted(0, 0, 0, 1, 0, 0));
  assert.deepEqual(spread.map((card) => card.name), DECK.slice(0, 3).map((card) => card.name));
  assert.deepEqual(spread.map((card) => card.isReversed), [false, true, false]);
});

test("tea leaves use three different symbols", () => {
  const { leaves } = tea.cast(scripted(0, 10, 0, 20, 0, 30));
  assert.equal(new Set(leaves.map((leaf) => leaf.symbol)).size, 3);
});

test("the crystal ball builds a vision from each list", () => {
  assert.deepEqual(crystal.cast(scripted(0, 0, 0)), {
    sight: VISIONS.sights[0], turn: VISIONS.turns[0], time: VISIONS.times[0],
  });
});

test("sun signs change on the right days", () => {
  assert.equal(sunSign(1, 1), "Capricorn");
  assert.equal(sunSign(1, 19), "Capricorn");
  assert.equal(sunSign(1, 20), "Aquarius");
  assert.equal(sunSign(2, 29), "Pisces");
  assert.equal(sunSign(3, 21), "Aries");
  assert.equal(sunSign(12, 31), "Capricorn");
});

test("astrology uses the API text and sends only the sign", async (t) => {
  const fetchMock = t.mock.method(globalThis, "fetch", async () =>
    Response.json({ data: { horoscope_data: "From the stars." } }));
  const result = await astrology.cast(scripted(), { month: 8, day: 1 });
  assert.deepEqual(result, { sign: "Leo", text: "From the stars.", isFallback: false });
  assert.match(fetchMock.mock.calls[0].arguments[0], /\?sign=leo$/);
});

test("astrology falls back when the service fails or answers oddly", async (t) => {
  for (const reply of [async () => { throw new Error("offline"); },
                       async () => new Response("", { status: 500 }),
                       async () => Response.json({ surprise: true })]) {
    t.mock.method(globalThis, "fetch", reply);
    const result = await astrology.cast(scripted(0), { month: 8, day: 1 });
    assert.equal(result.isFallback, true);
    assert.equal(result.text, FALLBACKS[0]);
  }
});
