import { el, svg } from "../dom.js";

// path: strokes in a 60 x 100 box.
// reversed: text for the inverted rune; absent when the rune cannot be reversed.
export const RUNES = [
  { name: "Fehu", path: "M18 5V95 M18 40L46 15 M18 62L46 37",
    upright: "Gold comes to your hall. Share it, lest it sour.",
    reversed: "The hoard leaks. Count your coins before you boast of them." },
  { name: "Uruz", path: "M15 95V5L45 35V95",
    upright: "The wild ox stirs in you. Take up the heavy work.",
    reversed: "Your strength sleeps. Rest it, and do not pick this fight." },
  { name: "Thurisaz", path: "M18 5V95 M18 28L46 50L18 72",
    upright: "A thorn guards the gate. Pause before you push through.",
    reversed: "You grasp the bramble by its teeth. Let go." },
  { name: "Ansuz", path: "M18 5V95 M18 8L46 30 M18 32L46 54",
    upright: "A wise voice speaks. Hear it to the last word.",
    reversed: "Crooked talk circles your fire. Trust slowly." },
  { name: "Raidho", path: "M16 95V5L44 25L16 48L46 95",
    upright: "The road is open and the wheel runs true. Set out.",
    reversed: "The axle groans. Mend your plan before the journey." },
  { name: "Kenaz", path: "M44 20L16 50L44 80",
    upright: "A torch is lit. What was hidden, you will now craft and know.",
    reversed: "The torch gutters. Do not carve what you cannot see." },
  { name: "Gebo", path: "M10 20L50 80 M50 20L10 80",
    upright: "Gift calls for gift. A bond is sealed between equals." },
  { name: "Wunjo", path: "M18 95V5L46 27L18 50",
    upright: "Joy sits at your table. Raise the horn and welcome it.",
    reversed: "The feast is thin. Seek true company, not loud company." },
  { name: "Hagalaz", path: "M14 5V95 M46 5V95 M14 38L46 62",
    upright: "Hail falls from a clear sky. Take shelter, then sow again." },
  { name: "Nauthiz", path: "M30 5V95 M12 36L48 64",
    upright: "Need bites hard. From it you will strike your own fire." },
  { name: "Isa", path: "M30 5V95",
    upright: "Ice holds the river. Stand still until the thaw." },
  { name: "Jera", path: "M34 14L14 36L34 58 M26 42L46 64L26 86",
    upright: "The year turns. What you planted, you now reap." },
  { name: "Eihwaz", path: "M30 5V95 M30 5L48 25 M30 95L12 75",
    upright: "The yew bends and does not break. Endure." },
  { name: "Perthro", path: "M46 12L31 30L16 12V88L31 70L46 88",
    upright: "The lot cup rattles. A secret tumbles in your favor.",
    reversed: "The dice stay hidden. Do not wager what you would miss." },
  { name: "Algiz", path: "M30 5V95 M30 48L8 18 M30 48L52 18",
    upright: "The elk raises its antlers. You are warded.",
    reversed: "Your shield hangs on the wall. Take it down and take care." },
  { name: "Sowilo", path: "M42 8L18 36L42 64L18 92",
    upright: "The sun breaks over the longship. Victory is near." },
  { name: "Tiwaz", path: "M30 5V95 M10 28L30 5L50 28",
    upright: "Stand for what is just, though it cost you a hand.",
    reversed: "The scales tilt. Ask if your cause is as true as you claim." },
  { name: "Berkano", path: "M16 5V95 M16 5L44 27L16 50L44 73L16 95",
    upright: "The birch buds. Something new asks for your tending.",
    reversed: "The sapling is crowded. Clear the ground around it." },
  { name: "Ehwaz", path: "M12 95V5L30 28L48 5V95",
    upright: "Horse and rider move as one. Go forward with your ally.",
    reversed: "The mount shies. Mend trust before you gallop." },
  { name: "Mannaz", path: "M12 95V5L48 40 M48 95V5L12 40",
    upright: "Your kin hold wisdom. Sit among them and ask.",
    reversed: "You row alone by choice. Call back your crew." },
  { name: "Laguz", path: "M22 95V5L46 30",
    upright: "The tide knows the way. Follow what you feel.",
    reversed: "Deep water churns. Do not sail on a troubled mind." },
  { name: "Ingwaz", path: "M30 20L52 50L30 80L8 50Z",
    upright: "The seed is whole in the dark earth. Its time comes." },
  { name: "Dagaz", path: "M10 20V80L50 20V80Z",
    upright: "Day breaks. The long night's question is answered." },
  { name: "Othala", path: "M12 95L48 45L30 20L12 45L48 95",
    upright: "The hearth of your forebears stands. Draw strength from home.",
    reversed: "An old claim binds you. Choose which burdens to inherit." },
];

export default {
  id: "runes",
  name: "Runes",
  sound: { wave: "sawtooth", notes: [110, 165, 220] },

  cast(rng) {
    const rune = rng.pick(RUNES);
    const isReversed = Boolean(rune.reversed) && rng.int(2) === 1;
    return {
      name: rune.name,
      path: rune.path,
      isReversed,
      text: isReversed ? rune.reversed : rune.upright,
    };
  },

  render({ name, path, isReversed, text }, stage) {
    const label = isReversed ? `${name}, reversed` : name;
    stage.append(
      el("div", { class: isReversed ? "rune-stone is-reversed" : "rune-stone" },
        svg("svg", { viewBox: "-6 -6 72 112", "aria-hidden": "true" },
          svg("path", { d: path }),
        ),
      ),
      el("h3", {}, label),
      el("p", {}, text),
    );
  },
};
