const MOCK_PACE_MS = 1000;

const form = document.getElementById("service-form");
const subjectInput = document.getElementById("subject-input");
const mockTtsToggle = document.getElementById("mock-tts-toggle");
const startButton = document.getElementById("start-button");
const errorBanner = document.getElementById("error-banner");
const activeSubject = document.getElementById("active-subject");
const serviceStatus = document.getElementById("service-status");
const heatValue = document.getElementById("heat-value");
const ttsTokensValue = document.getElementById("tts-tokens-value");
const transcript = document.getElementById("transcript");

let activeSource = null;
let eventQueue = [];
let draining = false;

function showError(message) {
  errorBanner.textContent = message;
  errorBanner.hidden = false;
}

function clearError() {
  errorBanner.textContent = "";
  errorBanner.hidden = true;
}

function setControlsLocked(locked) {
  subjectInput.disabled = locked;
  mockTtsToggle.disabled = locked;
  startButton.disabled = locked;
}

function validateSubject(raw) {
  const trimmed = raw.trim();
  if (trimmed.length < 1 || trimmed.length > 100) {
    return { valid: false, trimmed, error: "Sermon subject must be 1 to 100 characters." };
  }
  return { valid: true, trimmed, error: "" };
}

function waitMs(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function appendCard(roleClass, title, body) {
  const card = document.createElement("article");
  card.className = `card ${roleClass}`;
  const heading = document.createElement("p");
  heading.className = "card-role";
  heading.textContent = title;
  const text = document.createElement("p");
  text.className = "card-text";
  text.textContent = body;
  card.append(heading, text);
  transcript.appendChild(card);
  card.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function handleQueuedEvent({ type, data }) {
  if (type === "service_started") {
    activeSubject.textContent = data.subject;
    heatValue.textContent = String(data.heat_index);
    serviceStatus.textContent = data.mock_tts ? "Active (Mock TTS)" : "Active";
    return;
  }
  if (type === "preacher_movement") {
    const closingTag = data.closing_mode === "final_movement" ? " · Final Movement" : "";
    appendCard("preacher", `Preacher · Movement ${data.movement} (${data.vocal_direction})${closingTag}`, data.spoken_text);
    await waitMs(MOCK_PACE_MS);
    return;
  }
  if (type === "congregation_feedback") {
    heatValue.textContent = String(data.heat_index);
    const call = data.explicit_call ? `"${data.explicit_call}" (${data.callout_voice})` : "Silence";
    const cues = data.implicit_cues.join(", ");
    appendCard("congregation", `Congregation · Movement ${data.movement}`, `${call} — Cues: ${cues}`);
    await waitMs(MOCK_PACE_MS);
    return;
  }
  if (type === "telemetry_update") {
    ttsTokensValue.textContent = String(data.tts_audio_tokens);
    return;
  }
  if (type === "service_error") {
    serviceStatus.textContent = "Error";
    showError(data.message);
    setControlsLocked(false);
    return;
  }
  if (type === "service_ended") {
    serviceStatus.textContent = `Ended (${data.outcome})`;
    setControlsLocked(false);
  }
}

async function drainQueue() {
  if (draining) return;
  draining = true;
  while (eventQueue.length > 0) {
    await handleQueuedEvent(eventQueue.shift());
  }
  draining = false;
}

function enqueueEvent(type, rawData) {
  eventQueue.push({ type, data: JSON.parse(rawData) });
  drainQueue();
}

function startStream(trimmedSubject, mockTts) {
  if (activeSource) activeSource.close();
  eventQueue = [];
  transcript.innerHTML = "";
  activeSubject.textContent = trimmedSubject;
  serviceStatus.textContent = "Connecting...";
  heatValue.textContent = "—";
  ttsTokensValue.textContent = "0";
  setControlsLocked(true);

  const params = new URLSearchParams({ subject: trimmedSubject, mock_tts: String(mockTts) });
  const source = new EventSource(`/api/service/stream?${params.toString()}`);
  activeSource = source;

  for (const name of ["service_started", "preacher_movement", "congregation_feedback", "telemetry_update"]) {
    source.addEventListener(name, (event) => enqueueEvent(name, event.data));
  }
  source.addEventListener("error", (event) => {
    if (event.data) {
      enqueueEvent("service_error", event.data);
      source.close();
      activeSource = null;
    }
  });
  source.addEventListener("service_ended", (event) => {
    enqueueEvent("service_ended", event.data);
    source.close();
    activeSource = null;
  });
  source.onerror = () => {
    if (activeSource !== source) return;
    source.close();
    activeSource = null;
    serviceStatus.textContent = "Error";
    showError("Service stream failed before completion.");
    setControlsLocked(false);
  };
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const check = validateSubject(subjectInput.value);
  if (!check.valid) {
    showError(check.error);
    return;
  }
  clearError();
  startStream(check.trimmed, mockTtsToggle.checked);
});
