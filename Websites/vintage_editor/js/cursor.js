export function createCursor(textarea, caret, getSkin) {
  const el = document.createElement('div');
  el.id = 'cursor';
  el.setAttribute('aria-hidden', 'true');
  textarea.parentElement.appendChild(el);

  function update() {
    const skin = getSkin();
    const collapsed = textarea.selectionStart === textarea.selectionEnd;
    const focused = document.activeElement === textarea;
    if (!skin || !collapsed || !focused) {
      el.style.display = 'none';
      return;
    }

    const pos = caret.locate(textarea.selectionEnd);
    const vx = pos.x - textarea.scrollLeft;
    const vy = pos.y - textarea.scrollTop;
    const inView = vx >= 0 && vx < textarea.clientWidth &&
      vy >= 0 && vy + pos.height <= textarea.clientHeight + 2;
    if (!inView) {
      el.style.display = 'none';
      return;
    }

    const { shape, blinkMs, label } = skin.cursor;
    el.style.display = 'flex';
    el.textContent = label ?? '';
    el.style.animation = `cursor-blink ${blinkMs * 2}ms step-end infinite`;

    if (shape === 'underline') {
      el.style.width = '1ch';
      el.style.height = '3px';
      el.style.transform = `translate(${vx}px, ${vy + pos.height - 3}px)`;
    } else if (shape === 'bar') {
      el.style.width = '2px';
      el.style.height = `${pos.height}px`;
      el.style.transform = `translate(${vx}px, ${vy}px)`;
    } else {
      el.style.width = '1ch';
      el.style.height = `${pos.height}px`;
      el.style.transform = `translate(${vx}px, ${vy}px)`;
    }
  }

  textarea.addEventListener('input', update);
  textarea.addEventListener('scroll', update);
  textarea.addEventListener('focus', update);
  textarea.addEventListener('blur', update);
  document.addEventListener('selectionchange', () => {
    if (document.activeElement === textarea) {
      update();
    }
  });
  window.addEventListener('resize', update);
  document.fonts?.ready?.then(update);

  return { update };
}
