const form = document.getElementById("battle-form");
const subjectInput = document.getElementById("subject-input");
const mockTtsToggle = document.getElementById("mock-tts-toggle");
const startBtn = document.getElementById("start-btn");
const errorBanner = document.getElementById("error-banner");
const battleStatus = document.getElementById("battle-status");
const battleSubject = document.getElementById("battle-subject");
const activeBeatEl = document.getElementById("active-beat");
const activeLightingEl = document.getElementById("active-lighting");
const roundIndicator = document.getElementById("round-indicator");
const telTokens = document.getElementById("tel-tokens");
const telTools = document.getElementById("tel-tools");
const telTts = document.getElementById("tel-tts");
const transcript = document.getElementById("transcript");

let activeSource = null;
let audioCtx = null;
let beatGain = null;
let beatSource = null;
let beatLoadSeq = 0;

function ensureAudioContext() {
  if (!audioCtx) {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (AudioCtx) {
      audioCtx = new AudioCtx();
      beatGain = audioCtx.createGain();
      beatGain.gain.value = 0.6;
      beatGain.connect(audioCtx.destination);
    }
  }
  if (audioCtx && audioCtx.state === "suspended") {
    audioCtx.resume();
  }
}

function stopBeat() {
  beatLoadSeq += 1;
  if (beatSource) {
    try { beatSource.stop(); } catch {}
    beatSource.disconnect();
    beatSource = null;
  }
}

async function switchBeat(url) {
  if (!url) return;
  const seq = ++beatLoadSeq;
  try {
    ensureAudioContext();
    if (!audioCtx) return;
    const res = await fetch(url);
    const buf = await audioCtx.decodeAudioData(await res.arrayBuffer());
    if (seq !== beatLoadSeq) return;
    if (beatSource) {
      try { beatSource.stop(); } catch {}
      beatSource.disconnect();
    }
    beatSource = audioCtx.createBufferSource();
    beatSource.buffer = buf;
    beatSource.loop = true;
    beatSource.connect(beatGain);
    beatSource.start(0);
  } catch {}
}

function applyStageLighting(theme, strobe) {
  document.body.className = `theme-${theme} strobe-${strobe}`;
  activeLightingEl.textContent = `${theme} / ${strobe}`;
}

async function playSfx(url) {
  if (!url) return;
  try {
    ensureAudioContext();
    const res = await fetch(url);
    const buf = await audioCtx.decodeAudioData(await res.arrayBuffer());
    const src = audioCtx.createBufferSource();
    src.buffer = buf;
    src.connect(audioCtx.destination);
    src.start(0);
  } catch {
    new Audio(url).play().catch(() => {});
  }
}

function showError(message) {
  errorBanner.textContent = message;
  errorBanner.classList.remove("hidden");
}

function clearError() {
  errorBanner.textContent = "";
  errorBanner.classList.add("hidden");
}

function setBattleLocked(locked) {
  mockTtsToggle.disabled = locked;
  startBtn.disabled = locked;
  subjectInput.disabled = locked;
}

function getOrCreateVerseCard(round, mc) {
  const cardId = `verse-${round}-${mc.replace(/\s+/g, "-").toLowerCase()}`;
  let card = document.getElementById(cardId);
  if (card) return card;

  card = document.createElement("article");
  card.id = cardId;
  card.className = `verse-card ${mc === "East Coast" ? "east" : "west"}`;

  const header = document.createElement("div");
  header.className = "verse-header";
  const title = document.createElement("span");
  title.textContent = `Round ${round} — ${mc}`;
  const badge = document.createElement("span");
  badge.className = "heat-badge";
  badge.textContent = "Heat: --/10";
  header.append(title, badge);

  const list = document.createElement("ol");
  list.className = "verse-bars";

  card.append(header, list);
  transcript.appendChild(card);
  return card;
}

function connectEventStream(sessionId) {
  if (activeSource) activeSource.close();
  activeSource = new EventSource(`/api/battle/${sessionId}/events`);

  activeSource.addEventListener("battle_started", (e) => {
    const data = JSON.parse(e.data);
    battleSubject.textContent = data.subject;
    battleStatus.classList.remove("hidden");
    roundIndicator.textContent = "Starting...";
  });

  activeSource.addEventListener("stage_beat", (e) => {
    const data = JSON.parse(e.data);
    activeBeatEl.textContent = data.name;
    switchBeat(data.file);
  });

  activeSource.addEventListener("stage_lighting", (e) => {
    const data = JSON.parse(e.data);
    applyStageLighting(data.theme, data.strobe);
  });

  activeSource.addEventListener("stage_error", (e) => {
    const data = JSON.parse(e.data);
    showError(`Stage ${data.control} rejected: ${data.message}`);
  });

  activeSource.addEventListener("telemetry_update", (e) => {
    const data = JSON.parse(e.data);
    telTokens.textContent = String(data.llm_tokens);
    telTools.textContent = String(data.tool_calls);
    telTts.textContent = String(data.tts_credits);
  });

  activeSource.addEventListener("moderator_intro", (e) => {
    const data = JSON.parse(e.data);
    roundIndicator.textContent = `Coin Toss: ${data.first_mc} goes first`;
    const card = document.createElement("article");
    card.className = "moderator-card";
    const title = document.createElement("strong");
    title.textContent = `MODERATOR (First up: ${data.first_mc})`;
    const body = document.createElement("p");
    body.textContent = data.text;
    card.append(title, body);
    transcript.appendChild(card);
  });

  activeSource.addEventListener("verse_bar", (e) => {
    const data = JSON.parse(e.data);
    roundIndicator.textContent = `Round ${data.round} of 3 — ${data.mc}`;
    const card = getOrCreateVerseCard(data.round, data.mc);
    const li = document.createElement("li");
    li.textContent = data.text;
    card.querySelector(".verse-bars").appendChild(li);
  });

  activeSource.addEventListener("heat_update", (e) => {
    const data = JSON.parse(e.data);
    const card = getOrCreateVerseCard(data.round, data.mc);
    const badge = card.querySelector(".heat-badge");
    badge.textContent = `Heat: ${data.heat_index}/10`;
    if (data.heat_index >= 8) badge.classList.add("hot");
  });

  activeSource.addEventListener("security_interrupt", (e) => {
    const data = JSON.parse(e.data);
    playSfx(data.sfx);
    roundIndicator.textContent = `MIC CUT — Round ${data.round} (${data.mc})`;
    const card = document.createElement("article");
    card.className = "security-card";
    card.innerHTML = `<strong>SECURITY INTERVENTION (Heat ${data.heat_index}/10)</strong>`;
    const msg = document.createElement("p");
    msg.textContent = data.message;
    card.appendChild(msg);
    transcript.appendChild(card);
  });

  activeSource.addEventListener("verdict", (e) => {
    const data = JSON.parse(e.data);
    roundIndicator.textContent = `Winner: ${data.winner} (${data.outcome})`;
    const card = document.createElement("article");
    card.className = "verdict-card";
    const title = document.createElement("strong");
    title.textContent = `JUDGES VERDICT: ${data.winner} wins by ${data.outcome}`;
    card.appendChild(title);
    if (data.scores) {
      const scoresEl = document.createElement("p");
      scoresEl.textContent = `Scores — East Coast: ${data.scores.east_coast}/100 | West Coast: ${data.scores.west_coast}/100`;
      card.appendChild(scoresEl);
    }
    const body = document.createElement("p");
    body.textContent = data.rationale;
    card.appendChild(body);
    transcript.appendChild(card);
    stopBeat();
    setBattleLocked(false);
    activeSource.close();
    activeSource = null;
  });

  activeSource.addEventListener("battle_complete", (e) => {
    const data = JSON.parse(e.data);
    roundIndicator.textContent = `Complete (${data.total_verses} verses)`;
    stopBeat();
    setBattleLocked(false);
    activeSource.close();
    activeSource = null;
  });

  activeSource.addEventListener("error", (e) => {
    const message = e.data ? JSON.parse(e.data).message : "Battle stream disconnected.";
    showError(message);
    stopBeat();
    setBattleLocked(false);
    if (activeSource) {
      activeSource.close();
      activeSource = null;
    }
  });
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  clearError();
  ensureAudioContext();

  const res = await fetch("/api/battle/start", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      subject: subjectInput.value,
      mock_tts: mockTtsToggle.checked,
    }),
  });

  const payload = await res.json();
  if (!res.ok) {
    showError(payload.error || "Invalid battle subject.");
    return;
  }

  transcript.innerHTML = "";
  setBattleLocked(true);
  connectEventStream(payload.session_id);
});
