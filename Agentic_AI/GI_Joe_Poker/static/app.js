const SEATS_AT_TABLE = 4;

const startButton = document.getElementById("start");
const statusLine = document.getElementById("status");
const tableView = document.getElementById("table");
const logView = document.getElementById("log");

startButton.addEventListener("click", startMatch);

async function startMatch() {
  startButton.disabled = true;
  logView.replaceChildren();
  statusLine.textContent = "Starting...";
  const roster = await (await fetch("gi_joe.json")).json();
  const response = await fetch("/tables", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      variant: document.querySelector('input[name="variant"]:checked').value,
      mode: "spectate",
      human_name: null,
      seats: roster.slice(0, SEATS_AT_TABLE),
    }),
  });
  if (!response.ok) {
    statusLine.textContent = `Could not start the match: ${await response.text()}`;
    startButton.disabled = false;
    return;
  }
  const { table_id } = await response.json();
  watchTable(table_id);
}

function watchTable(tableId) {
  statusLine.textContent = "Match in progress";
  const source = new EventSource(`/tables/${tableId}/stream`);
  source.onmessage = (message) => {
    const event = JSON.parse(message.data).public_event;
    renderTable(event.table_snapshot);
    addLogLine(event);
    if (event.event_type === "match_end") {
      source.close();
      const total = event.table_snapshot.seats.reduce((sum, seat) => sum + seat.chips, 0);
      statusLine.textContent = `Match over. Total chips: ${total}`;
      startButton.disabled = false;
    }
  };
}

function renderTable(snapshot) {
  const lines = [
    `Hand ${snapshot.hand_number} - ${snapshot.phase} - pot ${snapshot.pot_total}`,
    `Community: ${snapshot.community_cards.join(" ") || "-"}`,
  ];
  for (const seat of snapshot.seats) {
    const marks = (seat.is_dealer ? " [D]" : "") + (seat.is_folded ? " (folded)" : "");
    lines.push(`${seat.name}${marks}: ${seat.chips} chips, bet ${seat.current_bet}`);
  }
  tableView.textContent = lines.join("\n");
}

function addLogLine(event) {
  const line = document.createElement("li");
  line.textContent = `Hand ${event.hand_number}, ${event.phase}: ${event.message}`;
  logView.append(line);
}
