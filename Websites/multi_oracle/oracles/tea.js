import { el, svg } from "../dom.js";

export const SYMBOLS = [
  ["a bird", "news is on the wing"],
  ["a key", "something locked will open for you"],
  ["a ladder", "you'll climb, one rung at a time"],
  ["a ring", "a promise wants keeping"],
  ["a boat", "a little journey will do you good"],
  ["a tree", "slow, sturdy growth"],
  ["a heart", "somebody's fond of you"],
  ["a fish", "luck with money, a small catch"],
  ["a bell", "an announcement worth hearing"],
  ["a cat", "mind who's being sweet to your face"],
  ["a house", "comfort and a settled spell"],
  ["an anchor", "stay put, you're safe where you are"],
  ["a star", "a wish with real legs"],
  ["a mountain", "a big job, but not too big for you"],
  ["a snake", "watch your step and your tongue"],
  ["an umbrella", "help when the weather turns"],
  ["a horseshoe", "plain good luck"],
  ["a broom", "time for a clear-out"],
];

// Where a leaf settles says when it applies.
const DEPTHS = [
  { where: "near the rim", when: "Any day now", radius: 68 },
  { where: "halfway down", when: "In the coming weeks", radius: 44 },
  { where: "at the bottom", when: "Further along", radius: 14 },
];

const GOLDEN_ANGLE = 2.39996;

function drawClump({ angle, radius }) {
  const radians = (angle * Math.PI) / 180;
  const x = 100 + Math.cos(radians) * radius;
  const y = 100 + Math.sin(radians) * radius;

  return Array.from({ length: 22 }, (_, i) => {
    const spread = Math.sqrt(i) * 3.2;
    const turn = i * GOLDEN_ANGLE + radians;
    return svg("ellipse", {
      cx: x + Math.cos(turn) * spread,
      cy: y + Math.sin(turn) * spread,
      rx: 1.5 + (i % 3),
      ry: 1.2,
      transform: `rotate(${i * 47} ${x + Math.cos(turn) * spread} ${y + Math.sin(turn) * spread})`,
    });
  });
}

export default {
  id: "tea",
  name: "Tea Leaves",
  sound: { wave: "triangle", notes: [523, 659, 523] },

  cast(rng) {
    const remaining = [...SYMBOLS];
    const leaves = DEPTHS.map((depth) => {
      const [[symbol, meaning]] = remaining.splice(rng.int(remaining.length), 1);
      return { ...depth, symbol, meaning, angle: rng.int(360) };
    });
    return { leaves };
  },

  render({ leaves }, stage) {
    stage.append(
      svg("svg", { class: "teacup", viewBox: "0 0 240 200", "aria-hidden": "true" },
        svg("path", { class: "handle", d: "M188 70C240 60 240 140 188 130" }),
        svg("circle", { class: "china", cx: 100, cy: 100, r: 96 }),
        svg("circle", { class: "brew", cx: 100, cy: 100, r: 84 }),
        ...leaves.flatMap(drawClump),
      ),
      ...leaves.map(({ where, when, symbol, meaning }) =>
        el("p", {}, `${when}, dearie: ${symbol} ${where}, so ${meaning}.`)),
    );
  },
};
