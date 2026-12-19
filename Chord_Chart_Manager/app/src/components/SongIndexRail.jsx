import React, { useRef } from 'react';

// A strip of letters (or eras, or months) at the right edge of the song list. Tap one, or
// drag along the strip, to jump the list to it.
export default function SongIndexRail({ entries, top, height, label, onJump }) {
  const rail = useRef(null);

  const jumpAt = clientY => {
    const box = rail.current?.getBoundingClientRect();
    if (!box || !box.height || !entries.length) return;
    const ratio = Math.min(0.999999, Math.max(0, (clientY - box.top) / box.height));
    onJump(Math.floor(ratio * entries.length));
  };

  return (
    <div className="song-index-anchor">
      <nav
        ref={rail}
        className="song-index-rail"
        aria-label={label}
        style={{ top, height }}
        onPointerDown={event => {
          if (event.pointerType === 'mouse') return;   // a mouse uses the click on the button
          event.currentTarget.setPointerCapture?.(event.pointerId);
          jumpAt(event.clientY);
        }}
        onPointerMove={event => {
          if (event.pointerType !== 'mouse' && event.buttons) jumpAt(event.clientY);
        }}
      >
        {entries.map((entry, position) => (
          <button
            key={entry.id}
            type="button"
            className={`song-index-item${entry.index === null ? ' is-empty' : ''}`}
            title={entry.title}
            aria-label={entry.title}
            onClick={() => onJump(position)}
          >
            {entry.label}
          </button>
        ))}
      </nav>
    </div>
  );
}
