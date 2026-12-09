import { el } from "../dom.js";

// In King Wen order, so index + 1 is the hexagram number.
// Lines read bottom to top: 1 is yang, 0 is yin.
export const HEXAGRAMS = [
  ["111111", "Creative Force", "Heaven moves without tiring. Begin, and keep to what is right."],
  ["000000", "Receptive Earth", "The earth carries all things. Follow rather than lead."],
  ["100010", "Difficult Beginning", "A sprout meets hard soil. Seek helpers before advancing."],
  ["010001", "Youthful Folly", "The student must come to the teacher. Ask once, sincerely."],
  ["111010", "Waiting", "Clouds gather before rain. Eat, rest and be ready."],
  ["010111", "Conflict", "Being right is not the same as winning. Meet halfway."],
  ["010000", "The Army", "Water hides within the earth. Discipline serves a worthy leader."],
  ["000010", "Holding Together", "Water settles onto land. Join others while the door is open."],
  ["111011", "Small Restraint", "Wind in the sky, no rain yet. Refine small things."],
  ["110111", "Treading", "Step behind the tiger with courtesy, and it will not bite."],
  ["111000", "Peace", "Heaven and earth meet. Use the calm to build."],
  ["000111", "Standstill", "Heaven and earth part. Withdraw and keep your worth."],
  ["101111", "Fellowship", "Fire rises to heaven. Share your purpose in the open."],
  ["111101", "Great Possession", "The sun is high. Hold abundance with modesty."],
  ["001000", "Modesty", "The mountain rests below the earth. The humble finish well."],
  ["000100", "Enthusiasm", "Thunder wakes the ground. Move others by moving with them."],
  ["100110", "Following", "Thunder rests in the lake. Adapt, and know when to stop."],
  ["011001", "Repairing Decay", "What was neglected can be mended. Start with care."],
  ["110000", "Approach", "Good influence draws near. Welcome it before the season turns."],
  ["000011", "Contemplation", "The wind crosses the land. Look long before you act."],
  ["100101", "Biting Through", "An obstacle sits between the jaws. Decide clearly."],
  ["101001", "Grace", "Firelight on the mountain. Adorn, but do not mistake it for substance."],
  ["000001", "Splitting Apart", "The mountain wears away. This is no time to advance."],
  ["100000", "Return", "One light line returns. Welcome the fresh start gently."],
  ["100111", "Innocence", "Act without scheming, and little can fault you."],
  ["111001", "Great Taming", "Heaven held within the mountain. Gather strength and learning."],
  ["100001", "Nourishment", "Watch what you feed on, and what you say."],
  ["011110", "Great Excess", "The ridgepole sags. Act boldly, but lighten the load."],
  ["010010", "The Abyss", "Water fills each pit and flows on. Stay sincere in danger."],
  ["101101", "Clinging Fire", "Flame needs fuel. Know what you depend on."],
  ["001110", "Influence", "A lake rests on the mountain. Stay open, and be moved."],
  ["011100", "Duration", "Thunder and wind persist together. Keep your course."],
  ["001111", "Retreat", "Stepping back in good time is not defeat."],
  ["111100", "Great Power", "Thunder in heaven. Strength must walk with right conduct."],
  ["000101", "Progress", "The sun rises over the earth. Advance and be seen."],
  ["101000", "Darkened Light", "The sun sinks below. Keep your lamp covered and lit."],
  ["101011", "The Family", "Warmth spreads from the hearth. Order begins at home."],
  ["110101", "Opposition", "Fire climbs while the lake sinks. Agree on small matters."],
  ["001010", "Obstruction", "Water on the mountain. Turn back and find allies."],
  ["010100", "Deliverance", "The storm breaks. Forgive quickly and move on."],
  ["110001", "Decrease", "Give up a little below to strengthen what is above."],
  ["100011", "Increase", "Wind and thunder help each other. Cross the great water."],
  ["111110", "Breakthrough", "State the truth openly, without force."],
  ["011111", "Coming to Meet", "A small thing arrives with large appetite. Be watchful."],
  ["000110", "Gathering", "The lake collects the waters. Unite around something worthy."],
  ["011000", "Pushing Upward", "A tree grows through the soil, one ring at a time."],
  ["010110", "Exhaustion", "The lake has drained. Few words, steady heart."],
  ["011010", "The Well", "Towns change, the well remains. Draw all the way up."],
  ["101110", "Revolution", "Change when the day is ripe, and explain why."],
  ["011101", "The Cauldron", "Fire over wood cooks the meal. Transform and offer it."],
  ["100100", "Arousing Thunder", "The shock comes, then laughter. Keep hold of the cup."],
  ["001001", "Keeping Still", "Mountain upon mountain. Quiet the back and the mind."],
  ["001011", "Gradual Progress", "The tree on the mountain grows slowly and stands firm."],
  ["110100", "The Marrying Maiden", "You join on another's terms. See the end from the start."],
  ["101100", "Abundance", "The noon sun is full. Enjoy it without fearing evening."],
  ["001101", "The Wanderer", "A guest in strange lands travels lightly and politely."],
  ["011011", "Gentle Wind", "Soft and steady wind reaches everywhere."],
  ["110110", "Joyous Lake", "Two lakes refresh each other. Share delight honestly."],
  ["010011", "Dispersion", "Wind over water breaks up the ice. Let hardness dissolve."],
  ["110010", "Limitation", "The lake has banks. Set limits you can live with."],
  ["110011", "Inner Truth", "Sincerity reaches even pigs and fishes."],
  ["001100", "Small Excess", "The flying bird should stay low. Attend to details."],
  ["101010", "After Completion", "The crossing is made. Guard against carelessness now."],
  ["010101", "Before Completion", "The little fox is nearly across. Mind the last step."],
].map(([lines, name, text], index) => ({ number: index + 1, lines, name, text }));

const BY_LINES = new Map(HEXAGRAMS.map((hexagram) => [hexagram.lines, hexagram]));

const isYang = (sum) => sum % 2 === 1;
const isChanging = (sum) => sum === 6 || sum === 9;
const hexagramFor = (yang) => BY_LINES.get(yang.map(Number).join(""));

// Three coins, each worth 2 or 3.
const tossLine = (rng) => 6 + rng.int(2) + rng.int(2) + rng.int(2);

function drawHexagram(hexagram, sums) {
  const lines = [...hexagram.lines].map((bit, i) => {
    const classes = [bit === "1" ? "yang" : "yin"];
    if (sums && isChanging(sums[i])) classes.push("changing");
    return el("span", { class: classes.join(" ") });
  });

  return el("figure", { class: "hexagram" },
    el("div", { class: "hexagram-lines", "aria-hidden": "true" }, ...lines),
    el("figcaption", {}, `${hexagram.number}. ${hexagram.name}`),
  );
}

export default {
  id: "iching",
  name: "I Ching",
  sound: { wave: "sine", notes: [262, 330, 392] },

  cast(rng) {
    const sums = Array.from({ length: 6 }, () => tossLine(rng));
    const primary = hexagramFor(sums.map(isYang));
    const becoming = sums.some(isChanging)
      ? hexagramFor(sums.map((sum) => isYang(sum) !== isChanging(sum)))
      : null;
    return { sums, primary, becoming };
  },

  render({ sums, primary, becoming }, stage) {
    const pair = el("div", { class: "hexagram-pair" }, drawHexagram(primary, sums));
    if (becoming) pair.append(drawHexagram(becoming));
    stage.append(pair, el("p", {}, primary.text));

    if (!becoming) return;
    const changed = sums.flatMap((sum, i) => (isChanging(sum) ? [i + 1] : []));
    const noun = changed.length === 1 ? "line" : "lines";
    stage.append(
      el("p", {}, `Changing ${noun} ${changed.join(", ")}, counted from the bottom. Ahead: ${becoming.text}`),
    );
  },
};
