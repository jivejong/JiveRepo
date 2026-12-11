import { retargetTracks } from "./theory.js";

const MAX_REQUEST_LEN = 200;

function validateUserRequest(raw) {
  const trimmed = typeof raw === "string" ? raw.trim() : "";
  if (!trimmed) {
    return { ok: false, error: "Request cannot be empty (1 to 200 characters required)." };
  }
  if (trimmed.length > MAX_REQUEST_LEN) {
    return { ok: false, error: `Request too long (${trimmed.length} chars; max ${MAX_REQUEST_LEN}).` };
  }
  return { ok: true, value: trimmed };
}

function parseSseBlock(block) {
  let eventName = "message";
  const dataLines = [];
  for (const line of block.split("\n")) {
    if (line.startsWith("event:")) eventName = line.slice(6).trim();
    else if (line.startsWith("data:")) dataLines.push(line.slice(5).trimStart());
  }
  if (dataLines.length === 0) return null;
  try {
    return { event: eventName, data: JSON.parse(dataLines.join("\n")) };
  } catch {
    return null;
  }
}

function extractSseEvents(buffer) {
  const normalized = buffer.replace(/\r\n/g, "\n");
  const parts = normalized.split("\n\n");
  const remainder = parts.pop() || "";
  const events = [];
  for (const part of parts) {
    if (!part.trim()) continue;
    const parsed = parseSseBlock(part);
    if (parsed) events.push(parsed);
  }
  return { events, remainder };
}

export function createSessionController({
  initialPhrase,
  scheduler,
  fetchImpl = globalThis.fetch,
  onAgentUpdate,
  onStatusChange,
  onCycleStateChange,
}) {
  let activePhrase = structuredClone(initialPhrase);
  let nextCycle = (initialPhrase.target_cycle || 1) + 1;
  let phraseEpoch = 0;
  let inFlight = false;
  let staged = false;
  let inFlightEpoch = -1;
  let abortController = null;
  let queuedRequest = null;
  let autoJamCap = 8;
  let autoJamEnabled = false;
  let autoJamRemaining = autoJamCap;

  function emitCycleState() {
    onCycleStateChange?.({
      inFlight,
      staged,
      queuedRequest,
      autoJamEnabled,
      autoJamRemaining,
    });
  }

  function setAutoJamCap(cap) {
    autoJamCap = cap;
    if (!autoJamEnabled) autoJamRemaining = cap;
    emitCycleState();
  }

  function abortInFlight() {
    if (abortController) abortController.abort();
    abortController = null;
    inFlight = false;
    inFlightEpoch = -1;
    emitCycleState();
  }

  function reset(phrase = initialPhrase, { preserveAutoJam = false } = {}) {
    abortInFlight();
    activePhrase = structuredClone(phrase);
    nextCycle = (phrase.target_cycle || 1) + 1;
    phraseEpoch = 0;
    staged = false;
    queuedRequest = null;
    if (!preserveAutoJam) {
      autoJamEnabled = false;
      autoJamRemaining = autoJamCap;
    }
    emitCycleState();
  }

  // The user edited the live phrase (bpm / key / chords): any cycle composed from the old state is now stale.
  function notifyPhraseEdited(phrase) {
    activePhrase = phrase;
    const discarded = inFlight || staged;
    abortInFlight();
    staged = false;
    emitCycleState();
    if (discarded) onStatusChange?.("EDIT APPLIED // PENDING CYCLE DISCARDED", "warn");
  }

  function handleBarOneStepZero({ phrase, swapped }) {
    phraseEpoch += 1;
    if (swapped) {
      activePhrase = phrase;
      staged = false;
      emitCycleState();
      onStatusChange?.(`PLAYING // CYCLE ${phrase.target_cycle} ACTIVE (${phrase.bpm} BPM)`, "ok");
    } else if (inFlight && inFlightEpoch < phraseEpoch) {
      abortInFlight();
      onStatusChange?.("CYCLE MISSED BAR 4 // REPEATING CURRENT GROOVE", "warn");
    }
    if (queuedRequest) {
      const nextReq = queuedRequest;
      queuedRequest = null;
      emitCycleState();
      triggerCycle(nextReq);
      return;
    }
    if (autoJamEnabled && autoJamRemaining > 0 && !inFlight && !staged) {
      triggerCycle("", { fromAutoJam: true });
    }
  }

  // An agent that failed holds its previous line, which is written for the old chords: move it onto the new
  // ones. A server that sends no guitar track at all (older build) is treated the same way, so the guitar stays.
  function buildStagedPhrase(data, state) {
    const phrase = { ...data, user_request: "", tracks: { ...data.tracks } };
    const held = new Set(state.held);
    if (!phrase.tracks.guitar && state.sentTracks.guitar) {
      phrase.tracks.guitar = structuredClone(state.sentTracks.guitar);
      held.add("guitar");
    }
    retargetTracks(phrase.tracks, state.sentChords, phrase.chords, phrase.key, [...held]);
    return phrase;
  }

  function handleSseEvent(evt, reqEpoch, state) {
    if (evt.event === "agent_update") {
      if (evt.data.fallback) state.held.add(evt.data.instrument);
      onAgentUpdate?.(evt.data);
      return;
    }
    if (evt.event === "cycle_ready") {
      if (phraseEpoch !== reqEpoch) {
        state.late = true;
        onStatusChange?.("LATE CYCLE IGNORED // REPEATING CURRENT GROOVE", "warn");
        return;
      }
      scheduler.stagePendingPhrase(buildStagedPhrase(evt.data, state));
      staged = true;
      nextCycle = evt.data.target_cycle + 1;
      state.ready = true;
      emitCycleState();
      onStatusChange?.(`CYCLE ${evt.data.target_cycle} STAGED // SWAPPING ON BAR 1`, "ok");
      return;
    }
    if (evt.event === "cycle_error") {
      state.error = true;
      onStatusChange?.(`FALLBACK // ${evt.data.reason || "Cycle failed; repeating current groove."}`, "warn");
    }
  }

  async function consumeSseBody(body, reqEpoch, state) {
    const reader = body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
      const { value, done } = await reader.read();
      if (value) buffer += decoder.decode(value, { stream: !done });
      if (done) buffer += decoder.decode();
      const input = done && buffer.trim() ? `${buffer}\n\n` : buffer;
      const parsed = extractSseEvents(input);
      buffer = parsed.remainder;
      for (const evt of parsed.events) handleSseEvent(evt, reqEpoch, state);
      if (done) break;
    }
  }

  function postCycleRequest(userRequest, signal) {
    return fetchImpl("/api/cycle", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        target_cycle: nextCycle,
        bpm: activePhrase.bpm,
        key: activePhrase.key,
        chords: activePhrase.chords,
        user_request: userRequest,
        tracks: activePhrase.tracks,
      }),
      signal,
    });
  }

  function consumeAutoJamSlot(wasReady) {
    autoJamRemaining = Math.max(0, autoJamRemaining - 1);
    if (autoJamRemaining === 0) {
      autoJamEnabled = false;
      if (wasReady) {
        onStatusChange?.(`CYCLE ${nextCycle - 1} STAGED // AUTO-JAM COMPLETE (0 LEFT)`, "ok");
      }
    }
    emitCycleState();
  }

  async function triggerCycle(userRequest = "", { fromAutoJam = false } = {}) {
    if (!scheduler.isPlaying()) {
      onStatusChange?.("PRESS PLAY BEFORE EVOLVING", "warn");
      return false;
    }
    if (inFlight || staged) return false;
    const reqEpoch = phraseEpoch;
    const controller = new AbortController();
    const state = {
      ready: false,
      error: false,
      late: false,
      held: new Set(),
      sentChords: [...activePhrase.chords],
      sentTracks: structuredClone(activePhrase.tracks),
    };
    inFlight = true;
    inFlightEpoch = reqEpoch;
    abortController = controller;
    emitCycleState();
    onStatusChange?.(`COMPOSING CYCLE ${nextCycle} IN BACKGROUND...`, "busy");

    try {
      const response = await postCycleRequest(userRequest, controller.signal);
      if (!response.ok || !response.body) throw new Error(`HTTP ${response.status}`);
      await consumeSseBody(response.body, reqEpoch, state);
      if (!state.ready && !state.error && !state.late && !controller.signal.aborted) {
        onStatusChange?.("INCOMPLETE STREAM // REPEATING CURRENT GROOVE", "warn");
      }
    } catch (err) {
      if (err?.name !== "AbortError") {
        onStatusChange?.(`BAND OFFLINE (${err?.message || "network error"}) // REPEATING CURRENT GROOVE`, "warn");
      }
    } finally {
      if (abortController === controller) {
        abortController = null;
        inFlight = false;
        inFlightEpoch = -1;
        if (fromAutoJam && !controller.signal.aborted) consumeAutoJamSlot(state.ready);
        else emitCycleState();
      }
    }
    return state.ready;
  }

  function submitUserRequest(raw) {
    const res = validateUserRequest(raw);
    if (!res.ok) return res;
    if (!scheduler.isPlaying()) {
      return { ok: false, error: "Start playback before submitting a bandleader request." };
    }
    const bar = scheduler.getCurrentBar();
    if (bar >= 2 || inFlight || staged) {
      queuedRequest = res.value;
      emitCycleState();
      onStatusChange?.(`QUEUED FOR NEXT BAR 1: "${res.value}"`, "busy");
      return { ok: true, queued: true, value: res.value };
    }
    triggerCycle(res.value);
    return { ok: true, queued: false, value: res.value };
  }

  function toggleAutoJam() {
    if (autoJamEnabled) {
      autoJamEnabled = false;
      emitCycleState();
      onStatusChange?.("AUTO-JAM OFF // REQUEST-DRIVEN MODE", "idle");
      return false;
    }
    if (autoJamRemaining <= 0) autoJamRemaining = autoJamCap;
    autoJamEnabled = true;
    emitCycleState();
    const bar = scheduler.getCurrentBar();
    if (scheduler.isPlaying() && !inFlight && !staged && !queuedRequest && bar < 2) {
      triggerCycle("", { fromAutoJam: true });
    } else {
      onStatusChange?.(`AUTO-JAM ARMED (${autoJamRemaining} CYCLES LEFT)`, "busy");
    }
    return true;
  }

  function handlePlaybackStarted() {
    if (autoJamEnabled && autoJamRemaining > 0 && !inFlight && !staged && !queuedRequest) {
      triggerCycle("", { fromAutoJam: true });
    }
  }

  return {
    reset,
    abortInFlight,
    notifyPhraseEdited,
    handleBarOneStepZero,
    handlePlaybackStarted,
    triggerCycle,
    submitUserRequest,
    toggleAutoJam,
    setAutoJamCap,
  };
}
