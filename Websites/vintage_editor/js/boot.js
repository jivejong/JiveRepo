export function showBoot(skin, textarea) {
  return new Promise((resolve) => {
    const selStart = textarea.selectionStart;
    const selEnd = textarea.selectionEnd;
    textarea.blur();

    const overlay = document.createElement('div');
    overlay.id = 'boot';
    overlay.setAttribute('aria-live', 'polite');

    if (skin.boot.image) {
      const img = document.createElement('img');
      img.src = `./skins/${skin.id}/${skin.boot.image}`;
      img.alt = `${skin.name} boot`;
      img.style.maxWidth = '100%';
      img.style.display = 'block';
      img.style.marginBottom = '12px';
      overlay.appendChild(img);
    }

    const textBox = document.createElement('div');
    overlay.appendChild(textBox);
    document.body.appendChild(overlay);

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const timers = [];

    if (reducedMotion) {
      textBox.textContent = skin.boot.lines.map((l) => l.text).join('\n');
    } else {
      for (const line of skin.boot.lines) {
        timers.push(setTimeout(() => {
          textBox.textContent += (textBox.textContent ? '\n' : '') + line.text;
        }, line.atMs));
      }
    }

    let done = false;
    const finish = () => {
      if (done) {
        return;
      }
      done = true;
      for (const id of timers) {
        clearTimeout(id);
      }
      window.removeEventListener('keydown', onKey, true);
      overlay.removeEventListener('click', finish);
      overlay.remove();
      textarea.focus();
      textarea.setSelectionRange(selStart, selEnd);
      resolve();
    };

    const onKey = (e) => {
      e.preventDefault();
      e.stopPropagation();
      finish();
    };

    window.addEventListener('keydown', onKey, true);
    overlay.addEventListener('click', finish);
    timers.push(setTimeout(finish, Math.min(skin.boot.durationMs, 3000)));
  });
}
