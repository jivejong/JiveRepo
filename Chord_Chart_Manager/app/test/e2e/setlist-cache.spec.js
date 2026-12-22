import { expect, test as base } from '@playwright/test';
import { randomUUID } from 'node:crypto';

base.use({ serviceWorkers: 'block' });

const test = base.extend({
  library: async ({ request }, use) => {
    const suffix = randomUUID().slice(0, 8);
    const setlistName = `T31 gig ${suffix}`;
    const songIds = [];
    let setlistId = null;

    const addSong = async label => {
      const response = await request.post('/api/songs', { data: {
        title: `T31 ${label} ${suffix}`, artist: `T31 artist ${suffix}`, chart_written_key: 'C', bpm: 100,
        chart_source: 'C    G\nInvented line', operation_id: randomUUID(),
      } });
      expect(response.status(), `song HTTP ${response.status()}`).toBe(201);
      const created = await response.json();
      songIds.push(created.id);
      return created;
    };
    const mutate = async (type, id, baseUpdatedAt, payload) => {
      const response = await request.post('/api/setlists/mutations', { data: {
        operation_id: randomUUID(), type, setlist_id: id, base_updated_at: baseUpdatedAt, payload,
      } });
      expect(response.ok(), `setlist ${type} HTTP ${response.status()}`).toBeTruthy();
      return response.json();
    };
    const addSetlist = async song => {
      const setlist = await mutate('create', null, null, { name: setlistName });
      setlistId = setlist.id;
      await mutate('entry_add', setlist.id, setlist.updated_at, { song_id: song.id });
    };

    await use({ setlistName, addSong, addSetlist });

    if (setlistId !== null) {
      const latest = await (await request.get(`/api/setlists/${setlistId}`)).json();
      await mutate('delete', setlistId, latest.updated_at, {});
    }
    for (const id of songIds) {
      const latest = await (await request.get(`/api/songs/${id}`)).json();
      const deleted = await request.delete(`/api/songs/${id}`, { data: { base_updated_at: latest.updated_at } });
      expect(deleted.ok(), `song delete HTTP ${deleted.status()}`).toBeTruthy();
    }
  },
});

// What the device holds for one song.
const cached = (page, id) => page.evaluate(key => new Promise((resolve, reject) => {
  const open = indexedDB.open('chart-manager', 1);
  open.onerror = () => reject(open.error);
  open.onsuccess = () => {
    const request = open.result.transaction('songs').objectStore('songs').get(key);
    request.onsuccess = () => {
      open.result.close();
      resolve({ chart: Boolean(request.result?.chart_content), bpm: request.result?.bpm,
        unsent: request.result?._sync?.operation ?? null });
    };
    request.onerror = () => reject(request.error);
  };
}), id);

// Open the setlist and its song picker, which lists a new song once the screen
// has dealt with the server's song list.
async function openPicker(page, setlistName, newSong) {
  await page.getByRole('button', { name: 'Setlists', exact: true }).click();
  await page.getByText(setlistName, { exact: true }).click();
  await page.getByRole('button', { name: 'Add song' }).click();
  await expect(page.locator('option', { hasText: newSong.title })).toHaveCount(1);
}

test('R-057 R-025 opening a setlist keeps the cached charts and unsent edits', async ({ page, context, request, library }) => {
  const { setlistName, addSong, addSetlist } = library;
  const first = await addSong('first');
  await addSetlist(first);
  await page.goto('/');
  await expect.poll(async () => (await cached(page, first.id)).chart).toBe(true);

  // A song made on another device since the last sync.
  const second = await addSong('second');
  await openPicker(page, setlistName, second);
  expect(await cached(page, first.id)).toMatchObject({ chart: true });
  expect(await cached(page, second.id)).toMatchObject({ chart: true });

  await context.setOffline(true);
  await page.getByText(first.title, { exact: true }).first().click();
  await expect(page.locator('.chart-body')).toContainText('Invented line');
  await context.setOffline(false);

  // An edit that cannot be sent stays on the device as it was made.
  await page.route('**/api/songs/*', route => (route.request().method() === 'PUT' ? route.abort('failed') : route.continue()));
  await page.getByRole('button', { name: 'Edit' }).click();
  await page.locator('.form-group').filter({ hasText: 'BPM' }).locator('input').fill('177');
  await page.getByRole('button', { name: 'Save changes' }).click();
  await expect(page.getByText(/Failed to fetch|NetworkError|Load failed|remains queued/i)).toBeVisible();
  await page.reload();
  const third = await addSong('third');
  await openPicker(page, setlistName, third);
  expect(await cached(page, first.id)).toEqual({ chart: true, bpm: 177, unsent: 'update' });
  expect(await cached(page, third.id)).toMatchObject({ chart: true });

  await page.unroute('**/api/songs/*');
  await page.reload();
  await expect.poll(async () => (await (await request.get(`/api/songs/${first.id}`)).json()).bpm, { timeout: 20_000 }).toBe(177);
});
