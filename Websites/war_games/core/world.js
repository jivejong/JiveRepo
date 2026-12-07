export const lexicon = {
  verbs: {
    LOOK: 'LOOK', L: 'LOOK',
    'LOOK AT': 'EXAMINE',
    EXAMINE: 'EXAMINE', X: 'EXAMINE', READ: 'EXAMINE',
    GO: 'GO',
    TAKE: 'TAKE', GET: 'TAKE',
    DROP: 'DROP',
    INVENTORY: 'INVENTORY', I: 'INVENTORY',
    PUT: 'PUT',
    'TURN ON': 'TURN_ON',
    DIAL: 'DIAL',
    CONNECT: 'CONNECT',
    'HANG UP': 'HANG_UP',
  },
  directions: {
    N: 'NORTH', NORTH: 'NORTH',
    S: 'SOUTH', SOUTH: 'SOUTH',
    E: 'EAST', EAST: 'EAST',
    W: 'WEST', WEST: 'WEST',
  },
  nouns: {
    MAGAZINE: 'MAGAZINE', 'COMPUTER MAGAZINE': 'MAGAZINE',
    IMSAI: 'IMSAI', 'IMSAI 8080': 'IMSAI', COMPUTER: 'IMSAI',
    COUPLER: 'COUPLER', 'ACOUSTIC COUPLER': 'COUPLER', MODEM: 'COUPLER',
    MANUAL: 'MANUAL',
    PHONE: 'PHONE', HANDSET: 'PHONE', TELEPHONE: 'PHONE',
    MICROFICHE: 'MICROFICHE',
    OBITUARY: 'OBITUARY',
  },
  prepositions: ['IN', 'ON'],
};

const items = {
  MAGAZINE: {
    description:
      'A full-page ad: PROTOVISION, Sunnyvale, California. Amazing new games, coming soon. ' +
      'You have circled the area code: 408.',
  },
  IMSAI: { description: 'An IMSAI 8080 with rows of paddle switches and an 8-inch floppy drive.' },
  COUPLER: { description: 'An acoustic coupler: two rubber cups, shaped to hold a telephone handset.' },
  MANUAL: {
    portable: true,
    description:
      'The IMSAI 8080 user manual. Pencilled in the margin: "Handset goes in the coupler before you dial."',
  },
  PHONE: { portable: true, description: 'A telephone handset on a long coiled cord.' },
  MICROFICHE: {
    description:
      '"Teaching a Machine to Learn," by Dr. Stephen Falken, who went on to design war games ' +
      'for the Defense Department.',
  },
  OBITUARY: {
    description:
      'Margaret Falken and her son, Joshua, age 5, were killed in a car accident. ' +
      'Dr. Stephen Falken survives them.',
  },
};

export const rooms = {
  BEDROOM: {
    title: "DAVID'S BEDROOM",
    description:
      'Posters, floppy disks, and a heap of laundry. A computer magazine lies open on the bed. ' +
      'Your desk is to the west; the hallway is south.',
    exits: { WEST: { to: 'DESK' }, SOUTH: { to: 'HALLWAY' } },
    items: ['MAGAZINE'],
  },
  DESK: {
    title: "DAVID'S DESK",
    description:
      'A desk lamp lights an IMSAI 8080 and the acoustic coupler beside it. The bedroom is east.',
    exits: { EAST: { to: 'BEDROOM' } },
    items: ['IMSAI', 'COUPLER', 'MANUAL'],
  },
  HALLWAY: {
    title: 'HALLWAY',
    description:
      'A narrow hallway with a telephone table. Your bedroom is north; the front door is south.',
    exits: {
      NORTH: { to: 'BEDROOM' },
      SOUTH: { to: 'STREET', required_flag: 'sunnyvale_found', blocked: 'You have no reason to leave yet.' },
    },
    items: ['PHONE'],
  },
  STREET: {
    title: 'THE STREET',
    description: 'A quiet suburban street. Home is north; the public library is east.',
    exits: { NORTH: { to: 'HALLWAY' }, EAST: { to: 'LIBRARY' } },
    items: [],
  },
  LIBRARY: {
    title: 'PUBLIC LIBRARY',
    description:
      'A microfiche reader hums in a research carrel, an old obituary page clipped beside it. ' +
      'The street is west.',
    exits: { WEST: { to: 'STREET' } },
    items: ['MICROFICHE', 'OBITUARY'],
  },
};

const parseRejections = {
  UNKNOWN_VERB: "I don't know how to do that.",
  UNKNOWN_NOUN: "You don't know of any such thing.",
};

const actions = {
  LOOK: (world) => reply(world, ...describeRoom(world)),
  EXAMINE: examine,
  GO: go,
  TAKE: take,
  DROP: drop,
  INVENTORY: listInventory,
  PUT: put,
  TURN_ON: turnOn,
  DIAL: dial,
  CONNECT: connect,
  HANG_UP: hangUp,
};

const VERBS_NEEDING_AN_ITEM = ['EXAMINE', 'TAKE', 'DROP'];

export function act(world, frame) {
  const { verb_id: verb, direct_object_id: direct, indirect_object_id: indirect } = frame;
  if (frame.resolution_status !== 'VALID') {
    return refuse(world, frame.resolution_status, parseRejections[frame.resolution_status]);
  }
  const here = [...world.rooms[world.current_room].items, ...world.inventory];
  if ([direct, indirect].some((id) => items[id] && !here.includes(id))) {
    return refuse(world, 'UNREACHABLE', "You don't see that here.");
  }
  if (VERBS_NEEDING_AN_ITEM.includes(verb) && !items[direct]) {
    return refuse(world, 'UNKNOWN_NOUN', `What do you want to ${verb.toLowerCase()}?`);
  }
  return actions[verb](world, direct, indirect);
}

function reply(world, ...lines) {
  return { world, status: 'VALID', lines };
}

function refuse(world, status, line) {
  return { world, status, lines: [line] };
}

function missing(world, hint) {
  return refuse(world, 'PREREQUISITE_MISSING', hint);
}

function nothingHappens(world) {
  return reply(world, 'Nothing happens.');
}

function withFlags(world, changes) {
  return { ...world, flags: { ...world.flags, ...changes } };
}

function describeRoom(world) {
  const room = world.rooms[world.current_room];
  const loose = room.items.filter((id) => items[id].portable);
  return [room.title, room.description, ...loose.map((id) => `There is a ${id} here.`)];
}

function go(world, direction) {
  const exit = world.rooms[world.current_room].exits[direction];
  if (!exit) return refuse(world, 'UNREACHABLE', "You can't go that way.");
  if (exit.required_flag && !world.flags[exit.required_flag]) {
    return missing(world, exit.blocked);
  }
  // The modem is only ever online at the desk, so walking anywhere drops the connection.
  const moved = { ...withFlags(world, { modem_online: false }), current_room: exit.to };
  return reply(moved, ...describeRoom(moved));
}

function take(world, item) {
  if (world.inventory.includes(item)) return reply(world, 'You already have it.');
  if (!items[item].portable) return reply(world, "It won't budge.");
  const left = world.rooms[world.current_room].items.filter((id) => id !== item);
  return reply({ ...withRoomItems(world, left), inventory: [...world.inventory, item] }, 'Taken.');
}

function drop(world, item) {
  if (!world.inventory.includes(item)) return reply(world, "You aren't carrying that.");
  const inventory = world.inventory.filter((id) => id !== item);
  const dropped = [...world.rooms[world.current_room].items, item];
  return reply({ ...withRoomItems(world, dropped), inventory }, 'Dropped.');
}

function withRoomItems(world, roomItems) {
  const room = { ...world.rooms[world.current_room], items: roomItems };
  return { ...world, rooms: { ...world.rooms, [world.current_room]: room } };
}

function listInventory(world) {
  if (world.inventory.length === 0) return reply(world, 'You are empty-handed.');
  return reply(world, `You are carrying: ${world.inventory.join(', ')}.`);
}

function examine(world, item) {
  const { description } = items[item];
  if (item === 'MICROFICHE') return reply(withFlags(world, { falken_researched: true }), description);
  if (item !== 'OBITUARY') return reply(world, description);
  if (!world.flags.falken_researched) {
    return missing(world, "A stranger's obituary means nothing yet. Find out who built the war games.");
  }
  return reply(withFlags(world, { joshua_unlocked: true }), description);
}

function turnOn(world, item) {
  if (item !== 'IMSAI') return nothingHappens(world);
  return reply(withFlags(world, { imsai_booted: true }), 'The IMSAI hums to life, lights blinking.');
}

function put(world, item, container) {
  if (item !== 'PHONE' || container !== 'COUPLER') return nothingHappens(world);
  if (!world.inventory.includes('PHONE')) return missing(world, 'Pick up the handset first.');
  if (!world.flags.imsai_booted) return missing(world, 'The IMSAI is switched off.');
  // The handset stays in the coupler for good, which keeps modem_ready true.
  const inventory = world.inventory.filter((id) => id !== 'PHONE');
  const ready = withFlags({ ...world, inventory }, { modem_ready: true });
  return reply(ready, 'You seat the handset in the rubber cups. The modem is ready.');
}

function dial(world, number) {
  if (world.current_room !== 'DESK') return missing(world, 'You need to be at your computer to dial.');
  if (!world.flags.modem_ready) {
    return missing(world, 'The modem has no line. Put the phone handset in the coupler.');
  }
  if (!/^\d+$/.test(number)) return refuse(world, 'UNKNOWN_NOUN', 'What number do you want to dial?');
  if (number !== '408') return reply(world, 'The war dialer finds no carriers there.');
  const found = reply(
    withFlags(world, { sunnyvale_found: true }),
    'WAR DIALER: SCANNING AREA CODE 408, SUNNYVALE',
    '(408) 311-2362  NO ANSWER',
    '(408) 311-2363  VOICE',
    '(408) 311-2364  CARRIER DETECTED',
    'One carrier found. CONNECT when ready.',
  );
  return { ...found, cue: 'dtmf:408' };
}

function connect(world) {
  if (world.current_room !== 'DESK') return missing(world, 'You need to be at your computer.');
  if (!world.flags.sunnyvale_found) return missing(world, 'No carrier. Dial Sunnyvale first.');
  const online = reply(withFlags(world, { modem_online: true }), 'CONNECT 300', 'LOGON:');
  return { ...online, cue: 'handshake' };
}

function hangUp(world) {
  if (!world.flags.modem_online) return nothingHappens(world);
  return reply(withFlags(world, { modem_online: false }), 'NO CARRIER');
}
