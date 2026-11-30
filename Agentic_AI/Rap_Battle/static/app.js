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
  header.textContent = `Round ${round} — ${mc}`;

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

  activeSource.addEventListener("verse_bar", (e) => {
    const data = JSON.parse(e.data);
    roundIndicator.textContent = `Round ${data.round} of 3 — ${data.mc}`;
    const card = getOrCreateVerseCard(data.round, data.mc);
    const li = document.createElement("li");
    li.textContent = data.text;
    card.querySelector(".verse-bars").appendChild(li);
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
