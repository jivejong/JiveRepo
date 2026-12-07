const MIRROR_PROPS = [
  'fontFamily', 'fontSize', 'fontWeight', 'fontStyle', 'lineHeight',
  'letterSpacing', 'tabSize', 'paddingTop', 'paddingRight', 'paddingBottom',
  'paddingLeft', 'whiteSpace', 'overflowWrap', 'wordBreak', 'textTransform'
];

export function createCaretLocator(textarea) {
  const mirror = document.createElement('div');
  mirror.setAttribute('aria-hidden', 'true');
  Object.assign(mirror.style, {
    position: 'absolute',
    top: '0',
    left: '0',
    visibility: 'hidden',
    pointerEvents: 'none',
    overflow: 'hidden',
    boxSizing: 'content-box'
  });
  textarea.parentElement.appendChild(mirror);

  let lineCache = null;

  function syncStyle() {
    const cs = getComputedStyle(textarea);
    for (const prop of MIRROR_PROPS) {
      mirror.style[prop] = cs[prop];
    }
    const padX = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight);
    mirror.style.width = `${Math.max(0, textarea.clientWidth - padX)}px`;
    lineCache = null;
  }

  function locate(index) {
    syncStyle();
    const text = textarea.value;
    const clamped = Math.max(0, Math.min(index, text.length));
    const lineStart = text.lastIndexOf('\n', clamped - 1) + 1;
    const prefix = text.slice(0, lineStart);

    if (!lineCache || lineCache.lineStart !== lineStart || lineCache.prefix !== prefix) {
      mirror.textContent = prefix;
      const lineMarker = document.createElement('span');
      lineMarker.textContent = '\u200b';
      mirror.appendChild(lineMarker);
      lineCache = { lineStart, prefix, top: lineMarker.offsetTop };
    }

    const marker = document.createElement('span');
    marker.textContent = '\u200b';
    mirror.textContent = text.slice(lineStart, clamped);
    mirror.appendChild(marker);
    const padTop = parseFloat(mirror.style.paddingTop) || 0;
    const height = marker.offsetHeight || parseFloat(mirror.style.lineHeight) || 20;
    return {
      x: marker.offsetLeft,
      y: lineCache.top + marker.offsetTop - padTop,
      height
    };
  }

  function reveal(index) {
    const pos = locate(index);
    const viewTop = textarea.scrollTop;
    const viewBottom = viewTop + textarea.clientHeight;
    if (pos.y < viewTop || pos.y + pos.height > viewBottom) {
      textarea.scrollTop = Math.max(0, pos.y - textarea.clientHeight / 2);
    }
    const viewLeft = textarea.scrollLeft;
    const viewRight = viewLeft + textarea.clientWidth;
    if (pos.x < viewLeft || pos.x > viewRight) {
      textarea.scrollLeft = Math.max(0, pos.x - textarea.clientWidth / 2);
    }
  }

  return { locate, reveal };
}
