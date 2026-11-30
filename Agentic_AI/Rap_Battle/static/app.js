const form = document.getElementById("battle-form");
const subjectInput = document.getElementById("subject-input");
const mockTtsToggle = document.getElementById("mock-tts-toggle");
const startBtn = document.getElementById("start-btn");
const errorBanner = document.getElementById("error-banner");
const battleStatus = document.getElementById("battle-status");
const battleSubject = document.getElementById("battle-subject");
const roundIndicator = document.getElementById("round-indicator");
const transcript = document.getElementById("transcript");

let activeSource = null;
let audioCtx = null;

function ensureAudioContext() {
  if (!audioCtx) {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (AudioCtx) audioCtx = new AudioCtx();
  }
  if (audioCtx && audioCtx.state === "suspended") {
    audioCtx.resume();
  }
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
    setBattleLocked(false);
    activeSource.close();
    activeSource = null;
  });

  activeSource.addEventListener("battle_complete", (e) => {
    const data = JSON.parse(e.data);
    roundIndicator.textContent = `Complete (${data.total_verses} verses)`;
    setBattleLocked(false);
    activeSource.close();
    activeSource = null;
  });

  activeSource.addEventListener("error", (e) => {
    const message = e.data ? JSON.parse(e.data).message : "Battle stream disconnected.";
    showError(message);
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
