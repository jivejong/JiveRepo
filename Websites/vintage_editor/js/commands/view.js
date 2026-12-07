export function commands({ textarea, editor, skins, cursor, sound }) {
  let wrapOn = true;

  function toggleWrap() {
    wrapOn = !wrapOn;
    textarea.setAttribute('wrap', wrapOn ? 'soft' : 'off');
    textarea.style.whiteSpace = wrapOn ? 'pre-wrap' : 'pre';
    cursor.update();
    editor.focus();
  }

  const skinCommands = skins.list().map((skin) => ({
    id: `skin:${skin.id}`,
    menu: 'View',
    label: skin.name,
    shortcut: null,
    checked: () => skins.getActive()?.id === skin.id,
    run: () => skins.chooseSkin(skin.id)
  }));

  return [
    {
      id: 'view:word-wrap',
      menu: 'View',
      label: 'Word Wrap',
      shortcut: null,
      checked: () => wrapOn,
      run: toggleWrap
    },
    ...skinCommands,
    {
      id: 'view:mute',
      menu: 'View',
      label: 'Mute',
      shortcut: null,
      checked: () => sound.isMuted(),
      run: () => sound.toggleMute()
    }
  ];
}
