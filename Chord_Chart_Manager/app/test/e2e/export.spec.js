import { expect, test as base } from '@playwright/test';
import { randomUUID } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { read } = require('../docxRead.cjs');
const { pool } = require('../../server/db.js');

// page.route has to see the app's requests.
base.use({ serviceWorkers: 'block' });

const CHART = [
  '[Verse]',
  'C     G7      Am          F#m',
  'Invented opening line for the export test',
  '{C}I{Bm}nvented words with {F}braces',
  '| C   | G    Am |',
  'Invented paired lyric line here',
  'C  F  G  x2',
  '(Verse) x2',
].join('\n');

const test = base.extend({
  library: async ({ request }, use) => {
    const suffix = randomUUID().slice(0, 8);
    const names = {
      artist: `T30 artist ${suffix}`,
      genres: [`T30 blues ${suffix}`, `T30 jazz ${suffix}`, `T30 unused ${suffix}`],
      vibe: `T30 beach ${suffix}`,
      setlist: `T30 gig ${suffix}`,
      first: `T30 alpha ${suffix}`,
      second: `T30 beta ${suffix}`,
    };
    const songIds = [];
    let setlistId = null;

    const define = async (category, name) => {
      const response = await request.post('/api/tag-definitions', { data: { category, name } });
      expect(response.ok(), `definition HTTP ${response.status()}`).toBeTruthy();
    };
    const song = async data => {
      const response = await request.post('/api/songs', { data: {
        artist: names.artist, chart_written_key: 'C', chart_source: CHART, operation_id: randomUUID(), ...data,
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

    for (const name of names.genres) await define('Genre', name);
    await define('Vibe', names.vibe);
    const first = await song({ title: names.first, bpm: 100,
      genres: [{ name: names.genres[0] }], vibes: [{ name: names.vibe }] });
    await song({ title: names.second, genres: [{ name: names.genres[1] }] });
    const addToSetlist = async entry => {
      const setlist = await mutate('create', null, null, { name: names.setlist });
      setlistId = setlist.id;
      await mutate('entry_add', setlist.id, setlist.updated_at, { song_id: first.id, ...entry });
    };

    await use({ names, first, addToSetlist });

    if (setlistId !== null) {
      const latest = await (await request.get(`/api/setlists/${setlistId}`)).json();
      await mutate('delete', setlistId, latest.updated_at, {});
    }
    for (const id of songIds) {
      const latest = await (await request.get(`/api/songs/${id}`)).json();
      const deleted = await request.delete(`/api/songs/${id}`, { data: { base_updated_at: latest.updated_at } });
      expect(deleted.ok(), `song delete HTTP ${deleted.status()}`).toBeTruthy();
    }
    await pool.query('DELETE FROM public.genres WHERE name = ANY($1)', [names.genres]);
    await pool.query('DELETE FROM public.vibes WHERE name = $1', [names.vibe]);
    await pool.query('DELETE FROM public.artists WHERE name = $1', [names.artist]);
  },
});

const downloadButton = page => page.getByRole('button', { name: 'Download Word file' });

async function openExport(page) {
  await page.getByRole('button', { name: 'Settings', exact: true }).click();
  await page.getByRole('button', { name: 'Export to Word' }).click();
  await expect(page.locator('.topbar-title')).toHaveText('Export to Word');
}

async function download(page) {
  const [file] = await Promise.all([page.waitForEvent('download'), downloadButton(page).click()]);
  expect(file.suggestedFilename()).toMatch(/^chord-charts-\d{4}-\d{2}-\d{2}\.docx$/);
  return read(readFileSync(await file.path()));
}

const headings = paragraphs => paragraphs.filter(p => p.style === 'Heading2').map(p => p.text.split(' – ')[0]);

// The chart screen as text lines, with each chord at the character column where
// it is drawn. A paired literal row gives its chords only, without its bar lines.
function screenLines(page) {
  return page.locator('.chart-body').evaluate(body => {
    const context = document.createElement('canvas').getContext('2d');
    const place = (items, lyric) => {
      const style = getComputedStyle(lyric);
      context.font = style.font;
      const cell = context.measureText('0').width;
      const origin = lyric.getBoundingClientRect().left + parseFloat(style.paddingLeft);
      return [...items].reduce((row, item) => {
        const column = Math.round((item.getBoundingClientRect().left - origin) / cell);
        return row.padEnd(column) + item.textContent;
      }, '');
    };
    const selector = '.chart-section-label, .chart-line, .paired-literal-scroll, '
      + '.chord-only-line:not(.paired-literal-chords), .tab-line, .section-ref-line, .section-with-chords-line';
    return [...body.querySelectorAll(selector)].flatMap(node => {
      const text = value => ({ text: value.replace(/\u00a0/g, ' ').trimEnd() });
      if (node.matches('.chart-section-label')) return [text(`[${node.textContent}]`)];
      if (node.matches('.section-ref-line')) {
        const [, ref, times] = /^(.*?)(?: ×(\d+))?$/.exec(node.textContent);
        return [text(`(${ref})${times ? ` x${times}` : ''}`)];
      }
      if (node.matches('.paired-literal-scroll')) {
        const lyric = node.querySelector('.paired-literal-lyric');
        return [
          { ...text(place(node.querySelectorAll('.raw-chord-token'), lyric)), chordsOnly: true },
          text(lyric.textContent),
        ];
      }
      if (node.matches('.chart-line')) {
        const lyric = node.querySelector('.lyric-line');
        const chords = node.querySelector('.chord-line');
        return [
          ...(chords ? [text(place(chords.querySelectorAll('.chord-anchor'), lyric))] : []),
          text(lyric.textContent),
        ];
      }
      return [text(node.textContent)];
    });
  });
}

test('R-135 R-137 the Export screen downloads the chosen songs as a Word file', async ({ page, library }) => {
  const { names } = library;
  await page.goto('/');
  await openExport(page);

  // The entire library is the starting choice.
  expect(headings(await download(page))).toEqual(expect.arrayContaining([names.first, names.second]));
  await expect(page.getByText(/^Downloaded chord-charts-/)).toBeVisible();

  await page.getByRole('radio', { name: 'Genres' }).check();
  await expect(downloadButton(page)).toBeDisabled();
  await page.getByRole('checkbox', { name: names.genres[0] }).check();
  await page.getByRole('checkbox', { name: names.genres[1] }).check();
  expect(headings(await download(page))).toEqual([names.first, names.second]);

  await page.getByLabel('Only songs that are also in').selectOption('vibe');
  await expect(downloadButton(page)).toBeDisabled();
  await page.getByRole('checkbox', { name: names.vibe }).check();
  expect(headings(await download(page))).toEqual([names.first]);

  await page.getByRole('radio', { name: 'Artists' }).check();
  await page.getByRole('searchbox', { name: 'Search artists' }).fill(names.artist);
  await page.getByRole('checkbox', { name: names.artist }).check();
  expect(headings(await download(page))).toEqual([names.first, names.second]);

  await page.getByRole('radio', { name: 'Genres' }).check();
  await page.getByRole('checkbox', { name: names.genres[2] }).check();
  await downloadButton(page).click();
  await expect(page.getByRole('alert')).toHaveText('No songs match this selection');
  await expect(downloadButton(page)).toBeEnabled();

  await page.getByRole('button', { name: 'Back to Settings' }).click();
  await expect(page.getByRole('button', { name: 'Export to Word' })).toBeVisible();
});

test('R-136 a setlist page matches what the chart screen shows', async ({ page, library }) => {
  const { names, addToSetlist } = library;
  await addToSetlist({ transposed_key: 'E', capo_fret: 2 });

  await page.goto('/');
  await openExport(page);
  await page.getByRole('radio', { name: 'Setlists' }).check();
  await page.getByRole('checkbox', { name: names.setlist }).check();
  const paragraphs = await download(page);
  const heading = paragraphs.find(p => p.style === 'Heading2').text;
  const details = paragraphs.filter(p => p.style === 'CCMDetails').map(p => p.text).join('\n');
  const chart = paragraphs.filter(p => p.style === 'CCMChart').map(p => p.text.trimEnd());

  // The setlist screen saves song-list rows, which have no chart, over the cached
  // songs, and can do so after the chart has loaded (log L-133). Keep it out.
  await page.route('**/api/songs', route => route.abort('failed'));
  await page.getByRole('button', { name: 'Setlists', exact: true }).click();
  await page.getByText(names.setlist, { exact: true }).click();
  await page.getByText(names.first, { exact: true }).click();
  await expect(page.locator('.transpose-key')).toHaveText('E');
  await expect(page.getByText('Capo 2', { exact: true })).toBeVisible();
  expect(heading).toContain(`${names.first} – E\t`);
  expect(details).toContain('Capo 2');

  // Poll: the screen places chords after it has measured the text.
  await expect.poll(async () => {
    const screen = await screenLines(page);
    const differences = [];
    for (let i = 0; i < Math.max(screen.length, chart.length); i += 1) {
      const file = screen[i]?.chordsOnly ? chart[i]?.replace(/\|/g, ' ').trimEnd() : chart[i];
      if (screen[i]?.text !== file) differences.push({ line: i, screen: screen[i]?.text, file });
    }
    if (differences.length) console.log(JSON.stringify(differences));
    return differences;
  }).toEqual([]);
  // The chart was moved from C: the comparison is not of the written chords.
  expect(chart.join('\n')).not.toContain('G7');
  expect(chart.join('\n')).toContain('C#m');
});

test('R-137 export is off without the server and says what is not in the file', async ({ page, context, request, library }) => {
  const { names, first } = library;
  await page.goto('/');
  await expect(page.getByText(names.first, { exact: true })).toBeVisible();
  await openExport(page);
  await expect(downloadButton(page)).toBeEnabled();

  await context.setOffline(true);
  await expect(page.getByText('This device is offline. Exporting needs a connection.')).toBeVisible();
  await expect(downloadButton(page)).toBeDisabled();
  await context.setOffline(false);
  await expect(downloadButton(page)).toBeEnabled();

  const unreachable = page.getByText('Could not reach the server. Exporting needs a working connection.');
  await page.route('**/healthz', route => route.abort('failed'));
  await page.getByRole('button', { name: 'Back to Settings' }).click();
  await page.getByRole('button', { name: 'Export to Word' }).click();
  await expect(unreachable).toBeVisible();
  await expect(downloadButton(page)).toBeDisabled();
  await page.unroute('**/healthz');
  await page.getByRole('button', { name: 'Try again' }).click();
  await expect(downloadButton(page)).toBeEnabled();

  // The server goes away after the screen has opened.
  await page.route('**/api/export/docx', route => route.abort('failed'));
  await downloadButton(page).click();
  await expect(unreachable).toBeVisible();
  await expect(downloadButton(page)).toBeDisabled();
  await page.unroute('**/api/export/docx');

  // An edit that cannot be sent stays queued.
  await page.route('**/api/songs/*', route => (route.request().method() === 'PUT' ? route.abort('failed') : route.continue()));
  await page.getByRole('button', { name: 'Songs', exact: true }).click();
  await page.getByText(names.first, { exact: true }).click();
  await page.getByRole('button', { name: 'Edit' }).click();
  await page.locator('.form-group').filter({ hasText: 'BPM' }).locator('input').fill('177');
  await page.getByRole('button', { name: 'Save changes' }).click();
  await expect(page.getByText(/Failed to fetch|NetworkError|Load failed|remains queued/i)).toBeVisible();
  await page.reload();
  await openExport(page);
  await expect(page.getByText('1 change is waiting to sync and is not in the file.')).toBeVisible();
  await page.getByRole('radio', { name: 'Genres' }).check();
  await page.getByRole('checkbox', { name: names.genres[0] }).check();
  const details = (await download(page)).filter(p => p.style === 'CCMDetails').map(p => p.text).join('\n');
  expect(details).toContain('100 BPM');
  expect(details).not.toContain('177');

  await page.unroute('**/api/songs/*');
  await page.reload();
  await expect.poll(async () => (await (await request.get(`/api/songs/${first.id}`)).json()).bpm, { timeout: 20_000 }).toBe(177);
  await openExport(page);
  await expect(page.getByText(/waiting to sync/)).toHaveCount(0);
});
