import { ERAS } from "./eras.js";
import { ElizaEngine } from "./engine.js";

const chatLog = document.getElementById("chat-log");
const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const eraSelect = document.getElementById("era-select");
const resetBtn = document.getElementById("reset-btn");
const inspectorToggle = document.getElementById("inspector-toggle");
const workspace = document.querySelector(".workspace");

// Telemetry DOM nodes
const turnBadge = document.getElementById("turn-badge");
const traceSource = document.getElementById("trace-source");
const traceKeyword = document.getElementById("trace-keyword");
const traceWeight = document.getElementById("trace-weight");
const traceMemory = document.getElementById("trace-memory");
const traceCaptured = document.getElementById("trace-captured");
const traceTopics = document.getElementById("trace-topics");
const traceEntities = document.getElementById("trace-entities");

let currentEra = ERAS[eraSelect.value];
const engine = new ElizaEngine(currentEra);

function appendMessage(sender, text, isBot = false) {
  const wrapper = document.createElement("div");
  wrapper.className = `msg ${isBot ? "bot" : "user"}`;

  const meta = document.createElement("span");
  meta.className = "msg-meta";
  meta.textContent = sender;

  const body = document.createElement("div");
  body.textContent = text;

  wrapper.append(meta, body);
  chatLog.appendChild(wrapper);
  chatLog.scrollTop = chatLog.scrollHeight;
  return body;
}

function typewriteText(element, fullText, speed = 14) {
  element.textContent = "";
  let i = 0;
  const timer = setInterval(() => {
    element.textContent += fullText.charAt(i);
    i++;
    chatLog.scrollTop = chatLog.scrollHeight;
    if (i >= fullText.length) clearInterval(timer);
  }, speed);
}

function updateInspector(trace) {
  turnBadge.textContent = `TURN ${trace.turn}`;
  traceSource.textContent = trace.source.replace("_", " ").toUpperCase();
  traceKeyword.textContent = trace.matchedKeyword || "—";
  traceWeight.textContent = trace.weight;
  traceMemory.textContent = `${trace.memoryQueueSize} queued`;

  traceCaptured.textContent = JSON.stringify(
    {
      clauses: trace.clauses,
      reflectedGroups: trace.captured
    },
    null,
    2
  );

  const topics = Object.entries(trace.topicCounts);
  traceTopics.innerHTML = topics.length
    ? topics.map(([k, v]) => `<span class="pill">${k}: ${v}</span>`).join("")
    : `<span class="pill muted">None tracked</span>`;

  traceEntities.innerHTML = trace.entities.length
    ? trace.entities.map(e => `<span class="pill">${e}</span>`).join("")
    : `<span class="pill muted">None detected</span>`;
}

function bootSession() {
  chatLog.innerHTML = "";
  engine.setRuleset(currentEra);
  document.body.dataset.era = currentEra.id;

  const bodyEl = appendMessage(currentEra.name, "", true);
  typewriteText(bodyEl, currentEra.greeting, 12);

  updateInspector({
    turn: 0,
    clauses: [],
    matchedKeyword: null,
    weight: 0,
    captured: [],
    source: "ready",
    topicCounts: {},
    entities: [],
    memoryQueueSize: 0
  });
}

chatForm.addEventListener("submit", e => {
  e.preventDefault();
  const text = userInput.value.trim();
  if (!text) return;

  appendMessage("YOU", text, false);
  userInput.value = "";

  const result = engine.processInput(text);
  if (!result) return;

  const bodyEl = appendMessage(currentEra.name, "...", true);
  setTimeout(() => {
    typewriteText(bodyEl, result.reply, currentEra.id === "boomer" ? 18 : 10);
    updateInspector(result.trace);
  }, 220);
});

eraSelect.addEventListener("change", () => {
  currentEra = ERAS[eraSelect.value];
  bootSession();
});

resetBtn.addEventListener("click", bootSession);

inspectorToggle.addEventListener("click", () => {
  const hidden = workspace.classList.toggle("inspector-hidden");
  inspectorToggle.setAttribute("aria-expanded", String(!hidden));
});

// Start initial session
bootSession();