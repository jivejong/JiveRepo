const SEATS_AT_TABLE = 4;
const HUMAN_SEAT = 0;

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
const xrayView = document.getElementById("xray");
const summaryView = document.getElementById("summary");
const summaryText = document.getElementById("summary-text");
const replayPicker = document.getElementById("replay-picker");
const replayView = document.getElementById("replay");

let roster = [];
let currentTableId = null;
let xrayState = {};

startButton.addEventListener("click", startMatch);
for (const command of ["pause", "resume", "step"]) {
  document.getElementById(command).addEventListener("click", () => sendControl(command));
}
xrayToggle.addEventListener("change", () => (xrayView.hidden = !xrayToggle.checked));
replayPicker.addEventListener("change", showReplay);
for (const modeInput of document.querySelectorAll('input[name="mode"]')) {
  modeInput.addEventListener("change", showSeatPickers);
}
loadRoster();

function selectedMode() {
  return document.querySelector('input[name="mode"]:checked').value;
}

async function loadRoster() {
  roster = await (await fetch("gi_joe.json")).json();
  for (let seat = 0; seat < SEATS_AT_TABLE; seat++) {
    const picker = document.createElement("select");
    for (const profile of roster) {
      picker.add(new Option(profile.name));
    }
    picker.selectedIndex = seat;
    const label = document.createElement("label");
    label.append(`Seat ${seat + 1}: `, picker);
    seatPickers.append(label);
  }
  showSeatPickers();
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
  const chosen = [...seatPickers.querySelectorAll("select")].map((picker) => roster[picker.selectedIndex]);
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
    renderXray(event.table_snapshot);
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

// Play Mode only: Seat 1 sees its own cards and every opponent's cards face-down.
function cardsText(seat, ownView) {
  if (!ownView || seat.is_folded) return "";
  const cards = seat.seat_index === HUMAN_SEAT ? ownView.your_hole_cards : Array(seat.cards_in_hand).fill("[?]");
  return ` ${cards.join(" ")}`;
}

function renderTable(snapshot, ownView) {
  const lines = [
    `Hand ${snapshot.hand_number} - ${snapshot.phase} - pot ${snapshot.pot_total}`,
    `Community: ${snapshot.community_cards.join(" ") || "-"}`,
    `LLM tokens: ${snapshot.telemetry.prompt_tokens + snapshot.telemetry.completion_tokens}, est. cost $${snapshot.telemetry.estimated_cost_usd.toFixed(4)}`,
  ];
  badge.hidden = !snapshot.telemetry.fallback_mode;
  for (const seat of snapshot.seats) {
    const marks = (seat.is_dealer ? " [D]" : "") + (seat.is_folded ? " (folded)" : "");
    lines.push(`${seat.name}${marks}: ${seat.chips} chips, bet ${seat.current_bet}${cardsText(seat, ownView)}`);
  }
  tableView.textContent = lines.join("\n");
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
  const seat = (xrayState[update.public_event.actor_name] ??= {});
  if (update.actor_hole_cards) seat.cards = update.actor_hole_cards.join(" ");
  if (update.private_thought) seat.thought = update.private_thought;
  if (update.public_event.event_type === "table_talk") seat.talk = update.public_event.message;
}

function renderXray(snapshot) {
  xrayView.hidden = !xrayToggle.checked;
  xrayView.textContent = snapshot.seats
    .map((seat) => {
      const known = xrayState[seat.name] ?? {};
      return `${seat.name}: cards ${known.cards ?? "-"}\n  private thought: ${known.thought ?? "-"}\n  public talk: ${known.talk ?? "-"}`;
    })
    .join("\n");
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
