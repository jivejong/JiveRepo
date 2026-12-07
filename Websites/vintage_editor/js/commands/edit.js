const CLIPBOARD_MSG = 'Use the keyboard or long-press to cut, copy or paste.';

export function commands({ editor, dialogs }) {
  async function runCut() {
    const sel = editor.getSelection();
    if (sel.start === sel.end) {
      return;
    }
    if (!navigator.clipboard?.writeText) {
      await dialogs.alert(CLIPBOARD_MSG);
      return;
    }
    try {
      await navigator.clipboard.writeText(sel.text);
      editor.replaceRange(sel.start, sel.end, '');
    } catch {
      await dialogs.alert(CLIPBOARD_MSG);
    }
  }

  async function runCopy() {
    const sel = editor.getSelection();
    if (sel.start === sel.end) {
      return;
    }
    if (!navigator.clipboard?.writeText) {
      await dialogs.alert(CLIPBOARD_MSG);
      return;
    }
    try {
      await navigator.clipboard.writeText(sel.text);
    } catch {
      await dialogs.alert(CLIPBOARD_MSG);
    }
  }

  async function runPaste() {
    if (!navigator.clipboard?.readText) {
      await dialogs.alert(CLIPBOARD_MSG);
      return;
    }
    try {
      const clip = await navigator.clipboard.readText();
      const normalized = clip.replace(/\r\n|\r/g, '\n');
      const sel = editor.getSelection();
      editor.replaceRange(sel.start, sel.end, normalized);
    } catch {
      await dialogs.alert(CLIPBOARD_MSG);
    }
  }

  function runDelete() {
    const sel = editor.getSelection();
    if (sel.start !== sel.end) {
      editor.replaceRange(sel.start, sel.end, '');
    }
  }

  function runTimeDate() {
    const stamp = new Date().toLocaleString(undefined, { dateStyle: 'short', timeStyle: 'short' });
    const sel = editor.getSelection();
    editor.replaceRange(sel.start, sel.end, stamp);
  }

  return [
    { id: 'edit:undo', menu: 'Edit', label: 'Undo', shortcut: null, run: () => editor.undo() },
    { id: 'edit:cut', menu: 'Edit', label: 'Cut', shortcut: null, run: runCut },
    { id: 'edit:copy', menu: 'Edit', label: 'Copy', shortcut: null, run: runCopy },
    { id: 'edit:paste', menu: 'Edit', label: 'Paste', shortcut: null, run: runPaste },
    { id: 'edit:delete', menu: 'Edit', label: 'Delete', shortcut: null, run: runDelete },
    {
      id: 'edit:select-all',
      menu: 'Edit',
      label: 'Select All',
      shortcut: null,
      run: () => {
        editor.focus();
        editor.select(0, editor.getText().length);
      }
    },
    { id: 'edit:time-date', menu: 'Edit', label: 'Time/Date', shortcut: null, run: runTimeDate }
  ];
}
