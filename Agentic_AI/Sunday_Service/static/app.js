const MOCK_PACE_MS = 1000;
const MUSIC_BASELINE_GAIN = 0.55;
const CLOSING_LABELS = {
  final_movement: " · Final Movement",
  benediction: " · Closing Benediction",
  shout_climax: " · Shout Climax",
};

const form = document.getElementById("service-form");
const subjectInput = document.getElementById("subject-input");
const mockTtsToggle = document.getElementById("mock-tts-toggle");
const startButton = document.getElementById("start-button");
const errorBanner = document.getElementById("error-banner");
const stage = document.getElementById("stage");
const eruptionBanner = document.getElementById("eruption-banner");
const activeSubject = document.getElementById("active-subject");
const serviceStatus = document.getElementById("service-status");
const heatValue = document.getElementById("heat-value");
const organCueValue = document.getElementById("organ-cue-value");
const ttsTokensValue = document.getElementById("tts-tokens-value");
const transcript = document.getElementById("transcript");
const revealPanel = document.getElementById("reveal-panel");
const revealOutcome = document.getElementById("reveal-outcome");
const revealMood = document.getElementById("reveal-mood");
const revealSecretReason = document.getElementById("reveal-secret-reason");
const revealSummary = document.getElementById("reveal-summary");
const revealScoresBody = document.getElementById("reveal-scores-body");

let activeSource = null;
let eventQueue = [];
let draining = false;
let audioCtx = null;
let musicGain = null;
let activeBedSource = null;
let pendingStab = null;
const audioBuffers = new Map();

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

function heatToBand(heat) {
  if (heat <= 2) return "cold";
  if (heat <= 5) return "warming";
  if (heat <= 8) return "heightened";
  return "shout";
}

function applySanctuaryBand(band) {
  if (!band) {
    delete document.body.dataset.band;
    delete stage.dataset.band;
    stage.classList.remove("eruption");
    return;
  }
  document.body.dataset.band = band;
  stage.dataset.band = band;
  stage.classList.toggle("eruption", band === "shout");
}

function initAudio() {
  const AudioCtx = window.AudioContext || window.webkitAudioContext;
  if (!AudioCtx) return;
  if (!audioCtx) {
    audioCtx = new AudioCtx();
    musicGain = audioCtx.createGain();
    musicGain.gain.value = MUSIC_BASELINE_GAIN;
    musicGain.connect(audioCtx.destination);
  }
  if (audioCtx.state === "suspended") audioCtx.resume();
}

async function loadAudioBuffer(src) {
  if (audioBuffers.has(src)) return audioBuffers.get(src);
  const response = await fetch(src);
  if (!response.ok) throw new Error(`Failed to load audio (${response.status}): ${src}`);
  const decoded = await audioCtx.decodeAudioData(await response.arrayBuffer());
  audioBuffers.set(src, decoded);
  return decoded;
}

function stopLoopingBed() {
  if (!activeBedSource) return;
  try {
    activeBedSource.stop();
  } catch {}
  activeBedSource.disconnect();
  activeBedSource = null;
}

function stopOrganAudio() {
  stopLoopingBed();
  pendingStab = null;
}

async function playLoopingTrack(src, cueName) {
  organCueValue.textContent = cueName;
  if (!audioCtx || !musicGain) return;
  try {
    const buffer = await loadAudioBuffer(src);
    stopLoopingBed();
    const source = audioCtx.createBufferSource();
    source.buffer = buffer;
    source.loop = true;
    source.connect(musicGain);
    source.start();
    activeBedSource = source;
  } catch (err) {
    showError(err.message);
  }
}

async function playOneShotStab(src, cueName) {
  organCueValue.textContent = cueName;
  if (!audioCtx || !musicGain) return;
  try {
    const buffer = await loadAudioBuffer(src);
    const source = audioCtx.createBufferSource();
    source.buffer = buffer;
    source.loop = false;
    source.connect(musicGain);
    source.start();
  } catch (err) {
    showError(err.message);
  }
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

function formatPreacherTitle(data) {
  const closingTag = CLOSING_LABELS[data.closing_mode] || "";
  return `Preacher · Movement ${data.movement} (${data.vocal_direction})${closingTag}`;
}

function renderReveal(data) {
  const validOutcome = ["completed", "quenched", "shout"].includes(data?.outcome);
  const validText = ["mood", "secret_reason", "summary"].every(
    (key) => typeof data?.[key] === "string" && data[key].trim().length > 0
  );
  if (!validOutcome || !validText || !Array.isArray(data.turn_scores)) {
    showError("Invalid closing reveal payload.");
    return;
  }
  revealOutcome.textContent = data.outcome;
  revealOutcome.className = `outcome-badge ${data.outcome}`;
  revealMood.textContent = data.mood;
  revealSecretReason.textContent = data.secret_reason;
  revealSummary.textContent = data.summary;
  revealScoresBody.innerHTML = "";
  for (const row of data.turn_scores) {
    const tr = document.createElement("tr");
    for (const val of [row.movement, row.substance, row.resonance, row.heat_index]) {
      const td = document.createElement("td");
      td.textContent = String(val);
      tr.appendChild(td);
    }
    revealScoresBody.appendChild(tr);
  }
  revealPanel.hidden = false;
}

const EVENT_HANDLERS = {
  service_started(data) {
    activeSubject.textContent = data.subject;
    heatValue.textContent = String(data.heat_index);
    serviceStatus.textContent = data.mock_tts ? "Active (Mock TTS)" : "Active";
    applySanctuaryBand(heatToBand(data.heat_index));
  },
  async organ_cue(data) {
    if (data.error) {
      showError(data.error);
      return;
    }
    if (data.mode === "bed") {
      await playLoopingTrack(data.src, data.cue);
      return;
    }
    if (data.mode === "stab") {
      pendingStab = data;
      organCueValue.textContent = data.cue;
    }
  },
  async preacher_movement(data) {
    appendCard("preacher", formatPreacherTitle(data), data.spoken_text);
    await waitMs(MOCK_PACE_MS);
    if (pendingStab) {
      const stab = pendingStab;
      pendingStab = null;
      await playOneShotStab(stab.src, stab.cue);
    }
  },
  async congregation_feedback(data) {
    heatValue.textContent = String(data.heat_index);
    applySanctuaryBand(heatToBand(data.heat_index));
    const call = data.explicit_call ? `"${data.explicit_call}" (${data.callout_voice})` : "Silence";
    appendCard("congregation", `Congregation · Movement ${data.movement}`, `${call} — Cues: ${data.implicit_cues.join(", ")}`);
    await waitMs(MOCK_PACE_MS);
  },
  async shout_triggered(data) {
    applySanctuaryBand("shout");
    eruptionBanner.hidden = false;
    serviceStatus.textContent = "Shout Eruption!";
    await playLoopingTrack(data.src || "/static/audio/shout.mp3", "shout");
  },
  telemetry_update(data) {
    ttsTokensValue.textContent = String(data.tts_audio_tokens);
  },
  service_reveal(data) {
    renderReveal(data);
  },
  service_error(data) {
    stopOrganAudio();
    serviceStatus.textContent = "Error";
    showError(data.message);
    setControlsLocked(false);
  },
  service_ended(data) {
    stopOrganAudio();
    serviceStatus.textContent = `Ended (${data.outcome})`;
    setControlsLocked(false);
  },
};

async function handleQueuedEvent({ type, data }) {
  const handler = EVENT_HANDLERS[type];
  if (handler) await handler(data);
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

function resetStage(trimmedSubject) {
  stopOrganAudio();
  eventQueue = [];
  transcript.innerHTML = "";
  applySanctuaryBand(null);
  eruptionBanner.hidden = true;
  revealPanel.hidden = true;
  revealScoresBody.innerHTML = "";
  activeSubject.textContent = trimmedSubject;
  serviceStatus.textContent = "Connecting...";
  heatValue.textContent = "—";
  organCueValue.textContent = "None";
  ttsTokensValue.textContent = "0";
  setControlsLocked(true);
}

function startStream(trimmedSubject, mockTts) {
  if (activeSource) activeSource.close();
  resetStage(trimmedSubject);

  const params = new URLSearchParams({ subject: trimmedSubject, mock_tts: String(mockTts) });
  const source = new EventSource(`/api/service/stream?${params.toString()}`);
  activeSource = source;

  const eventNames = [
    "service_started",
    "organ_cue",
    "preacher_movement",
    "congregation_feedback",
    "shout_triggered",
    "telemetry_update",
    "service_reveal",
  ];
  for (const name of eventNames) {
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
  initAudio();
  startStream(check.trimmed, mockTtsToggle.checked);
});
