function showModalDialog({ title, message, inputValue, buttons, allowEscape = true }) {
  return new Promise((resolve) => {
    const dialog = document.createElement('dialog');
    if (title) {
      const heading = document.createElement('strong');
      heading.textContent = title;
      dialog.appendChild(heading);
    }
    if (message) {
      const p = document.createElement('p');
      p.textContent = message;
      p.style.margin = '8px 0 0';
      dialog.appendChild(p);
    }
    let input = null;
    if (inputValue !== undefined) {
      const field = document.createElement('div');
      field.className = 'dialog-field';
      input = document.createElement('input');
      input.type = 'text';
      input.value = inputValue;
      field.appendChild(input);
      dialog.appendChild(field);
    }

    const actions = document.createElement('div');
    actions.className = 'dialog-actions';
    let settled = false;
    const finish = (value) => {
      if (settled) {
        return;
      }
      settled = true;
      dialog.close();
      dialog.remove();
      resolve(value);
    };

    for (const spec of buttons) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = spec.label;
      btn.addEventListener('click', () => finish(spec.value(input ? input.value : undefined)));
      actions.appendChild(btn);
    }
    dialog.appendChild(actions);

    dialog.addEventListener('cancel', (e) => {
      e.preventDefault();
      if (allowEscape) {
        finish(buttons[buttons.length - 1].value(undefined));
      }
    });
    if (input) {
      input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          finish(buttons[0].value(input.value));
        }
      });
    }

    document.body.appendChild(dialog);
    dialog.showModal();
    if (input) {
      input.focus();
      input.select();
    }
  });
}

export function confirm(message, okLabel = 'OK', cancelLabel = 'Cancel', allowEscape = true) {
  return showModalDialog({
    message,
    allowEscape,
    buttons: [
      { label: okLabel, value: () => true },
      { label: cancelLabel, value: () => false }
    ]
  });
}

export function alert(message) {
  return showModalDialog({
    message,
    buttons: [{ label: 'OK', value: () => undefined }]
  });
}

export function prompt(label, initial = '') {
  return showModalDialog({
    message: label,
    inputValue: initial,
    buttons: [
      { label: 'OK', value: (v) => v },
      { label: 'Cancel', value: () => null }
    ]
  });
}
