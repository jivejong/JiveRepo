import { randomUUID } from 'node:crypto';
import { expect, test } from '@playwright/test';
import { bracedLyric } from './chartText.js';

const WORDS = ['Alpha', 'Bravo', 'Charlie', 'Delta', 'Echo', 'Foxtrot', 'Golf', 'Hotel', 'India', 'Juliet',
  'Kilo', 'Lima', 'Mike', 'November', 'Oscar', 'Papa', 'Quebec', 'Romeo', 'Sierra', 'Tango', 'Uniform', 'Victor'];

test('R-006 the letters beside the song list jump to the songs under them and follow the sort', async ({ page, request }) => {
  const suffix = randomUUID().slice(0, 8);
  const artist = `R-006 index ${suffix}`;
  const ids = [];
  try {
    for (const word of WORDS) {
      const created = await request.post('/api/songs', { data: {
        title: `${word} index ${suffix}`, artist, chart_written_key: 'G', original_key: 'G',
        chart_source: ['[Invented section]', bracedLyric('Invented index line', [{ sym: 'G', pos: 0 }])].join('\n'),
      } });
      expect(created.status()).toBe(201);
      ids.push((await created.json()).id);
    }
    await page.goto('/');
    await page.getByPlaceholder(/Search songs/).fill(artist);
    await expect(page.locator('.song-row')).toHaveCount(WORDS.length);

    const rail = page.getByRole('navigation', { name: 'Jump in the song list' });
    await expect(rail).toBeVisible();
    const topOffset = title => page.evaluate(text => {
      const screen = document.querySelector('.screen');
      const row = [...document.querySelectorAll('.song-row')].find(item => item.textContent.startsWith(text));
      return Math.round(row.getBoundingClientRect().top - screen.getBoundingClientRect().top);
    }, title);

    // A letter with songs puts its first song at the top of the list.
    await rail.getByRole('button', { name: 'E', exact: true }).click();
    expect(Math.abs(await topOffset(`Echo index ${suffix}`))).toBeLessThanOrEqual(2);

    // A letter with no songs is dimmed and goes to the next letter that has some.
    await expect(rail.getByRole('button', { name: 'W', exact: true })).toHaveClass(/is-empty/);
    await rail.getByRole('button', { name: 'A', exact: true }).click();
    await rail.getByRole('button', { name: 'H', exact: true }).click();
    expect(Math.abs(await topOffset(`Hotel index ${suffix}`))).toBeLessThanOrEqual(2);

    // The rows do not hide behind the strip.
    const clearance = await page.evaluate(() => {
      const row = document.querySelector('.song-row .chevron').getBoundingClientRect();
      const strip = document.querySelector('.song-index-rail').getBoundingClientRect();
      return strip.left - row.right;
    });
    expect(clearance).toBeGreaterThanOrEqual(0);

    // Sorting by date added gives the strip month entries instead of letters.
    await page.getByLabel('Sort songs by').selectOption('created_at');
    await expect(rail.getByRole('button', { name: 'A', exact: true })).toHaveCount(0);
    expect(await rail.getByRole('button').count()).toBeGreaterThan(0);
  } finally {
    for (const id of ids) {
      const latest = await request.get(`/api/songs/${id}`);
      if (latest.status() !== 404) {
        const current = await latest.json();
        await request.delete(`/api/songs/${id}`, { data: { base_updated_at: current.updated_at } });
      }
    }
  }
});
