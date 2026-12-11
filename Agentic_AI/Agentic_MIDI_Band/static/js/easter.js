const COWBELL_PROMPTS = new Set(["more cowbell"]);
const ROLL_PROMPTS = new Set(["rick roll", "rickroll", "rick astley"]);

function normalizePrompt(raw) {
  return String(raw ?? "")
    .toLowerCase()
    .replace(/[^a-z\s]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

// Returns "cowbell", "rickroll", or null. Matches the whole prompt, so a real
// request that merely mentions the words still goes to the band.
export function detectEasterEgg(raw) {
  const text = normalizePrompt(raw);
  if (COWBELL_PROMPTS.has(text)) return "cowbell";
  if (ROLL_PROMPTS.has(text)) return "rickroll";
  return null;
}

// Fixed cowbell groove layered over whatever phrase is active (LLM cycles never
// touch it). Returns velocity 0..1 for a bar/step, 0 for a rest.
export function cowbellVelocity(barIdx, stepIdx) {
  if (stepIdx === 0) return 1;
  if (stepIdx % 4 === 0) return 0.8;
  if (stepIdx === 10) return 0.55;
  if (barIdx === 3 && (stepIdx === 14 || stepIdx === 15)) return 0.5;
  return 0;
}
