import { createEditor } from './editor.js';
import { createDocument } from './document.js';
import { createStorage } from './storage.js';
import { createCaretLocator } from './caret.js';
import { createFindPanel } from './find.js';
import { createMenubar } from './menu.js';
import { createSkinManager } from './skins.js';
import { createCursor } from './cursor.js';
import { showBoot } from './boot.js';
import { createSound } from './sound.js';
import * as dialogs from './dialogs.js';
import { commands as fileCommands } from './commands/file.js';
import { commands as editCommands } from './commands/edit.js';
import { commands as searchCommands } from './commands/search.js';
import { commands as viewCommands } from './commands/view.js';

const textarea = document.getElementById('text');
const menubar = document.getElementById('menubar');
const printEl = document.getElementById('print');

const editor = createEditor(textarea);
const doc = createDocument();
const storage = createStorage((msg) => dialogs.alert(msg));
const caret = createCaretLocator(textarea);
const findPanel = createFindPanel(editor, caret);
const skins = createSkinManager(textarea, storage);
const cursor = createCursor(textarea, caret, () => skins.getActive());
const prefs = storage.readPrefs();
const sound = createSound(() => skins.getActive(), storage, prefs.muted);

let shortcutMap = new Map();

function matchShortcut(e) {
  if (e.key === 'F3' && !e.ctrlKey && !e.metaKey && !e.altKey) {
    return shortcutMap.get('f3');
  }
  if ((e.ctrlKey || e.metaKey) && !e.altKey && e.key.length === 1) {
    return shortcutMap.get(`ctrl+${e.key.toLowerCase()}`);
  }
  return undefined;
}

document.addEventListener('keydown', (e) => {
  const cmd = matchShortcut(e);
  if (cmd) {
    e.preventDefault();
    cmd.run();
  }
});

function getRecoveryPayload() {
  const docState = doc.getState();
  return docState.dirty ? { docState, text: editor.getText() } : null;
}

editor.onInput(() => {
  doc.markDirty();
  storage.scheduleRecovery(getRecoveryPayload);
  sound.playClick();
});

function flushRecovery() {
  const payload = getRecoveryPayload();
  if (payload) {
    storage.writeRecovery(payload.docState, payload.text);
  }
}

window.addEventListener('pagehide', flushRecovery);
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') {
    flushRecovery();
  }
});

window.addEventListener('beforeunload', (e) => {
  if (doc.getState().dirty) {
    e.preventDefault();
  }
});

window.addEventListener('beforeprint', () => {
  printEl.textContent = editor.getText();
});

async function init() {
  await skins.loadSkins();
  const initialSkin = skins.applySkin(prefs.skin);

  const context = { textarea, editor, doc, dialogs, storage, caret, findPanel, skins, cursor, sound };
  const allCommands = [
    ...fileCommands(context),
    ...editCommands(context),
    ...searchCommands(context),
    ...viewCommands(context)
  ];
  createMenubar(menubar, allCommands);
  shortcutMap = new Map(
    allCommands.filter((c) => c.shortcut).map((c) => [c.shortcut.toLowerCase(), c])
  );

  skins.onChange(async (skin) => {
    await showBoot(skin, textarea);
    cursor.update();
  });

  await showBoot(initialSkin, textarea);

  const saved = storage.readRecovery();
  if (saved) {
    const restore = await dialogs.confirm(
      'Restore unsaved text from the last session?',
      'Restore',
      'Discard',
      false
    );
    if (restore) {
      editor.setText(saved.text);
      doc.loadDocument({
        name: saved.name ?? null,
        handle: null,
        eol: saved.eol ?? '\n',
        dirty: true,
        restored: true
      });
      storage.writeRecovery(doc.getState(), saved.text);
    } else {
      storage.discardRecovery();
    }
  }
  editor.focus();
  cursor.update();
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('./sw.js');
  }
}

init();
