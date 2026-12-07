export function canWriteBack() {
  return typeof window.showOpenFilePicker === 'function' &&
    typeof window.showSaveFilePicker === 'function';
}

export async function openFile() {
  if (canWriteBack()) {
    try {
      const [handle] = await window.showOpenFilePicker();
      const file = await handle.getFile();
      return { name: file.name, handle, bytes: new Uint8Array(await file.arrayBuffer()) };
    } catch (err) {
      if (err.name === 'AbortError') {
        return null;
      }
      throw err;
    }
  }

  return new Promise((resolve) => {
    const input = document.createElement('input');
    input.type = 'file';
    input.addEventListener('change', async () => {
      const file = input.files?.[0];
      if (!file) {
        resolve(null);
        return;
      }
      resolve({ name: file.name, handle: null, bytes: new Uint8Array(await file.arrayBuffer()) });
    });
    input.addEventListener('cancel', () => resolve(null));
    input.click();
  });
}

export async function saveToHandle(handle, text) {
  const writable = await handle.createWritable();
  await writable.write(text);
  await writable.close();
}

export async function pickAndSave(suggestedName, text) {
  try {
    const handle = await window.showSaveFilePicker({ suggestedName });
    await saveToHandle(handle, text);
    return { name: handle.name, handle };
  } catch (err) {
    if (err.name === 'AbortError') {
      return null;
    }
    throw err;
  }
}

export function download(name, text) {
  const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
