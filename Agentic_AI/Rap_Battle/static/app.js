const form = document.getElementById("battle-form");
const subjectInput = document.getElementById("subject-input");
const barsSelect = document.getElementById("bars-select");
const roundsSelect = document.getElementById("rounds-select");
const heatThresholdSelect = document.getElementById("heat-threshold-select");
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
const mcBackdrop = document.getElementById("mc-backdrop");
const mcBackdropImg = document.getElementById("mc-backdrop-img");

const BASE_BEAT_GAIN = 0.8;
const DUCK_RATIO = 0.6;
const MOCK_BAR_INTERVAL_MS = 550;
const MOCK_SPOKEN_PAUSE_MS = 1800;
const TURN_PAUSE_MS = 2000;
const MIN_INTERRUPT_PLAYBACK_MS = 2500;
const MAX_INTERRUPT_BARS = 4;

let activeSource = null;
let audioCtx = null;
let beatGain = null;
let beatSource = null;
let beatLoadSeq = 0;
let lastBeatUrl = null;
const beatBufferCache = new Map();
let vocalSource = null;
let vocalResolve = null;

let currentRunId = 0;
let eventQueue = [];
let queueRunning = false;
let queueWake = null;
let verseStates = new Map();
let activeBarsPerVerse = 8;
let activeMaxRounds = 3;
let activeHeatThreshold = 9;

function ensureAudioContext() {
  if (!audioCtx) {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (AudioCtx) {
      audioCtx = new AudioCtx();
      beatGain = audioCtx.createGain();
      beatGain.gain.value = BASE_BEAT_GAIN;
      beatGain.connect(audioCtx.destination);
    }
  }
  if (audioCtx && audioCtx.state === "suspended") {
    audioCtx.resume();
  }
}

function setBeatDucked(ducked) {
  if (beatGain && audioCtx) {
    const target = ducked ? BASE_BEAT_GAIN * DUCK_RATIO : BASE_BEAT_GAIN;
    beatGain.gain.cancelScheduledValues(audioCtx.currentTime);
    beatGain.gain.setTargetAtTime(target, audioCtx.currentTime, 0.06);
  }
}

function setMcBackdrop(mc) {
  if (!mcBackdrop || !mcBackdropImg) return;
  if (mc === "East Coast") {
    mcBackdropImg.src = "/static/images/EastCoast.jpg";
    mcBackdrop.classList.add("visible");
  } else if (mc === "West Coast") {
    mcBackdropImg.src = "/static/images/WestCoast.jpg";
    mcBackdrop.classList.add("visible");
  } else {
    mcBackdrop.classList.remove("visible");
  }
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function stopVocal() {
  if (vocalSource) {
    vocalSource.onended = null;
    try { vocalSource.stop(); } catch {}
    vocalSource.disconnect();
    vocalSource = null;
  }
  if (vocalResolve) {
    const resolve = vocalResolve;
    vocalResolve = null;
    resolve();
  }
  setBeatDucked(false);
}

async function decodeBase64Audio(audioB64) {
  ensureAudioContext();
  if (!audioCtx) throw new Error("No AudioContext");
  const raw = atob(audioB64);
  const bytes = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i += 1) bytes[i] = raw.charCodeAt(i);
  return audioCtx.decodeAudioData(bytes.buffer);
}

function startVocalBuffer(buf) {
  stopVocal();
  return new Promise((resolve) => {
    vocalResolve = resolve;
    vocalSource = audioCtx.createBufferSource();
    vocalSource.buffer = buf;
    vocalSource.connect(audioCtx.destination);
    setBeatDucked(true);
    vocalSource.onended = () => {
      vocalSource = null;
      const done = vocalResolve;
      vocalResolve = null;
      setBeatDucked(false);
      if (done) done();
    };
    vocalSource.start(0);
  });
}

async function playVocalToEnd(audioB64, runId) {
  if (!audioB64 || runId !== currentRunId) return;
  try {
    const buf = await decodeBase64Audio(audioB64);
    if (runId !== currentRunId) return;
    await startVocalBuffer(buf);
  } catch {
    setBeatDucked(false);
  }
}

function stopBeat() {
  beatLoadSeq += 1;
  if (beatSource) {
    beatSource.onended = null;
    try { beatSource.stop(); } catch {}
    beatSource.disconnect();
    beatSource = null;
  }
}

async function switchBeat(url) {
  if (!url) return;
  lastBeatUrl = url;
  const seq = ++beatLoadSeq;
  try {
    ensureAudioContext();
    if (!audioCtx) return;
    if (audioCtx.state === "suspended") {
      await audioCtx.resume();
    }
    let buf = beatBufferCache.get(url);
    if (!buf) {
      const res = await fetch(url);
      if (!res.ok) throw new Error(`HTTP ${res.status} loading beat ${url}`);
      buf = await audioCtx.decodeAudioData(await res.arrayBuffer());
      beatBufferCache.set(url, buf);
    }
    if (seq !== beatLoadSeq) return;
    if (beatSource) {
      beatSource.onended = null;
      try { beatSource.stop(); } catch {}
      beatSource.disconnect();
      beatSource = null;
    }
    const nextSource = audioCtx.createBufferSource();
    nextSource.buffer = buf;
    nextSource.loop = true;
    nextSource.connect(beatGain);
    nextSource.onended = () => {
      if (beatSource === nextSource) {
        beatSource = null;
      }
    };
    beatSource = nextSource;
    setBeatDucked(Boolean(vocalSource));
    beatSource.start(0);
  } catch (err) {
    console.error("Failed to switch beat:", url, err);
  }
}

function applyStageLighting(theme, strobe) {
  document.body.className = `theme-${theme} strobe-${strobe}`;
  activeLightingEl.textContent = `${theme} / ${strobe}`;
}

async function playSfx(url, runId) {
  if (!url || runId !== currentRunId) return;
  try {
    ensureAudioContext();
    const res = await fetch(url);
    const buf = await audioCtx.decodeAudioData(await res.arrayBuffer());
    if (runId !== currentRunId) return;
    await new Promise((resolve) => {
      const src = audioCtx.createBufferSource();
      src.buffer = buf;
      src.connect(audioCtx.destination);
      const timer = setTimeout(resolve, Math.ceil(buf.duration * 1000) + 150);
      src.onended = () => {
        clearTimeout(timer);
        resolve();
      };
      src.start(0);
    });
  } catch {
    try {
      await new Audio(url).play();
    } catch {}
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
  barsSelect.disabled = locked;
  roundsSelect.disabled = locked;
  heatThresholdSelect.disabled = locked;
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

function updateHeatBadge(card, heatIndex) {
  if (heatIndex === null || heatIndex === undefined) return;
  const badge = card.querySelector(".heat-badge");
  badge.textContent = `Heat: ${heatIndex}/10`;
  if (heatIndex >= activeHeatThreshold) badge.classList.add("hot");
}

function resetPlaybackQueue() {
  currentRunId += 1;
  eventQueue = [];
  verseStates = new Map();
  stopVocal();
  stopBeat();
  setMcBackdrop(null);
  if (queueWake) {
    const wake = queueWake;
    queueWake = null;
    wake();
  }
}

function enqueueEvent(item) {
  eventQueue.push(item);
  if (queueWake) {
    const wake = queueWake;
    queueWake = null;
    wake();
  }
  if (!queueRunning) {
    processQueue(currentRunId);
  }
}

function getOrCreateVerseState(round, mc) {
  const key = `${round}:${mc}`;
  let state = verseStates.get(key);
  if (!state) {
    state = {
      type: "verse",
      round,
      mc,
      audioB64: null,
      bars: [],
      heatIndex: null,
      done: false,
      interrupted: false,
      waiters: [],
    };
    verseStates.set(key, state);
    enqueueEvent(state);
  }
  return state;
}

function notifyVerseState(state) {
  if (!state || state.waiters.length === 0) return;
  const waiters = state.waiters.splice(0);
  for (const resolve of waiters) resolve();
}

function waitForVerseUpdate(state, timeoutMs = null) {
  return new Promise((resolve) => {
    let timer = null;
    const onWake = () => {
      if (timer !== null) clearTimeout(timer);
      resolve();
    };
    state.waiters.push(onWake);
    if (timeoutMs !== null) {
      timer = setTimeout(() => {
        const idx = state.waiters.indexOf(onWake);
        if (idx !== -1) state.waiters.splice(idx, 1);
        resolve();
      }, timeoutMs);
    }
  });
}

async function playVerse(state, runId) {
  setMcBackdrop(state.mc);
  roundIndicator.textContent = `Round ${state.round} of ${activeMaxRounds} — ${state.mc}`;
  const card = getOrCreateVerseCard(state.round, state.mc);
  const barsList = card.querySelector(".verse-bars");

  if (!beatSource && lastBeatUrl) {
    await switchBeat(lastBeatUrl);
    if (runId !== currentRunId) return;
  }

  let vocalDonePromise = null;
  let barIntervalMs = MOCK_BAR_INTERVAL_MS;
  let audioDurationMs = 0;
  const maxInterruptBars = Math.max(1, Math.min(MAX_INTERRUPT_BARS, Math.ceil(activeBarsPerVerse / 2)));

  if (state.audioB64) {
    try {
      const buf = await decodeBase64Audio(state.audioB64);
      if (runId !== currentRunId) return;
      audioDurationMs = buf.duration * 1000;
      barIntervalMs = Math.max(300, audioDurationMs / activeBarsPerVerse);
      vocalDonePromise = startVocalBuffer(buf);
    } catch {
      setBeatDucked(false);
    }
  }

  const startedAt = performance.now();
  let shownCount = 0;

  while (runId === currentRunId) {
    while (shownCount >= state.bars.length && !state.done && runId === currentRunId) {
      await waitForVerseUpdate(state);
    }
    if (runId !== currentRunId) return;

    if (shownCount < state.bars.length) {
      const bar = state.bars[shownCount];
      const li = document.createElement("li");
      li.textContent = bar.text;
      barsList.appendChild(li);
      shownCount += 1;

      if (state.heatIndex !== null && !state.interrupted) {
        updateHeatBadge(card, state.heatIndex);
      }

      const targetWait = barIntervalMs;
      const sliceEnd = performance.now() + targetWait;
      while (runId === currentRunId) {
        const remaining = sliceEnd - performance.now();
        if (remaining <= 0) break;
        const elapsed = performance.now() - startedAt;
        if (state.interrupted && vocalDonePromise && elapsed >= MIN_INTERRUPT_PLAYBACK_MS && shownCount >= Math.min(state.bars.length, maxInterruptBars)) {
          break;
        }
        await waitForVerseUpdate(state, remaining);
      }
      if (runId !== currentRunId) return;

      if (state.interrupted && shownCount >= Math.min(state.bars.length, maxInterruptBars)) {
        break;
      }
    } else if (state.done) {
      break;
    }
  }

  if (runId !== currentRunId) return;

  if (state.interrupted) {
    if (vocalDonePromise) {
      const elapsed = performance.now() - startedAt;
      const minWait = Math.min(MIN_INTERRUPT_PLAYBACK_MS, audioDurationMs * 0.7);
      if (elapsed < minWait) {
        await sleep(minWait - elapsed);
      }
    }
    if (runId !== currentRunId) return;
    updateHeatBadge(card, state.heatIndex);
    stopVocal();
    stopBeat();
    return;
  }

  if (vocalDonePromise) {
    await vocalDonePromise;
  }
  if (runId !== currentRunId) return;

  while (!state.done && runId === currentRunId) {
    await waitForVerseUpdate(state);
  }
  if (runId !== currentRunId) return;

  updateHeatBadge(card, state.heatIndex);
  if (state.interrupted) {
    stopVocal();
    stopBeat();
    return;
  }

  await sleep(TURN_PAUSE_MS);
}

async function handleQueuedEvent(item, runId) {
  if (runId !== currentRunId) return;

  switch (item.type) {
    case "battle_started":
      activeBarsPerVerse = item.data.bars_per_verse || 8;
      activeMaxRounds = item.data.max_rounds || 3;
      activeHeatThreshold = item.data.heat_threshold || 9;
      battleSubject.textContent = item.data.subject;
      battleStatus.classList.remove("hidden");
      roundIndicator.textContent = "Starting...";
      break;

    case "stage_beat":
      activeBeatEl.textContent = item.data.name;
      await switchBeat(item.data.file);
      break;

    case "stage_lighting":
      applyStageLighting(item.data.theme, item.data.strobe);
      break;

    case "stage_error":
      showError(`Stage ${item.data.control} rejected: ${item.data.message}`);
      break;

    case "telemetry_update":
      telTokens.textContent = String(item.data.llm_tokens);
      telTools.textContent = String(item.data.tool_calls);
      telTts.textContent = String(item.data.tts_credits);
      break;

    case "tts_error":
      showError(item.data.message);
      break;

    case "moderator_intro": {
      setMcBackdrop(null);
      const data = item.data;
      roundIndicator.textContent = `Coin Toss: ${data.first_mc} goes first`;
      const card = document.createElement("article");
      card.className = "moderator-card";
      const title = document.createElement("strong");
      title.textContent = `MODERATOR (First up: ${data.first_mc})`;
      const body = document.createElement("p");
      body.textContent = data.text;
      card.append(title, body);
      transcript.appendChild(card);

      if (data.audio_b64) {
        await playVocalToEnd(data.audio_b64, runId);
      } else {
        await sleep(MOCK_SPOKEN_PAUSE_MS);
      }
      if (runId === currentRunId) await sleep(TURN_PAUSE_MS);
      break;
    }

    case "verse":
      await playVerse(item, runId);
      break;

    case "security_interrupt": {
      setMcBackdrop(null);
      const data = item.data;
      stopVocal();
      stopBeat();
      await playSfx(data.sfx, runId);
      if (runId !== currentRunId) return;
      roundIndicator.textContent = `MIC CUT — Round ${data.round} (${data.mc})`;
      const card = document.createElement("article");
      card.className = "security-card";
      card.innerHTML = `<strong>SECURITY INTERVENTION (Heat ${data.heat_index}/10)</strong>`;
      const msg = document.createElement("p");
      msg.textContent = data.message;
      card.appendChild(msg);
      transcript.appendChild(card);

      if (data.audio_b64) {
        await playVocalToEnd(data.audio_b64, runId);
      } else {
        await sleep(MOCK_SPOKEN_PAUSE_MS);
      }
      if (runId === currentRunId) await sleep(TURN_PAUSE_MS);
      break;
    }

    case "verdict": {
      setMcBackdrop(null);
      stopBeat();
      applyStageLighting("default", "off");
      const data = item.data;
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

      if (data.audio_b64) {
        await playVocalToEnd(data.audio_b64, runId);
      }
      if (runId !== currentRunId) return;
      setBattleLocked(false);
      break;
    }

    case "error":
      setMcBackdrop(null);
      showError(item.message);
      stopVocal();
      stopBeat();
      setBattleLocked(false);
      break;
  }
}

async function processQueue(runId) {
  queueRunning = true;
  try {
    while (runId === currentRunId) {
      if (eventQueue.length === 0) {
        if (!activeSource) break;
        await new Promise((resolve) => {
          queueWake = resolve;
        });
        continue;
      }
      const item = eventQueue.shift();
      await handleQueuedEvent(item, runId);
    }
  } finally {
    if (runId === currentRunId) {
      queueRunning = false;
    }
  }
}

function closeEventStream() {
  if (activeSource) {
    activeSource.close();
    activeSource = null;
  }
  if (queueWake) {
    const wake = queueWake;
    queueWake = null;
    wake();
  }
}

function connectEventStream(sessionId) {
  closeEventStream();
  resetPlaybackQueue();

  let streamFinished = false;
  activeSource = new EventSource(`/api/battle/${sessionId}/events`);

  activeSource.addEventListener("battle_started", (e) => {
    enqueueEvent({ type: "battle_started", data: JSON.parse(e.data) });
  });

  activeSource.addEventListener("stage_beat", (e) => {
    enqueueEvent({ type: "stage_beat", data: JSON.parse(e.data) });
  });

  activeSource.addEventListener("stage_lighting", (e) => {
    enqueueEvent({ type: "stage_lighting", data: JSON.parse(e.data) });
  });

  activeSource.addEventListener("stage_error", (e) => {
    enqueueEvent({ type: "stage_error", data: JSON.parse(e.data) });
  });

  activeSource.addEventListener("telemetry_update", (e) => {
    enqueueEvent({ type: "telemetry_update", data: JSON.parse(e.data) });
  });

  activeSource.addEventListener("tts_error", (e) => {
    enqueueEvent({ type: "tts_error", data: JSON.parse(e.data) });
  });

  activeSource.addEventListener("moderator_intro", (e) => {
    enqueueEvent({ type: "moderator_intro", data: JSON.parse(e.data) });
  });

  activeSource.addEventListener("verse_audio", (e) => {
    const data = JSON.parse(e.data);
    const state = getOrCreateVerseState(data.round, data.mc);
    state.audioB64 = data.audio_b64 || null;
    notifyVerseState(state);
  });

  activeSource.addEventListener("verse_bar", (e) => {
    const data = JSON.parse(e.data);
    const state = getOrCreateVerseState(data.round, data.mc);
    state.bars.push({ bar_index: data.bar_index, text: data.text });
    notifyVerseState(state);
  });

  activeSource.addEventListener("heat_update", (e) => {
    const data = JSON.parse(e.data);
    const state = getOrCreateVerseState(data.round, data.mc);
    state.heatIndex = data.heat_index;
    notifyVerseState(state);
  });

  activeSource.addEventListener("verse_complete", (e) => {
    const data = JSON.parse(e.data);
    const state = getOrCreateVerseState(data.round, data.mc);
    state.done = true;
    notifyVerseState(state);
  });

  activeSource.addEventListener("security_interrupt", (e) => {
    const data = JSON.parse(e.data);
    const state = getOrCreateVerseState(data.round, data.mc);
    state.interrupted = true;
    state.done = true;
    notifyVerseState(state);
    enqueueEvent({ type: "security_interrupt", data });
  });

  activeSource.addEventListener("verdict", (e) => {
    streamFinished = true;
    enqueueEvent({ type: "verdict", data: JSON.parse(e.data) });
  });

  activeSource.addEventListener("battle_complete", () => {
    streamFinished = true;
    closeEventStream();
  });

  activeSource.addEventListener("error", (e) => {
    if (streamFinished) {
      closeEventStream();
      return;
    }
    streamFinished = true;
    const message = e.data ? JSON.parse(e.data).message : "Battle stream disconnected.";
    closeEventStream();
    for (const state of verseStates.values()) {
      state.done = true;
      notifyVerseState(state);
    }
    enqueueEvent({ type: "error", message });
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
      bars_per_verse: Number(barsSelect.value),
      max_rounds: Number(roundsSelect.value),
      heat_threshold: Number(heatThresholdSelect.value),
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
