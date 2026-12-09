import { el } from "./dom.js";
import { createRng } from "./rng.js";
import { paintSwirl } from "./swirl.js";
import { playCasting, playReveal, setSound } from "./sound.js";
import magic8 from "./oracles/magic8.js";
import runes from "./oracles/runes.js";
import iching from "./oracles/iching.js";
import tarot from "./oracles/tarot.js";
import astrology from "./oracles/astrology.js";
import tea from "./oracles/tea.js";
import crystal from "./oracles/crystal.js";

// To add an oracle: write its module, import it, and list it here.
const ORACLES = [magic8, runes, iching, tarot, astrology, tea, crystal];
const SUSPENSE_MS = 900;

const rng = createRng();
const form = document.querySelector("#counter");
const booth = document.querySelector("#booth");
const stage = document.querySelector("#stage");
const button = form.querySelector("button");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function showReading(oracle, result, { question, fateChose }) {
  const heading = fateChose ? `Fate chose ${oracle.name}` : oracle.name;
  const reading = el("div", { class: `reading reading-${oracle.id}` }, el("h2", {}, heading));
  if (question) reading.append(el("p", { class: "asked" }, `You asked: ${question}`));
  oracle.render(result, reading);
  stage.replaceChildren(reading);
}

function setCasting(isCasting) {
  booth.classList.toggle("is-casting", isCasting);
  document.body.classList.toggle("is-casting", isCasting);
}

async function reveal(oracle, input, context) {
  setCasting(true);
  playCasting();
  booth.scrollIntoView({ block: "nearest", behavior: reducedMotion.matches ? "auto" : "smooth" });

  // Some oracles take time to cast, so wait for both the result and the suspense.
  const [result] = await Promise.all([
    oracle.cast(rng, input),
    pause(reducedMotion.matches ? 0 : SUSPENSE_MS),
  ]);

  const show = () => showReading(oracle, result, context);
  if (document.startViewTransition && !reducedMotion.matches) document.startViewTransition(show);
  else show();
  playReveal(oracle.sound);
}

async function consult(event) {
  event.preventDefault();
  const data = new FormData(form);
  const chosen = ORACLES.find((oracle) => oracle.id === data.get("method"));
  const oracle = chosen ?? rng.pick(ORACLES);
  const context = { question: data.get("question").trim(), fateChose: !chosen };
  setSound(form.elements.sound.checked);

  button.disabled = true;
  try {
    // An oracle may need something from the visitor first. null means they backed out.
    const input = await oracle.prepare?.();
    if (input !== null) await reveal(oracle, input, context);
  } catch (error) {
    console.error(error);
    stage.replaceChildren(el("p", {}, "That oracle jammed. Press the button to try again."));
  } finally {
    setCasting(false);
    button.disabled = false;
  }
}

for (const { id, name } of ORACLES) form.elements.method.add(new Option(name, id));
form.addEventListener("submit", consult);
paintSwirl(document.querySelector("#swirl"));
