const MOCK_PACE_MS = 1000;
const MUSIC_BASELINE_GAIN = 0.55;
const SHOUT_BASELINE_GAIN = 1.0;
const MUSIC_DUCK_RATIO = 0.4;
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
const llmTokensValue = document.getElementById("llm-tokens-value");
const toolCallsValue = document.getElementById("tool-calls-value");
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
let activeStabSource = null;
let activeVoiceSource = null;
let activeMusicBaseline = MUSIC_BASELINE_GAIN;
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
    return;
  }
  document.body.dataset.band = band;
  stage.dataset.band = band;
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

function stopActiveStab() {
  if (!activeStabSource) return;
  try {
    activeStabSource.stop();
  } catch {}
  activeStabSource.disconnect();
  activeStabSource = null;
}

function setMusicDucking(ducked) {
  if (!audioCtx || !musicGain) return;
  const target = ducked ? activeMusicBaseline * MUSIC_DUCK_RATIO : activeMusicBaseline;
  const now = audioCtx.currentTime;
  musicGain.gain.cancelScheduledValues(now);
  musicGain.gain.setValueAtTime(musicGain.gain.value, now);
  musicGain.gain.linearRampToValueAtTime(target, now + 0.05);
}

function stopVoiceAudio() {
  if (activeVoiceSource) {
    try {
      activeVoiceSource.stop();
    } catch {}
    activeVoiceSource.disconnect();
    activeVoiceSource = null;
  }
  setMusicDucking(false);
}

function stopAllAudio() {
  stopLoopingBed();
  stopActiveStab();
  pendingStab = null;
  stopVoiceAudio();
}

function decodeBase64ToArrayBuffer(b64) {
  const binary = atob(b64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) {
    bytes[i] = binary.charCodeAt(i);
  }
  return bytes.buffer;
}

async function playVoiceBase64Wav(wavB64) {
  if (!audioCtx) {
    await waitMs(MOCK_PACE_MS);
    return;
  }
  let source = null;
  try {
    if (audioCtx.state === "suspended") await audioCtx.resume();
    const buffer = await audioCtx.decodeAudioData(decodeBase64ToArrayBuffer(wavB64));
    source = audioCtx.createBufferSource();
    source.buffer = buffer;
    source.connect(audioCtx.destination);
    activeVoiceSource = source;
    setMusicDucking(true);
    await new Promise((resolve) => {
      source.onended = resolve;
      source.start();
    });
  } catch {
    showError("Failed to play synthesized voice audio.");
  } finally {
    if (activeVoiceSource === source) activeVoiceSource = null;
    if (source) source.disconnect();
    setMusicDucking(false);
  }
}

async function playUtteranceAudio(data) {
  if (data.audio_error) {
    showError(data.audio_error);
    await waitMs(MOCK_PACE_MS);
    return;
  }
  if (data.audio_wav_b64) {
    await playVoiceBase64Wav(data.audio_wav_b64);
    return;
  }
  await waitMs(MOCK_PACE_MS);
}

async function playLoopingTrack(src, cueName, baselineGain = MUSIC_BASELINE_GAIN) {
  organCueValue.textContent = cueName;
  activeMusicBaseline = baselineGain;
  if (!activeVoiceSource) setMusicDucking(false);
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
  let source = null;
  try {
    if (audioCtx.state === "suspended") await audioCtx.resume();
    const buffer = await loadAudioBuffer(src);
    stopActiveStab();
    source = audioCtx.createBufferSource();
    source.buffer = buffer;
    source.loop = false;
    source.connect(musicGain);
    activeStabSource = source;
    await new Promise((resolve) => {
      source.onended = resolve;
      source.start();
    });
  } catch (err) {
    showError(err.message);
  } finally {
    if (activeStabSource === source) activeStabSource = null;
    if (source) source.disconnect();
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
  return `Preacher · Movement ${data.movement}${closingTag}`;
}

function renderReveal(data) {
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
    if (data.mode === "stab") {
      pendingStab = data;
      organCueValue.textContent = data.cue;
    }
  },
  async preacher_movement(data) {
    appendCard("preacher", formatPreacherTitle(data), data.spoken_text);
    const tasks = [playUtteranceAudio(data)];
    if (pendingStab) {
      const stab = pendingStab;
      pendingStab = null;
      tasks.push(playOneShotStab(stab.src, stab.cue));
    }
    await Promise.all(tasks);
  },
  async congregation_feedback(data) {
    heatValue.textContent = String(data.heat_index);
    applySanctuaryBand(heatToBand(data.heat_index));
    const call = data.explicit_call ? `"${data.explicit_call}" (${data.callout_voice})` : "Silence";
    appendCard("congregation", `Congregation · Movement ${data.movement}`, `${call} — Cues: ${data.implicit_cues.join(", ")}`);
    await playUtteranceAudio(data);
  },
  async shout_triggered(data) {
    applySanctuaryBand("shout");
    eruptionBanner.hidden = false;
    serviceStatus.textContent = "Shout Eruption!";
    await playLoopingTrack(data.src || "/static/audio/shout.mp3", "shout", SHOUT_BASELINE_GAIN);
  },
  telemetry_update(data) {
    llmTokensValue.textContent = String(data.llm_tokens);
    toolCallsValue.textContent = String(data.tool_calls);
    ttsTokensValue.textContent = String(data.tts_audio_tokens);
  },
  service_reveal(data) {
    renderReveal(data);
  },
  service_error(data) {
    stopAllAudio();
    serviceStatus.textContent = "Error";
    showError(data.message);
    setControlsLocked(false);
  },
  service_ended(data) {
    stopAllAudio();
    serviceStatus.textContent = `Ended (${data.outcome})`;
    setControlsLocked(false);
  },
};

async function drainQueue() {
  if (draining) return;
  draining = true;
  while (eventQueue.length > 0) {
    const { type, data } = eventQueue.shift();
    const handler = EVENT_HANDLERS[type];
    if (handler) await handler(data);
  }
  draining = false;
}

function enqueueEvent(type, rawData) {
  eventQueue.push({ type, data: JSON.parse(rawData) });
  drainQueue();
}

function resetStage(trimmedSubject) {
  activeMusicBaseline = MUSIC_BASELINE_GAIN;
  stopAllAudio();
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
  llmTokensValue.textContent = "0";
  toolCallsValue.textContent = "0";
  ttsTokensValue.textContent = "0";
  setControlsLocked(true);
}

function bindStreamListeners(source) {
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
    stopAllAudio();
    serviceStatus.textContent = "Error";
    showError("Service stream failed before completion.");
    setControlsLocked(false);
  };
}

function startStream(trimmedSubject, mockTts) {
  if (activeSource) activeSource.close();
  resetStage(trimmedSubject);

  const params = new URLSearchParams({ subject: trimmedSubject, mock_tts: String(mockTts) });
  const source = new EventSource(`/api/service/stream?${params.toString()}`);
  activeSource = source;
  bindStreamListeners(source);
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
