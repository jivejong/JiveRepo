import { el } from "../dom.js";

const API = "https://freehoroscopeapi.com/api/v1/get-horoscope/daily";
const PROVIDER = "https://freehoroscopeapi.com/";
const TIMEOUT_MS = 6000;

// Tropical zodiac: [month, first day, sign that starts then]. Cusp dates are approximate.
const STARTS = [
  [1, 20, "Aquarius"], [2, 19, "Pisces"], [3, 21, "Aries"], [4, 20, "Taurus"],
  [5, 21, "Gemini"], [6, 21, "Cancer"], [7, 23, "Leo"], [8, 23, "Virgo"],
  [9, 23, "Libra"], [10, 23, "Scorpio"], [11, 22, "Sagittarius"], [12, 22, "Capricorn"],
];

export const FALLBACKS = [
  "The sky favors small repairs. Mend one thing and the rest will follow.",
  "A conversation you have been avoiding is shorter than you fear.",
  "Your stars advise patience before noon and boldness after.",
  "Someone nearby could use the advice you keep giving yourself.",
  "A good day to finish something rather than start it.",
  "Guard your time. Not every invitation is written in the stars.",
];

export function sunSign(month, day) {
  const latest = STARTS.findLast(([m, d]) => month > m || (month === m && day >= d));
  return (latest ?? STARTS.at(-1))[2];
}

// Storage can be blocked or full. The cache is a courtesy, so carry on without it.
function readCache(key) {
  try { return localStorage.getItem(key); } catch { return null; }
}

function writeCache(key, value) {
  try { localStorage.setItem(key, value); } catch { /* not cached */ }
}

// Returns today's text for the sign, or null if the service cannot provide it.
async function dailyReading(sign) {
  const key = `horoscope:${new Date().toLocaleDateString("en-CA")}:${sign}`;
  const cached = readCache(key);
  if (cached) return cached;

  try {
    const response = await fetch(`${API}?sign=${sign.toLowerCase()}`, {
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (!response.ok) return null;
    const text = (await response.json())?.data?.horoscope;
    if (typeof text !== "string" || !text.trim()) return null;
    writeCache(key, text);
    return text;
  } catch {
    return null;
  }
}

// Opens the birthday dialog. Resolves to { month, day }, or null if dismissed.
function askBirthday() {
  const dialog = document.querySelector("#birthday");
  const { month, day } = dialog.querySelector("form").elements;

  const fillDays = () => {
    const chosen = Number(day.value) || 1;
    const length = new Date(2000, Number(month.value), 0).getDate(); // leap year, so Feb has 29
    day.replaceChildren(...Array.from({ length }, (_, i) => new Option(i + 1)));
    day.value = Math.min(chosen, length);
  };
  month.onchange = fillDays;
  fillDays();

  dialog.returnValue = "";
  dialog.showModal();
  return new Promise((resolve) => {
    dialog.addEventListener("close", () => {
      resolve(dialog.returnValue === "ok"
        ? { month: Number(month.value), day: Number(day.value) }
        : null);
    }, { once: true });
  });
}

export default {
  id: "astrology",
  name: "Astrology",
  sound: { wave: "sine", notes: [392, 587, 784] },

  prepare: askBirthday,

  // Only the sign leaves the browser, never the birthday.
  async cast(rng, { month, day }) {
    const sign = sunSign(month, day);
    const text = await dailyReading(sign);
    return { sign, text: text ?? rng.pick(FALLBACKS), isFallback: text === null };
  },

  render({ sign, text, isFallback }, stage) {
    const source = isFallback
      ? el("p", { class: "fine-print" }, "The star service is unreachable, so the booth wrote this one.")
      : el("p", { class: "fine-print" },
          el("a", { href: PROVIDER, target: "_blank", rel: "noopener" }, "Powered by FreeHoroscopeAPI"));

    stage.append(
      el("h3", {}, sign),
      el("p", {}, text),
      source,
      el("p", { class: "fine-print" }, "For entertainment only."),
    );
  },
};