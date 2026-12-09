import { el, svg } from "../dom.js";

const POSITIONS = ["Past", "Present", "Future"];

// [name, upright meaning, reversed meaning], numbered from 0.
const MAJORS = [
  ["The Fool", "A leap taken with an open heart.", "A leap taken without looking."],
  ["The Magician", "You hold every tool you need.", "Clever tricks hide an empty hand."],
  ["The High Priestess", "Your quiet knowing is correct.", "You are talking over your own intuition."],
  ["The Empress", "Abundance grows where you tend it.", "Care for others has left you unfed."],
  ["The Emperor", "Structure and a firm hand win the day.", "Control has hardened into stubbornness."],
  ["The Hierophant", "Learn from those who walked before.", "The old rule no longer serves you."],
  ["The Lovers", "A choice made wholeheartedly unites.", "Two wishes pull in opposite directions."],
  ["The Chariot", "Willpower steers you to victory.", "The horses run and nobody holds the reins."],
  ["Strength", "Gentleness tames what force cannot.", "Self-doubt lets the beast pace."],
  ["The Hermit", "Step away and light your own lamp.", "Solitude has turned into hiding."],
  ["Wheel of Fortune", "The wheel turns in your favor.", "A low turn of the wheel. It still turns."],
  ["Justice", "Truth is weighed and found fair.", "The scales have a thumb upon them."],
  ["The Hanged Man", "Pause, and see it upside down.", "A delay that no longer teaches anything."],
  ["Death", "An ending clears the stage.", "You cling to what has already closed."],
  ["Temperance", "Patient mixing makes the potion.", "Too much of one thing spoils the brew."],
  ["The Devil", "Name the habit that holds your chain.", "The chain loosens. Slip free."],
  ["The Tower", "Sudden lightning topples a false wall.", "The cracks show. Repair or retreat."],
  ["The Star", "Hope returns, clear and cool.", "The light is there, though you look down."],
  ["The Moon", "Shadows deceive. Walk slowly.", "The fog lifts and fears shrink."],
  ["The Sun", "Joy, warmth and plain success.", "Success is near, behind a passing cloud."],
  ["Judgement", "A calling sounds. Answer it.", "You judge yourself too harshly to rise."],
  ["The World", "A circle closes in triumph.", "One last step remains unfinished."],
];

// Minor meanings combine what the rank says with where the suit says it.
const SUITS = [
  { name: "Wands", where: "in your ambitions" },
  { name: "Cups", where: "in matters of the heart" },
  { name: "Swords", where: "in your thoughts and quarrels" },
  { name: "Pentacles", where: "in your money and craft" },
];

const RANKS = [
  ["Ace", "A bright beginning stirs", "A false start sputters"],
  ["Two", "A balance is struck", "Indecision lingers"],
  ["Three", "Shared effort bears fruit", "Crossed purposes cause trouble"],
  ["Four", "A steady rest takes hold", "Restlessness creeps in"],
  ["Five", "A struggle tests you", "A struggle begins to ease"],
  ["Six", "Generous help arrives", "An old debt weighs"],
  ["Seven", "Patience is rewarded", "Doubt clouds the view"],
  ["Eight", "Swift progress builds", "Progress snags"],
  ["Nine", "Fulfillment is close", "Worry outruns the facts"],
  ["Ten", "A full cycle completes", "A heavy load asks to be set down"],
  ["Page", "Curious news appears", "Idle gossip spreads"],
  ["Knight", "Bold action charges ahead", "Haste makes a mess"],
  ["Queen", "Wise care prevails", "Care turns to fretting"],
  ["King", "Mature command is shown", "Pride rules too loudly"],
];

const ROMAN = ["0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
  "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI"];

export const DECK = [
  ...MAJORS.map(([name, upright, reversed], number) =>
    ({ name, upright, reversed, emblem: "Major", rank: ROMAN[number] })),
  ...SUITS.flatMap((suit) =>
    RANKS.map(([rank, up, down]) => ({
      name: `${rank} of ${suit.name}`,
      upright: `${up} ${suit.where}.`,
      reversed: `${down} ${suit.where}.`,
      emblem: suit.name,
      rank,
    }))),
];

// Our own simple emblems, in a 60 x 60 box.
const EMBLEMS = {
  Major: "M30 5L37 23L56 24L41 36L46 55L30 44L14 55L19 36L4 24L23 23Z",
  Wands: "M18 54L42 8 M42 8L52 12 M36 20L26 14 M30 31L42 34",
  Cups: "M14 10H46C46 28 40 36 30 36S14 28 14 10Z M30 36V50 M18 52H42",
  Swords: "M30 4L36 14V40H24V14Z M16 40H44 M30 40V54",
  Pentacles: "M30 5A25 25 0 1 0 30.1 5Z M30 12L41 46L12 25H48L19 46Z",
};

function drawCard({ emblem, rank, isReversed }) {
  return el("div", { class: isReversed ? "card is-reversed" : "card" },
    el("div", { class: "card-face" },
      el("span", {}, rank),
      svg("svg", { viewBox: "0 0 60 60" }, svg("path", { d: EMBLEMS[emblem] })),
    ),
    el("div", { class: "card-back" }),
  );
}

export default {
  id: "tarot",
  name: "Tarot",
  sound: { wave: "sine", notes: [294, 370, 440, 587] },

  // Each card leaves the deck as it is drawn, so none can repeat.
  cast(rng) {
    const deck = [...DECK];
    const spread = POSITIONS.map((position) => {
      const [card] = deck.splice(rng.int(deck.length), 1);
      const isReversed = rng.int(2) === 1;
      return { ...card, position, isReversed, text: isReversed ? card.reversed : card.upright };
    });
    return { spread };
  },

  render({ spread }, stage) {
    stage.append(
      el("div", { class: "spread", "aria-hidden": "true" }, ...spread.map(drawCard)),
      el("dl", {}, ...spread.flatMap(({ position, name, isReversed, text }) => [
        el("dt", {}, `${position}: ${name}${isReversed ? ", reversed" : ""}`),
        el("dd", {}, text),
      ])),
    );
  },
};
