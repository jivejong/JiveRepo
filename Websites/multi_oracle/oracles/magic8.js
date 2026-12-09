import { el } from "../dom.js";

export const ANSWERS = {
  positive: [
    "Yep.",
    "Oh, totally.",
    "Do it.",
    "Looks good.",
    "Bet on it.",
    "No contest.",
    "Green light.",
    "Sure thing.",
    "You got it.",
    "Big yes.",
  ],
  noncommittal: ["Ask later.", "Dunno.", "Too foggy.", "Maybe. Whatever.", "Shake again."],
  negative: ["Nope.", "Not a chance.", "Bad idea.", "Forget it.", "Hard no."],
};

const ALL_ANSWERS = Object.values(ANSWERS).flat();

export default {
  id: "magic8",
  name: "Magic 8 Ball",
  sound: { wave: "square", notes: [196, 147] },

  cast(rng) {
    return { answer: rng.pick(ALL_ANSWERS) };
  },

  render({ answer }, stage) {
    stage.append(
      el("div", { class: "eight-ball" },
        el("div", { class: "eight-ball-window" },
          el("p", { class: "eight-ball-answer" }, answer),
        ),
      ),
    );
  },
};
