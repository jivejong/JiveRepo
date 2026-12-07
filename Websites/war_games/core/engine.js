import { parse } from './parser.js';
import { act, lexicon, rooms } from './world.js';
import { converse, GAME_CATALOG, tick } from './wopr.js';

const BAUD_RATES = [300, 1200, 2400, 9600];
// Shown on page load and again after REBOOT.
export const WELCOME = `Welcome to the JOSHUA-83 simulator, a Zork-style text adventure.
If you have seen the movie, you should know what to do.
`;

export function initialState() {
  return {
    phase: 1,
    world: {
      current_room: 'BEDROOM',
      inventory: [],
      flags: {
        imsai_booted: false,
        sunnyvale_found: false,
        falken_researched: false,
        joshua_unlocked: false,
        modem_ready: false,
        modem_online: false,
      },
      rooms: structuredClone(rooms),
    },
    wopr: {
      mode: null,
      defcon_level: 5,
      player_side: null,
      active_targets: [],
      vector_tracks: [],
      countdown_seconds: null,
      climax_status: 'IDLE',
    },
    last_frame: null,
    metrics: { boards_evaluated: 0, draws_found: 0, scenarios_aborted: 0 },
    settings: { baud: 1200, muted: false, debug: false },
  };
}

export function step(state, event) {
  if (event.type === 'tick') {
    const { wopr, lines, cue } = tick(state.wopr);
    return { state: { ...state, wopr }, out: outputItems(lines, cue) };
  }
  const frame = parse(event.text, lexicon);
  const system = systemCommand(state, frame.normalized_tokens);
  if (system) return system;
  // Past the logon, WOPR's own prompts replace the Phase 1 grammar.
  if (state.phase === 2) return respond(state, frame, converse(state.wopr, event.text));
  // While connected, everything but walking away or hanging up is a logon attempt.
  const atLogon = state.world.flags.modem_online && !['GO', 'HANG_UP'].includes(frame.verb_id);
  if (atLogon || frame.normalized_tokens.join(' ') === 'JOSHUA') {
    return respond(state, frame, logon(state, frame));
  }
  return respond(state, frame, act(state.world, frame));
}

// What the diagnostics drawer shows (DC-04).
export function snapshot({ last_frame, world, phase, wopr, metrics }) {
  const { defcon_level, climax_status } = wopr;
  return { frame: last_frame, flags: world.flags, phase, defcon_level, climax_status, metrics };
}

// Commands about the machine rather than the story; null means the input is not one.
function systemCommand(state, [command, ...args]) {
  if (command === 'REBOOT' && args.length === 0) {
    return { state: { ...initialState(), settings: state.settings }, out: [{ t: 'reboot' }, textItem(WELCOME)] };
  }
  if (command === 'MUTE' && args.length === 0) {
    const muted = !state.settings.muted;
    return changeSetting(state, { muted }, muted ? 'SOUND OFF.' : 'SOUND ON.');
  }
  if (command === 'DEBUG' && args.length === 0) {
    const debug = !state.settings.debug;
    return changeSetting(state, { debug }, debug ? 'DIAGNOSTICS ON.' : 'DIAGNOSTICS OFF.');
  }
  if (command !== 'BAUD') return null;
  const baud = BAUD_RATES.find((rate) => args.join(' ') === String(rate));
  if (!baud) return { state, out: [textItem(`BAUD RATE MUST BE ONE OF ${BAUD_RATES.join(', ')}.`)] };
  return changeSetting(state, { baud }, `BAUD RATE ${baud}.`);
}

function changeSetting(state, change, confirmation) {
  return {
    state: { ...state, settings: { ...state.settings, ...change } },
    out: [textItem(confirmation)],
  };
}

function textItem(s) {
  return { t: 'text', s };
}

function outputItems(lines, cue) {
  const out = lines.map(textItem);
  if (cue) out.unshift({ t: 'sound', cue });
  return out;
}

function respond(state, frame, { status, lines, cue, ...changes }) {
  const next = { ...state, ...changes, last_frame: { ...frame, resolution_status: status } };
  return { state: next, out: outputItems(lines, cue) };
}

function logon(state, frame) {
  const input = frame.normalized_tokens.join(' ');
  const { modem_online, joshua_unlocked } = state.world.flags;
  const unrecognized = 'IDENTIFICATION NOT RECOGNIZED BY SYSTEM';
  const missing = (hint) => ({ status: 'PREREQUISITE_MISSING', lines: [unrecognized, hint] });

  if (!modem_online) return missing('No carrier. Dial Sunnyvale first.');
  if (input === 'HELP GAMES') return { status: 'VALID', lines: GAME_CATALOG };
  if (input !== 'JOSHUA') return { status: frame.resolution_status, lines: [unrecognized] };
  if (!joshua_unlocked) return missing("You'd need to know more about the system's designer.");
  return {
    status: 'VALID',
    lines: ['GREETINGS PROFESSOR FALKEN.'],
    phase: 2,
    wopr: { ...state.wopr, mode: 'GREETING' },
  };
}
