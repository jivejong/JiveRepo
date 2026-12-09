import { el } from "../dom.js";

export const VISIONS = {
  sights: [
    "a door painted the color of tangerines",
    "a stranger carrying far too many keys",
    "an envelope that has traveled a long way",
    "a staircase where there was only a wall",
    "a familiar face in an unfamiliar hat",
    "a lantern swinging over dark water",
    "a table set for one more guest",
    "a clock running gloriously backward",
  ],
  turns: [
    "It beckons you to be braver than usual.",
    "It carries an answer you stopped waiting for.",
    "It warns against signing anything in a hurry.",
    "It promises laughter where you expect a quarrel.",
    "It asks you to finish what you abandoned.",
    "It hides a favor that you must request aloud.",
  ],
  times: [
    "before the week is out",
    "when the moon next grows fat",
    "sooner than is comfortable",
    "on an utterly ordinary afternoon",
    "after one more sleepless night",
  ],
};

export default {
  id: "crystal",
  name: "Crystal Ball",
  sound: { wave: "sine", notes: [880, 1109, 1319, 1760] },

  cast(rng) {
    return {
      sight: rng.pick(VISIONS.sights),
      turn: rng.pick(VISIONS.turns),
      time: rng.pick(VISIONS.times),
    };
  },

  render({ sight, turn, time }, stage) {
    stage.append(
      el("div", { class: "scry", "aria-hidden": "true" }),
      el("p", {}, `The mists part! I see ${sight}, ${time}.`),
      el("p", {}, turn),
    );
  },
};
