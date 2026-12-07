import { findNext, replaceSpan } from './text.js';

export function createFindPanel(editor, caret) {
  const dialog = document.createElement('dialog');
  dialog.id = 'find';
  dialog.innerHTML = `
    <div class="dialog-field">
      <label for="find-query">Find</label>
      <input id="find-query" type="text">
    </div>
    <div class="dialog-field" id="replace-row">
      <label for="replace-text">Replace with</label>
      <input id="replace-text" type="text">
    </div>
    <label class="dialog-row"><input id="find-case" type="checkbox"> Match case</label>
    <div class="dialog-status" id="find-status" aria-live="polite"></div>
    <div class="dialog-actions">
      <button type="button" id="btn-find-next">Find Next</button>
      <button type="button" id="btn-replace">Replace</button>
      <button type="button" id="btn-replace-all">Replace All</button>
      <button type="button" id="btn-find-close">Close</button>
    </div>
  `;
  document.body.appendChild(dialog);

  const queryInput = dialog.querySelector('#find-query');
  const replaceInput = dialog.querySelector('#replace-text');
  const replaceRow = dialog.querySelector('#replace-row');
  const caseBox = dialog.querySelector('#find-case');
  const statusEl = dialog.querySelector('#find-status');
  const btnReplace = dialog.querySelector('#btn-replace');
  const btnReplaceAll = dialog.querySelector('#btn-replace-all');

  let lastQuery = '';

  function open({ replace }) {
    replaceRow.style.display = replace ? '' : 'none';
    btnReplace.style.display = replace ? '' : 'none';
    btnReplaceAll.style.display = replace ? '' : 'none';
    statusEl.textContent = '';
    if (!dialog.open) {
      dialog.show();
    }
    queryInput.focus();
    queryInput.select();
  }

  function runFindNext() {
    const query = queryInput.value || lastQuery;
    if (!query) {
      open({ replace: false });
      return;
    }
    lastQuery = query;
    const sel = editor.getSelection();
    const match = findNext(editor.getText(), query, sel.end, caseBox.checked);
    if (!match) {
      statusEl.textContent = 'Not found.';
      return;
    }
    statusEl.textContent = '';
    editor.focus();
    editor.select(match.start, match.end);
    caret.reveal(match.start);
  }

  function selectionMatches(query) {
    const sel = editor.getSelection();
    if (sel.start === sel.end) {
      return false;
    }
    return caseBox.checked
      ? sel.text === query
      : sel.text.toLowerCase() === query.toLowerCase();
  }

  function runReplace() {
    const query = queryInput.value;
    if (!query) {
      return;
    }
    lastQuery = query;
    if (selectionMatches(query)) {
      const sel = editor.getSelection();
      editor.replaceRange(sel.start, sel.end, replaceInput.value);
    }
    runFindNext();
  }

  function runReplaceAll() {
    const query = queryInput.value;
    if (!query) {
      return;
    }
    lastQuery = query;
    const span = replaceSpan(editor.getText(), query, replaceInput.value, caseBox.checked);
    if (!span) {
      statusEl.textContent = 'Not found.';
      return;
    }
    statusEl.textContent = '';
    editor.replaceRange(span.start, span.end, span.text);
  }

  dialog.querySelector('#btn-find-next').addEventListener('click', runFindNext);
  btnReplace.addEventListener('click', runReplace);
  btnReplaceAll.addEventListener('click', runReplaceAll);
  dialog.querySelector('#btn-find-close').addEventListener('click', () => {
    dialog.close();
    editor.focus();
  });
  queryInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      runFindNext();
    }
  });

  return { open, findNext: runFindNext };
}
