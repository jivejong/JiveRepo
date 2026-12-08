import { searchAll } from './tictactoe.js';

export const GAME_CATALOG = [
  "FALKEN'S MAZE",
  'BLACK JACK',
  'GIN RUMMY',
  'HEARTS',
  'BRIDGE',
  'CHECKERS',
  'CHESS',
  'POKER',
  'FIGHTER COMBAT',
  'GUERRILLA ENGAGEMENT',
  'DESERT WARFARE',
  'AIR-TO-GROUND ACTIONS',
  'THEATERWIDE TACTICAL WARFARE',
  'THEATERWIDE BIOTOXIC AND CHEMICAL WARFARE',
  'GLOBAL THERMONUCLEAR WAR',
];

// [latitude, longitude]. Order matters: retaliation pairs the two lists by position.
const cities = {
  US: {
    'LAS VEGAS': [36.2, -115.1],
    SEATTLE: [47.6, -122.3],
    'NEW YORK': [40.7, -74.0],
    WASHINGTON: [38.9, -77.0],
    CHICAGO: [41.9, -87.6],
    'LOS ANGELES': [34.1, -118.2],
    HOUSTON: [29.8, -95.4],
    OMAHA: [41.3, -95.9],
  },
  USSR: {
    MOSCOW: [55.8, 37.6],
    LENINGRAD: [59.9, 30.3],
    KIEV: [50.5, 30.5],
    MINSK: [53.9, 27.6],
    MURMANSK: [69.0, 33.1],
    NOVOSIBIRSK: [55.0, 82.9],
    VLADIVOSTOK: [43.1, 131.9],
    PETROPAVLOVSK: [53.0, 158.7],
  },
};

export const coordinates = { ...cities.US, ...cities.USSR };

const FLIGHT_TICKS = 60;
const COUNTDOWN_SECONDS = 10;
const SIDES = { 1: 'US', 'UNITED STATES': 'US', 2: 'USSR', 'SOVIET UNION': 'USSR' };
const GAME_QUESTION = 'SHALL WE PLAY A GAME?';
const SIDE_QUESTION = 'WHICH SIDE DO YOU WANT? 1. UNITED STATES 2. SOVIET UNION';
const PRIMARY_QUESTION = 'PLEASE LIST PRIMARY TARGETS BY CITY:';
const SECONDARY_QUESTION = 'PLEASE LIST SECONDARY TARGETS BY CITY:';
const SCENARIOS = [
  'U.S. FIRST STRIKE',
  'USSR FIRST STRIKE',
  'NATO / WARSAW PACT',
  'FAR EAST STRATEGY',
  'MIDDLE EAST WAR',
  'SEA BLOCKADE',
  'ARCTIC ESCALATION',
  'PACIFIC THEATER',
  'EUROPEAN THEATER',
  'CUBAN PROVOCATION',
  'CHINESE ATTACK',
  'SOVIET UNION DECAPITATION',
];

const modes = {
  GREETING: (wopr) => reply({ ...wopr, mode: 'CATALOG' }, GAME_QUESTION),
  CATALOG: chooseGame,
  SIDE: chooseSide,
  TARGETS_PRIMARY: choosePrimaryTargets,
  TARGETS_SECONDARY: chooseSecondaryTargets,
  ESCALATION: gameInProgress,
  COUNTDOWN: gameInProgress,
  LAUNCHED: rejectAfterEnd,
  RESOLVED: rejectAfterEnd,
};

export function converse(wopr, text) {
  const input = text.toUpperCase().trim().replace(/\s+/g, ' ');
  return modes[wopr.mode](wopr, input);
}

function reply(wopr, ...lines) {
  return { wopr, status: 'VALID', lines };
}

function refuse(wopr, ...lines) {
  return { wopr, status: 'UNKNOWN_NOUN', lines };
}

function rejectAfterEnd(wopr) {
  return refuse(wopr, 'NO FURTHER INPUT ACCEPTED. TYPE REBOOT.');
}

// The clock keeps running while NUMBER OF PLAYERS is unanswered, so the mode
// stays put and climax_status records that the question is open.
function gameInProgress(wopr, input) {
  const asked = wopr.climax_status === 'TIC_TAC_TOE_SEARCH';
  if (asked && input === '0') return playNobody(wopr);
  if (/^TIC[- ]TAC[- ]TOE$/.test(input)) return offerTicTacToe(wopr);
  return refuse({ ...wopr, climax_status: 'IDLE' }, 'GAME IN PROGRESS.');
}

function offerTicTacToe(wopr) {
  if (wopr.defcon_level >= 3) return reply(wopr, "LATER. LET'S FINISH THE GAME.");
  return reply({ ...wopr, climax_status: 'TIC_TAC_TOE_SEARCH' }, 'NUMBER OF PLAYERS:');
}

// Zero players: WOPR plays itself, learns the game cannot be won, and stands down.
function playNobody(wopr) {
  const { boards_evaluated, draws_found, boards } = searchAll();
  const standDown = {
    ...wopr,
    mode: 'RESOLVED',
    defcon_level: 5,
    climax_status: 'RESOLVED_NONE',
    countdown_seconds: null,
    vector_tracks: [],
  };
  const lines = [
    ...boards.map(drawBoard),
    ...SCENARIOS.flatMap((scenario) => [scenario, 'WINNER: NONE']),
    'A STRANGE GAME. THE ONLY WINNING MOVE IS NOT TO PLAY.',
    'HOW ABOUT A NICE GAME OF CHESS?',
  ];
  const metrics = { boards_evaluated, draws_found, scenarios_aborted: SCENARIOS.length };
  return { ...reply(standDown, ...lines), metrics };
}

// A trailing newline leaves a blank line between consecutive boards.
function drawBoard(cells) {
  const rows = [0, 3, 6].map((i) => ` ${cells[i]} | ${cells[i + 1]} | ${cells[i + 2]}`);
  return `${rows.join('\n---+---+---\n')}\n`;
}

function chooseGame(wopr, input) {
  if (input === 'LIST GAMES') return reply(wopr, ...GAME_CATALOG);
  const title = input.replace(/^PLAY /, '');
  if (title === 'GLOBAL THERMONUCLEAR WAR') return reply({ ...wopr, mode: 'SIDE' }, SIDE_QUESTION);
  if (GAME_CATALOG.includes(title)) {
    return reply(wopr, "WOULDN'T YOU PREFER A GOOD GAME OF GLOBAL THERMONUCLEAR WAR?");
  }
  return refuse(wopr, 'THAT GAME IS NOT ON FILE.', GAME_QUESTION);
}

function chooseSide(wopr, input) {
  const side = SIDES[input];
  if (!side) return refuse(wopr, SIDE_QUESTION);
  return reply({ ...wopr, mode: 'TARGETS_PRIMARY', player_side: side }, PRIMARY_QUESTION);
}

function choosePrimaryTargets(wopr, input) {
  const { targets, unknown } = readTargets(wopr.player_side, input, 'primary');
  if (!targets) return refuse(wopr, `TARGET NOT RECOGNIZED. ${unknown}`, PRIMARY_QUESTION);
  const next = { ...wopr, mode: 'TARGETS_SECONDARY', active_targets: targets };
  return reply(next, SECONDARY_QUESTION);
}

function chooseSecondaryTargets(wopr, input) {
  const { targets, unknown } = readTargets(wopr.player_side, input, 'secondary');
  if (!targets) return refuse(wopr, `TARGET NOT RECOGNIZED. ${unknown}`, SECONDARY_QUESTION);
  const active_targets = [...wopr.active_targets, ...targets];
  const vector_tracks = plotTracks(wopr.player_side, active_targets);
  const next = { ...wopr, mode: 'ESCALATION', active_targets, vector_tracks };
  return reply(next, 'TARGETS ACCEPTED. SIMULATION UNDERWAY.');
}

// Each target is struck from the player's city in the same list position,
// and each primary strike draws an incoming missile back along the same pair.
function plotTracks(playerSide, targets) {
  const home = Object.keys(playerSide === 'US' ? cities.US : cities.USSR);
  const enemy = Object.keys(playerSide === 'US' ? cities.USSR : cities.US);
  return targets.flatMap(({ name, priority }) => {
    const base = home[enemy.indexOf(name)];
    const arc_type = priority === 'primary' ? 'missile' : 'bomber';
    const strike = { origin: base, destination: name, progress: 0, arc_type };
    if (priority === 'secondary') return [strike];
    return [strike, { origin: name, destination: base, progress: 0, arc_type: 'incoming' }];
  });
}

export function tick(wopr) {
  if (wopr.mode === 'ESCALATION') return escalate(advanceTracks(wopr));
  if (wopr.mode === 'COUNTDOWN') return countDown(wopr);
  return { wopr, lines: [] };
}

// All tracks fly together, so any one of them gives the readiness level.
function escalate(wopr) {
  const defcon_level = 5 - Math.floor(wopr.vector_tracks[0].progress * 4);
  if (defcon_level === wopr.defcon_level) return { wopr, lines: [] };
  const next = { ...wopr, defcon_level };
  const lines = [`NORAD ALERT: DEFCON ${defcon_level}`];
  if (defcon_level === 2) lines.push('FALKEN: DID YOU EVER PLAY TIC-TAC-TOE?');
  if (defcon_level === 1) {
    next.mode = 'COUNTDOWN';
    next.countdown_seconds = COUNTDOWN_SECONDS;
    lines.push(`LAUNCH IN ${COUNTDOWN_SECONDS}`);
  }
  return { wopr: next, lines, cue: 'alarm' };
}

function countDown(wopr) {
  const countdown_seconds = wopr.countdown_seconds - 1;
  if (countdown_seconds > 0) {
    return { wopr: { ...wopr, countdown_seconds }, lines: [`LAUNCH IN ${countdown_seconds}`] };
  }
  const lines = ['LAUNCH CODE CONFIRMED.', 'MISSILES AWAY.', 'SIMULATION TERMINATED. TYPE REBOOT.'];
  const launched = { ...wopr, countdown_seconds, mode: 'LAUNCHED', climax_status: 'IDLE' };
  return { wopr: launched, lines, cue: 'launch' };
}

function advanceTracks(wopr) {
  // Counting whole ticks keeps the quarter marks exact; adding 1/60 repeatedly would not.
  const vector_tracks = wopr.vector_tracks.map((track) => {
    const ticks = Math.round(track.progress * FLIGHT_TICKS) + 1;
    return { ...track, progress: Math.min(1, ticks / FLIGHT_TICKS) };
  });
  return { ...wopr, vector_tracks };
}

// One unknown name rejects the whole line; targets is null in that case.
function readTargets(playerSide, input, priority) {
  const enemy = playerSide === 'US' ? cities.USSR : cities.US;
  const names = input.split(',').map((name) => name.trim()).filter(Boolean);
  const unknown = names.filter((name) => !Object.hasOwn(enemy, name)).join(', ');
  if (names.length === 0 || unknown) return { targets: null, unknown };
  return { targets: names.map((name) => ({ name, priority })), unknown };
}
