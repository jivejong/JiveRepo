import { randomUUID } from 'node:crypto';
import { expect, request as playwrightRequest, test } from '@playwright/test';
import { contrastOverLayers } from '../colorContrast.js';

const preferenceKey = 'ccm-theme-preference';

async function expectTheme(page, theme) {
  await expect.poll(() => page.locator('html').getAttribute('data-theme')).toBe(theme);
  await expect(page.locator('meta[name="theme-color"]')).toHaveAttribute('content',
    theme === 'dark' ? '#1A1A1F' : '#F5F3EE');
}

async function contrastOf(_page, locator, property = 'color') {
  const sample = await locator.evaluate((element, foregroundProperty) => {
    const backgrounds = [];
    for (let node = element; node; node = node.parentElement) {
      backgrounds.push(getComputedStyle(node).backgroundColor);
    }
    return {
      foreground: getComputedStyle(element)[foregroundProperty],
      backgroundsNearestFirst: backgrounds,
      canvas: getComputedStyle(document.documentElement).colorScheme === 'dark' ? '#000000' : '#FFFFFF',
    };
  }, property);
  return contrastOverLayers(sample.foreground, sample.backgroundsNearestFirst, sample.canvas);
}

async function seedTaskOwnedConflict(page, song) {
  await page.evaluate(async conflict => {
    const db = await new Promise((resolve, reject) => {
      const request = indexedDB.open('chart-manager', 1);
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
    await new Promise((resolve, reject) => {
      const transaction = db.transaction('meta', 'readwrite');
      transaction.objectStore('meta').put({
        key: 'last_sync_conflicts', value: [conflict], updatedAt: Date.now(),
      });
      transaction.oncomplete = resolve;
      transaction.onerror = () => reject(transaction.error);
      transaction.onabort = () => reject(transaction.error);
    });
    db.close();
    window.dispatchEvent(new Event('chart-cache-change'));
  }, { id: song.id, title: song.title, operation: 'update' });
}

test('FR-043 chart text, top bar, form input, offline banner and focus outline meet contrast in Light and Dark', async ({ page, context }) => {
  for (const theme of ['light', 'dark']) {
    await page.emulateMedia({ colorScheme: theme });
    await page.goto('/');
    await expectTheme(page, theme);

    await page.getByRole('button', { name: 'Settings' }).click();
    await page.getByRole('radio', { name: 'Light' }).focus();
    await page.keyboard.press('Tab');
    expect(await page.evaluate(() => document.activeElement.matches(':focus-visible'))).toBeTruthy();
    expect(await contrastOf(page, page.locator(':focus-visible'), 'outlineColor'), `${theme} focus outline`)
      .toBeGreaterThanOrEqual(3);

    await page.getByRole('button', { name: 'Songs' }).click();
    await page.getByPlaceholder(/Search songs, artists/).fill('Bye Bye Love');
    await page.getByText('Bye Bye Love', { exact: true }).click();
    await expect(page.locator('.chord-anchor-separator').first()).toBeVisible();
    for (const selector of ['.lyric-line', '.chord-anchor-symbol', '.chord-anchor-separator']) {
      expect(await contrastOf(page, page.locator(selector).first()), `${theme} ${selector}`)
        .toBeGreaterThanOrEqual(4.5);
    }

    await context.setOffline(true);
    const banner = page.locator('.offline-banner');
    await expect(banner).toBeVisible();
    expect(await contrastOf(page, banner), `${theme} offline banner`).toBeGreaterThanOrEqual(4.5);
    await context.setOffline(false);

    await page.getByRole('button', { name: 'Edit' }).click();
    await expect(page.locator('.topbar-title')).toHaveText('Edit song');
    expect(await contrastOf(page, page.locator('.topbar-title')), `${theme} top bar title`)
      .toBeGreaterThanOrEqual(4.5);
    expect(await contrastOf(page, page.locator('.form-input').first()), `${theme} form input`)
      .toBeGreaterThanOrEqual(4.5);
  }
});

test('FR-043 danger text meets contrast on effective surfaces in Light and Dark', async ({ page, context, request }) => {
  const suffix = randomUUID();
  const setlistName = `T16 Contrast setlist ${suffix}`;
  const songTitle = `T16 Contrast song ${suffix}`;
  const cleanupRequest = await playwrightRequest.newContext({
    baseURL: process.env.E2E_BASE_URL || 'http://localhost:3000',
  });
  let setlist = null;
  let song = null;
  const measuredContrasts = [];
  const recordContrast = async (theme, state, locator) => {
    const ratio = await contrastOf(page, locator);
    expect(ratio, `${theme} ${state} contrast ratio`).toBeGreaterThanOrEqual(4.5);
    measuredContrasts.push(`${theme}/${state}=${ratio.toFixed(2)}:1`);
  };

  try {
    const setlistResponse = await request.post('/api/setlists/mutations', { data: {
      operation_id: randomUUID(), type: 'create', setlist_id: null,
      base_updated_at: null, payload: { name: setlistName },
    } });
    expect(setlistResponse.ok(), `setlist fixture creation returned ${setlistResponse.status()}`).toBeTruthy();
    setlist = await setlistResponse.json();
    const songResponse = await request.post('/api/songs', { data: {
      title: songTitle, artist: 'T16 synthetic contrast fixture', chart_written_key: 'C', chart_source: '',
    } });
    expect(songResponse.ok(), `song fixture creation returned ${songResponse.status()}`).toBeTruthy();
    song = await songResponse.json();

    await page.emulateMedia({ colorScheme: 'light' });
    await page.goto('/');
    await page.getByPlaceholder(/Search songs, artists/).fill(songTitle);
    await expect(page.getByText(songTitle, { exact: true })).toBeVisible();
    await page.getByRole('button', { name: 'Settings' }).click();
    await expect(page.getByRole('radio', { name: 'System' })).toBeChecked();

    for (const theme of ['light', 'dark']) {
      if (theme === 'dark') {
        await page.getByRole('radio', { name: 'Dark' }).check();
      } else {
        await page.getByRole('radio', { name: 'Light' }).check();
      }
      await expectTheme(page, theme);
      await context.setOffline(true);
      await seedTaskOwnedConflict(page, song);

      const offlineStatus = page.getByText('○ Offline', { exact: true });
      const conflictHeading = page.getByText(/tablet change was replaced/);
      await expect(offlineStatus).toBeVisible();
      await expect(conflictHeading).toBeVisible();
      await recordContrast(theme, 'Settings Offline status', offlineStatus);
      await recordContrast(theme, 'Settings conflict heading', conflictHeading);

      await context.setOffline(false);
      await expect(page.getByText('● Online', { exact: true })).toBeVisible();
      await page.getByRole('button', { name: 'Songs' }).click();
      await page.getByPlaceholder(/Search songs, artists/).fill(songTitle);
      await page.getByText(songTitle, { exact: true }).click();
      await page.getByRole('button', { name: 'Edit' }).click();
      await page.locator('.form-input').first().fill('');
      await page.getByRole('button', { name: 'Save', exact: true }).click();
      const editError = page.getByText('Title is required', { exact: true });
      await expect(editError).toBeVisible();
      await recordContrast(theme, 'Edit error', editError);

      await page.getByRole('button', { name: 'Back' }).click();
      await page.getByRole('button', { name: 'Setlists' }).click();
      await page.getByText(setlistName, { exact: true }).click();
      const deleteButton = page.getByRole('button', { name: 'Delete setlist' });
      await expect(deleteButton).toBeVisible();
      await recordContrast(theme, 'setlist Delete control', deleteButton);
      await page.getByRole('button', { name: 'Back' }).click();
      await page.getByRole('button', { name: 'Settings' }).click();
    }
    console.log(`T16 effective foreground/background contrast: ${measuredContrasts.join(', ')}`);
  } finally {
    const cleanupFailures = [];
    if (song) {
      try {
        const currentSong = await cleanupRequest.get(`/api/songs/${song.id}`);
        if (currentSong.status() !== 404) {
          if (!currentSong.ok()) throw new Error(`Could not inspect T16 contrast song ${song.id}: HTTP ${currentSong.status()}`);
          const latest = await currentSong.json();
          const deletedSong = await cleanupRequest.delete(`/api/songs/${song.id}`, {
            data: { base_updated_at: latest.updated_at },
          });
          if (!deletedSong.ok()) throw new Error(`Could not clean up T16 contrast song ${song.id}: HTTP ${deletedSong.status()}`);
        }
        if ((await cleanupRequest.get(`/api/songs/${song.id}`)).status() !== 404) {
          throw new Error(`T16 contrast song ${song.id} remains after cleanup`);
        }
      } catch (error) {
        cleanupFailures.push(error.message);
      }
    }
    if (setlist) {
      try {
        const latest = await cleanupRequest.get(`/api/setlists/${setlist.id}`);
        if (!latest.ok()) throw new Error(`Could not inspect T16 contrast setlist ${setlist.id}: HTTP ${latest.status()}`);
        const current = await latest.json();
        const deletedSetlist = await cleanupRequest.post('/api/setlists/mutations', { data: {
          operation_id: randomUUID(), type: 'delete', setlist_id: setlist.id,
          base_updated_at: current.updated_at, payload: {},
        } });
        if (!deletedSetlist.ok()) throw new Error(`Could not clean up T16 contrast setlist ${setlist.id}: HTTP ${deletedSetlist.status()}`);
        if ((await cleanupRequest.get(`/api/setlists/${setlist.id}`)).status() !== 404) {
          throw new Error(`T16 contrast setlist ${setlist.id} remains after cleanup`);
        }
      } catch (error) {
        cleanupFailures.push(error.message);
      }
    }
    await cleanupRequest.dispose();
    if (cleanupFailures.length) throw new Error(cleanupFailures.join('; '));
  }
});

test('FR-031 FR-043 malformed-anchor warnings remain visible and themed in Light and Dark', async ({ page, request }) => {
  const title = `T16 Theme warning ${randomUUID()}`;
  // G's column 1 falls inside the emoji's surrogate pair; C sits on the space after x.
  const chartSource = '[Invented Verse]\n G C\n\u{1F3B8}x invented warning sample';
  const created = await request.post('/api/songs', { data: {
    title, artist: 'T16 synthetic test', chart_written_key: 'C', chart_source: chartSource,
  } });
  expect(created.ok(), `warning fixture creation returned ${created.status()}`).toBeTruthy();
  const song = await created.json();

  try {
    await page.emulateMedia({ colorScheme: 'light' });
    await page.goto('/');
    await page.getByRole('button', { name: 'Settings' }).click();
    await page.getByRole('radio', { name: 'Light' }).check();
    await page.getByRole('button', { name: 'Songs' }).click();
    await page.getByPlaceholder(/Search songs, artists/).fill(title);
    await page.getByText(title, { exact: true }).click();

    const warning = page.locator('.chord-anchor-symbol[data-anchor-warning="inside-surrogate-pair"]');
    await expect(warning).toBeVisible();
    await expect(warning).toHaveAttribute('title', /Stored column splits a surrogate pair/);
    await expectTheme(page, 'light');
    expect(await contrastOf(page, warning)).toBeGreaterThanOrEqual(4.5);

    await page.getByRole('button', { name: 'Back' }).click();
    await page.getByRole('button', { name: 'Settings' }).click();
    await page.getByRole('radio', { name: 'Dark' }).check();
    await page.getByRole('button', { name: 'Songs' }).click();
    await page.getByPlaceholder(/Search songs, artists/).fill(title);
    await page.getByText(title, { exact: true }).click();
    const darkWarning = page.locator('.chord-anchor-symbol[data-anchor-warning="inside-surrogate-pair"]');
    await expect(darkWarning).toBeVisible();
    await expect(darkWarning).toHaveAttribute('title', /Stored column splits a surrogate pair/);
    await expectTheme(page, 'dark');
    expect(await contrastOf(page, darkWarning)).toBeGreaterThanOrEqual(4.5);
  } finally {
    const current = await request.get(`/api/songs/${song.id}`);
    if (current.status() !== 404) {
      if (!current.ok()) throw new Error(`Could not inspect T16 warning fixture ${song.id}: HTTP ${current.status()}`);
      const latest = await current.json();
      const deleted = await request.delete(`/api/songs/${song.id}`, {
        data: { base_updated_at: latest.updated_at },
      });
      if (!deleted.ok()) throw new Error(`Could not clean up T16 warning fixture ${song.id}: HTTP ${deleted.status()}`);
    }
    if ((await request.get(`/api/songs/${song.id}`)).status() !== 404) {
      throw new Error(`T16 warning fixture ${song.id} remains after cleanup`);
    }
  }
});
