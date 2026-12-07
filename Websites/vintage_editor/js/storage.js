const RECOVERY_KEY = 'retro-notepad:recovery';
const PREFS_KEY = 'retro-notepad:prefs';

export function createStorage(onWriteError) {
  const owner = crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random()}`;
  let timer = null;
  let warned = false;

  function readRecovery() {
    try {
      const raw = localStorage.getItem(RECOVERY_KEY);
      if (!raw) {
        return null;
      }
      const parsed = JSON.parse(raw);
      return parsed && typeof parsed.text === 'string' ? parsed : null;
    } catch {
      return null;
    }
  }

  function writeRecovery(docState, text) {
    try {
      localStorage.setItem(RECOVERY_KEY, JSON.stringify({
        v: 1,
        text,
        name: docState.name,
        eol: docState.eol,
        owner
      }));
    } catch {
      if (!warned) {
        warned = true;
        onWriteError?.('Could not save the recovery copy to local storage.');
      }
    }
  }

  function scheduleRecovery(getPayload) {
    if (timer) {
      return;
    }
    timer = setTimeout(() => {
      timer = null;
      const payload = getPayload();
      if (payload) {
        writeRecovery(payload.docState, payload.text);
      }
    }, 2000);
  }

  function cancelScheduled() {
    if (timer) {
      clearTimeout(timer);
      timer = null;
    }
  }

  function clearRecoveryIfOwned() {
    cancelScheduled();
    const existing = readRecovery();
    if (existing && existing.owner === owner) {
      localStorage.removeItem(RECOVERY_KEY);
    }
  }

  function discardRecovery() {
    cancelScheduled();
    localStorage.removeItem(RECOVERY_KEY);
  }

  function readPrefs() {
    try {
      const raw = localStorage.getItem(PREFS_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch {
      return {};
    }
  }

  function writePrefs(prefs) {
    try {
      localStorage.setItem(PREFS_KEY, JSON.stringify(prefs));
    } catch {
      // Preferences are non-critical if quota is full.
    }
  }

  return {
    readRecovery,
    writeRecovery,
    scheduleRecovery,
    clearRecoveryIfOwned,
    discardRecovery,
    readPrefs,
    writePrefs
  };
}
