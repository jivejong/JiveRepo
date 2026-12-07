import { decodeUtf8, detectEol, toEditorText, toFileText } from '../text.js';
import { canWriteBack, download, openFile, pickAndSave, saveToHandle } from '../files.js';

export function commands({ editor, doc, dialogs, storage }) {
  async function confirmDiscard() {
    if (!doc.getState().dirty) {
      return true;
    }
    return dialogs.confirm('Discard unsaved changes?', 'Discard', 'Cancel');
  }

  async function runNew() {
    if (!(await confirmDiscard())) {
      return;
    }
    editor.setText('');
    doc.newDocument();
    storage.clearRecoveryIfOwned();
    editor.focus();
  }

  async function runOpen() {
    if (!(await confirmDiscard())) {
      return;
    }
    let picked;
    try {
      picked = await openFile();
    } catch {
      await dialogs.alert('Could not open the selected file.');
      return;
    }
    if (!picked) {
      return;
    }
    const raw = decodeUtf8(picked.bytes);
    if (raw === null) {
      await dialogs.alert('This file is not valid UTF-8 text and cannot be opened.');
      return;
    }
    const eol = detectEol(raw);
    editor.setText(toEditorText(raw));
    doc.loadDocument({ name: picked.name, handle: picked.handle, eol, dirty: false, restored: false });
    storage.clearRecoveryIfOwned();
    editor.focus();
  }

  async function runSaveAs() {
    const state = doc.getState();
    const rev = doc.getRevision();
    const fileText = toFileText(editor.getText(), state.eol);
    const suggested = state.name || 'untitled.txt';

    if (canWriteBack()) {
      try {
        const saved = await pickAndSave(suggested, fileText);
        if (!saved) {
          return;
        }
        doc.markSaved({ name: saved.name, handle: saved.handle }, rev);
        storage.clearRecoveryIfOwned();
      } catch {
        await dialogs.alert('Could not save the file.');
      }
      return;
    }

    const chosen = await dialogs.prompt('Save file as:', suggested);
    if (chosen === null || !chosen.trim()) {
      return;
    }
    const name = chosen.trim();
    download(name, fileText);
    doc.markSaved({ name, handle: null }, rev);
    storage.clearRecoveryIfOwned();
  }

  async function runSave() {
    const state = doc.getState();
    if (state.restored) {
      await runSaveAs();
      return;
    }
    const rev = doc.getRevision();
    const fileText = toFileText(editor.getText(), state.eol);

    if (canWriteBack()) {
      if (!state.handle) {
        await runSaveAs();
        return;
      }
      try {
        await saveToHandle(state.handle, fileText);
        doc.markSaved({}, rev);
        storage.clearRecoveryIfOwned();
      } catch {
        await dialogs.alert('Could not save the file. Permission may have been refused.');
      }
      return;
    }

    const name = state.name || 'untitled.txt';
    download(name, fileText);
    doc.markSaved({ name, handle: null }, rev);
    storage.clearRecoveryIfOwned();
  }

  return [
    { id: 'file:new', menu: 'File', label: 'New', shortcut: null, run: runNew },
    { id: 'file:open', menu: 'File', label: 'Open...', shortcut: 'Ctrl+O', run: runOpen },
    { id: 'file:save', menu: 'File', label: 'Save', shortcut: 'Ctrl+S', run: runSave },
    { id: 'file:save-as', menu: 'File', label: 'Save As...', shortcut: null, run: runSaveAs },
    { id: 'file:print', menu: 'File', label: 'Print...', shortcut: null, run: () => window.print() }
  ];
}
