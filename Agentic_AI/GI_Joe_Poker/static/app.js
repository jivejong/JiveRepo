const SEATS_AT_TABLE = 4;
const HUMAN_SEAT = 0;
const UNLOCK_PHRASE = "knowing is half the battle";
const UNLOCKED_KEY = "gijoe.unlocked";
const CUSTOM_KEY = "gijoe.custom";
const FACE_DOWN = "[?]";
const RED_SUITS = "hd";
const RANK_LABELS = { T: "10" };
const SUIT_SYMBOLS = { h: "♥", d: "♦", c: "♣", s: "♠" };

const startButton = document.getElementById("start");
const statusLine = document.getElementById("status");
const badge = document.getElementById("badge");
const tableView = document.getElementById("table");
const controlsView = document.getElementById("controls");
const logView = document.getElementById("log");
const humanSeatField = document.getElementById("human-seat");
const humanNameInput = document.getElementById("human-name");
const seatPickers = document.getElementById("seat-pickers");
const spectatorTools = document.getElementById("spectator-tools");
const xrayToggle = document.getElementById("xray-toggle");
const boardView = document.getElementById("board");
const seatsView = document.getElementById("seats");
const summaryView = document.getElementById("summary");
const summaryText = document.getElementById("summary-text");
const replayPicker = document.getElementById("replay-picker");
const replayView = document.getElementById("replay");
const unlockBanner = document.getElementById("unlock-banner");
const tabs = document.getElementById("tabs");
const lobbyView = document.getElementById("lobby");
const forgeView = document.getElementById("forge");
const forgeNameInput = document.getElementById("forge-name");
const forgeDescriptionInput = document.getElementById("forge-description");
const forgeGenerateButton = document.getElementById("forge-generate");
const forgeStatus = document.getElementById("forge-status");
const forgePreview = document.getElementById("forge-preview");
const forgeSaved = document.getElementById("forge-saved");

let choices = [];
let builtInCount = 0;
let forgedProfile = null;
let currentTableId = null;
let xrayState = {};

tabs.hidden = !isUnlocked();
humanNameInput.addEventListener("input", checkUnlock);
document.getElementById("tab-lobby").addEventListener("click", () => showTab(lobbyView));
document.getElementById("tab-forge").addEventListener("click", () => showTab(forgeView));
forgeGenerateButton.addEventListener("click", generateCharacter);
document.getElementById("forge-save").addEventListener("click", saveCharacter);
forgePreview.addEventListener("input", (event) => showSliderValue(event.target));
startButton.addEventListener("click", startMatch);
for (const command of ["pause", "resume", "step"]) {
  document.getElementById(command).addEventListener("click", () => sendControl(command));
}
xrayToggle.addEventListener("change", () => tableView.classList.toggle("xray-on", xrayToggle.checked));
replayPicker.addEventListener("change", showReplay);
for (const modeInput of document.querySelectorAll('input[name="mode"]')) {
  modeInput.addEventListener("change", showSeatPickers);
}
loadRoster();

function selectedMode() {
  return document.querySelector('input[name="mode"]:checked').value;
}

async function loadRoster() {
  const roster = await (await fetch("gi_joe.json")).json();
  builtInCount = roster.length;
  choices = isUnlocked() ? [...roster, ...JSON.parse(localStorage.getItem(CUSTOM_KEY) ?? "[]")] : roster;
  for (let seat = 0; seat < SEATS_AT_TABLE; seat++) {
    const picker = document.createElement("select");
    for (const profile of choices) {
      picker.add(new Option(profile.name));
    }
    picker.selectedIndex = seat;
    const label = document.createElement("label");
    label.append(`Seat ${seat + 1}: `, picker);
    seatPickers.append(label);
  }
  showSeatPickers();
  renderSavedCharacters();
}

function isUnlocked() {
  return localStorage.getItem(UNLOCKED_KEY) === "true";
}

function normalizePhrase(text) {
  return text.toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, "").replace(/\s+/g, " ").trim();
}

function checkUnlock() {
  if (normalizePhrase(humanNameInput.value) !== UNLOCK_PHRASE) return;
  localStorage.setItem(UNLOCKED_KEY, "true");
  unlockBanner.hidden = false;
  tabs.hidden = false;
}

function showTab(view) {
  lobbyView.hidden = view !== lobbyView;
  forgeView.hidden = view !== forgeView;
}

async function generateCharacter() {
  forgeGenerateButton.disabled = true;
  forgePreview.hidden = true;
  forgeStatus.textContent = "Generating...";
  const response = await fetch("/forge", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name: forgeNameInput.value,
      short_description: forgeDescriptionInput.value,
      archetype_override: null,
    }),
  });
  forgeGenerateButton.disabled = response.status === 503; // no API key: the Forge cannot work
  if (!response.ok) {
    forgeStatus.textContent = `Could not generate: ${await response.text()}`;
    return;
  }
  forgeStatus.textContent = "Review the character, edit anything, then save it.";
  showPreview(await response.json());
}

function showSliderValue(input) {
  if (input.type === "range") input.nextElementSibling.textContent = input.value;
}

function showPreview(profile) {
  forgedProfile = profile;
  for (const input of forgePreview.querySelectorAll("[data-field]")) input.value = profile[input.dataset.field];
  for (const input of forgePreview.querySelectorAll("[data-strategy]")) {
    input.value = profile.base_strategy[input.dataset.strategy];
    showSliderValue(input);
  }
  forgePreview.hidden = false;
}

function saveCharacter() {
  const profile = structuredClone(forgedProfile);
  for (const input of forgePreview.querySelectorAll("[data-field]")) profile[input.dataset.field] = input.value;
  for (const input of forgePreview.querySelectorAll("[data-strategy]")) {
    profile.base_strategy[input.dataset.strategy] = input.type === "range" ? Number(input.value) : input.value;
  }
  choices.push(profile);
  persistCustomProfiles();
  for (const picker of seatPickers.querySelectorAll("select")) picker.add(new Option(profile.name));
  renderSavedCharacters();
  forgePreview.hidden = true;
  forgeStatus.textContent = `${profile.name} saved. Pick them in a lobby seat.`;
}

function persistCustomProfiles() {
  localStorage.setItem(CUSTOM_KEY, JSON.stringify(choices.slice(builtInCount)));
}

function renderSavedCharacters() {
  forgeSaved.replaceChildren(
    ...choices.slice(builtInCount).map((profile) => {
      const item = element("li", "", `${profile.name} (${profile.base_strategy.archetype_label}) `);
      item.append(makeButton("Delete", () => deleteCharacter(profile)));
      return item;
    }),
  );
}

function deleteCharacter(profile) {
  const index = choices.indexOf(profile);
  choices.splice(index, 1);
  for (const picker of seatPickers.querySelectorAll("select")) picker.remove(index);
  persistCustomProfiles();
  renderSavedCharacters();
  forgeStatus.textContent = `${profile.name} deleted.`;
}

function showSeatPickers() {
  const playing = selectedMode() === "play";
  humanSeatField.hidden = !playing;
  spectatorTools.hidden = playing;
  seatPickers.children[HUMAN_SEAT].hidden = playing;
}

async function startMatch() {
  startButton.disabled = true;
  logView.replaceChildren();
  summaryView.hidden = true;
  xrayState = {};
  statusLine.textContent = "Starting...";
  const playing = selectedMode() === "play";
  const chosen = [...seatPickers.querySelectorAll("select")].map((picker) => choices[picker.selectedIndex]);
  const response = await fetch("/tables", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      variant: document.querySelector('input[name="variant"]:checked').value,
      mode: selectedMode(),
      human_name: playing ? humanNameInput.value : null,
      seats: playing ? chosen.slice(1) : chosen,
    }),
  });
  if (!response.ok) {
    statusLine.textContent = `Could not start the match: ${await response.text()}`;
    startButton.disabled = false;
    return;
  }
  currentTableId = (await response.json()).table_id;
  watchTable(currentTableId);
}

function watchTable(tableId) {
  statusLine.textContent = "Match in progress";
  const source = new EventSource(`/tables/${tableId}/stream`);
  source.onmessage = (message) => {
    const update = JSON.parse(message.data);
    const event = update.public_event;
    trackXray(update);
    renderTable(event.table_snapshot, update.seat_view);
    renderControls(update);
    addLogLine(event);
    if (event.event_type === "match_end") {
      source.close();
      const total = event.table_snapshot.seats.reduce((sum, seat) => sum + seat.chips, 0);
      statusLine.textContent = `Match over. Total chips: ${total}`;
      startButton.disabled = false;
      showSummary(event);
    }
  };
}

function element(tag, className, text = "") {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  return node;
}

function cardRow(cards) {
  const row = element("div", "cards");
  for (const card of cards) {
    if (card === FACE_DOWN) {
      row.append(element("span", "card back", "?"));
      continue;
    }
    const suit = card[1];
    const rank = RANK_LABELS[card[0]] ?? card[0];
    row.append(element("span", RED_SUITS.includes(suit) ? "card red" : "card", `${rank}${SUIT_SYMBOLS[suit]}`));
  }
  return row;
}

function renderTable(snapshot, ownView) {
  const { telemetry } = snapshot;
  badge.hidden = !telemetry.fallback_mode;
  boardView.replaceChildren(
    element("div", "hand-line", `Hand ${snapshot.hand_number} - ${snapshot.phase}`),
    element("div", "pot", `POT ${snapshot.pot_total}`),
    cardRow(snapshot.community_cards),
    element(
      "div",
      "telemetry",
      `LLM tokens: ${telemetry.prompt_tokens + telemetry.completion_tokens}, est. cost $${telemetry.estimated_cost_usd.toFixed(4)}`,
    ),
  );
  seatsView.replaceChildren(...snapshot.seats.map((seat) => seatPanel(seat, ownView)));
}

// Play Mode only: Seat 1 sees its own cards and every opponent's cards face-down.
function seatPanel(seat, ownView) {
  const known = xrayState[seat.name] ?? {};
  const panel = element("div", seat.is_folded ? "seat folded" : "seat");
  const name = element("div", "seat-name", `${seat.name}${seat.is_folded ? " (folded)" : ""}`);
  if (seat.is_dealer) name.append(element("span", "dealer-chip", "D"));
  let holeCards = [];
  if (ownView && !seat.is_folded) {
    holeCards = seat.seat_index === HUMAN_SEAT ? ownView.your_hole_cards : Array(seat.cards_in_hand).fill(FACE_DOWN);
  }
  const xray = element("div", "xray-panel");
  xray.append(element("div", "label", "X-RAY: PRIVATE"), cardRow(known.cards ?? []), element("div", "thought", known.thought ?? "-"));
  panel.append(
    name,
    element("div", "stack", `${seat.chips} chips`),
    element("div", "bet", `bet ${seat.current_bet}`),
    cardRow(holeCards),
    element("div", "bubble", known.talk ?? ""),
    xray,
  );
  return panel;
}

function addLogLine(event) {
  const line = document.createElement("li");
  line.textContent = `Hand ${event.hand_number}, ${event.phase}: ${event.message}`;
  logView.append(line);
}

function renderControls(update) {
  controlsView.replaceChildren();
  if (!update.your_turn) return;
  if (update.seat_view.phase === "draw") {
    renderDrawControls(update.seat_view.your_hole_cards);
    return;
  }
  for (const option of update.seat_view.legal_actions) {
    controlsView.append(makeButton(option.description, () => submitAction({ action_id: option.action_id })));
  }
}

function renderDrawControls(cards) {
  const checkboxes = cards.map((card) => {
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    const label = document.createElement("label");
    label.append(checkbox, card);
    controlsView.append(label);
    return checkbox;
  });
  const discard = () => checkboxes.flatMap((checkbox, index) => (checkbox.checked ? [index] : []));
  controlsView.append(makeButton("Draw", () => submitAction({ discard_indices: discard() })));
}

function makeButton(text, onClick) {
  const button = document.createElement("button");
  button.textContent = text;
  button.addEventListener("click", onClick);
  return button;
}

async function submitAction(body) {
  const controls = controlsView.querySelectorAll("button, input");
  controls.forEach((control) => (control.disabled = true));
  const response = await fetch(`/tables/${currentTableId}/action`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    statusLine.textContent = `Action rejected: ${await response.text()}`;
    controls.forEach((control) => (control.disabled = false));
  }
}

async function sendControl(command) {
  const response = await fetch(`/tables/${currentTableId}/control`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ command }),
  });
  if (!response.ok) statusLine.textContent = `Control rejected: ${await response.text()}`;
}

// Spectate only: the stream carries every seat's cards and thoughts; X-Ray just shows them.
function trackXray(update) {
  const { actor_name: name, event_type: type, message } = update.public_event;
  const seat = (xrayState[name] ??= {});
  if (update.actor_hole_cards) seat.cards = update.actor_hole_cards;
  if (update.private_thought) seat.thought = update.private_thought;
  if (type === "table_talk") seat.talk = message.replace(`${name}: `, "");
}

function showSummary(event) {
  const { telemetry } = event.table_snapshot;
  const cost = `LLM calls ${telemetry.llm_calls}, tokens ${telemetry.prompt_tokens} in / ${telemetry.completion_tokens} out`;
  summaryText.textContent = `${event.message}\n${cost}, est. cost $${telemetry.estimated_cost_usd.toFixed(4)}${telemetry.fallback_mode ? " (fallback agents)" : ""}`;
  replayPicker.replaceChildren();
  for (let hand = 1; hand <= event.hand_number; hand++) {
    replayPicker.add(new Option(hand));
  }
  summaryView.hidden = false;
  showReplay();
}

async function showReplay() {
  const response = await fetch(`/tables/${currentTableId}/hands/${replayPicker.value}`);
  if (!response.ok) {
    replayView.textContent = `Replay unavailable: ${await response.text()}`;
    return;
  }
  const events = await response.json();
  replayView.textContent = events.map(replayLine).join("\n");
}

function replayLine(audit) {
  const { phase, message } = audit.public_event;
  const cards = audit.actor_hole_cards ? ` [${audit.actor_hole_cards.join(" ")}]` : "";
  const thought = audit.private_thought ? ` (thinks: ${audit.private_thought}${audit.bluffing ? "; bluffing" : ""})` : "";
  const reads = Object.entries(audit.opponent_reads_snapshot ?? {}).flatMap(([reader, reading]) =>
    Object.values(reading).map((read) => ` {${reader} reads ${read}}`),
  );
  return `${phase}: ${message}${cards}${thought}${reads.join("")}`;
}
