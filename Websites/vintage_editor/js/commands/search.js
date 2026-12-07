import { lineStart, parseLineNumber } from '../text.js';

export function commands({ editor, caret, findPanel, dialogs }) {
  async function runGoTo() {
    const input = await dialogs.prompt('Line number:', '');
    if (input === null) {
      return;
    }
    const line = parseLineNumber(input);
    if (line === null) {
      await dialogs.alert('Enter a positive line number.');
      return;
    }
    const pos = lineStart(editor.getText(), line);
    editor.focus();
    editor.select(pos, pos);
    caret.reveal(pos);
  }

  return [
    { id: 'search:find', menu: 'Search', label: 'Find...', shortcut: 'Ctrl+F', run: () => findPanel.open({ replace: false }) },
    { id: 'search:find-next', menu: 'Search', label: 'Find Next', shortcut: 'F3', run: () => findPanel.findNext() },
    { id: 'search:replace', menu: 'Search', label: 'Replace...', shortcut: 'Ctrl+H', run: () => findPanel.open({ replace: true }) },
    { id: 'search:goto', menu: 'Search', label: 'Go To...', shortcut: 'Ctrl+G', run: runGoTo }
  ];
}
