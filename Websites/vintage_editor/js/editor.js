export function createEditor(textarea) {
  function getText() {
    return textarea.value;
  }

  function setText(text) {
    textarea.value = text;
  }

  function focus() {
    textarea.focus();
  }

  function onInput(fn) {
    textarea.addEventListener('input', fn);
  }

  function getSelection() {
    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    return { start, end, text: textarea.value.slice(start, end) };
  }

  function select(start, end) {
    textarea.setSelectionRange(start, end);
  }

  function replaceRange(start, end, text) {
    textarea.focus();
    textarea.setSelectionRange(start, end);
    if (text === '') {
      document.execCommand('delete', false, null);
    } else {
      document.execCommand('insertText', false, text);
    }
  }

  function undo() {
    textarea.focus();
    document.execCommand('undo', false, null);
  }

  return { getText, setText, focus, onInput, getSelection, select, replaceRange, undo };
}
