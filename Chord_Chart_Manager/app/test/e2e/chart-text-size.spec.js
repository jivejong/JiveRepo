import { randomUUID } from 'node:crypto';
import { expect, test } from '@playwright/test';
import { bracedLyric } from './chartText.js';

test('R-045 the buttons beside the auto-scroll controls change the text size, stop at the ends and match Settings', async ({ page, request }) => {
  const suffix = randomUUID();
  const title = `R-045 size ${suffix}`;
  const created = await request.post('/api/songs', { data: {
    title, artist: `R-045 synthetic ${suffix}`, chart_written_key: 'G', original_key: 'G',
    chart_source: ['[Invented section]',
      bracedLyric('Invented size line one has no source lyrics', [{ sym: 'G', pos: 0 }, { sym: 'D', pos: 20 }]),
    ].join('\n'),
  } });
  expect(created.status()).toBe(201);
  const song = await created.json();
  try {
    await page.goto('/');
    await page.getByPlaceholder(/Search songs/).fill(title);
    await page.getByText(title, { exact: true }).click();
    const smaller = page.getByRole('button', { name: 'Smaller chart text' });
    const larger = page.getByRole('button', { name: 'Larger chart text' });
    const label = page.locator('.chart-size-label');
    const scale = () => page.locator('.chart-view').evaluate(node => node.style.getPropertyValue('--chart-font-scale'));

    await expect(label).toHaveText('Default');
    expect(await scale()).toBe('1');

    await smaller.click();
    await expect(label).toHaveText('-1 Smaller');
    expect(await scale()).toBe('0.925');
    await smaller.click();
    await expect(label).toHaveText('-2 Smallest');
    expect(await scale()).toBe('0.85');
    await expect(smaller).toBeDisabled();
    expect(await page.evaluate(() => localStorage.getItem('ccm-chart-size'))).toBe('-2');

    // The choice is the same device-wide setting that Settings shows, and it survives a reload.
    await page.reload();
    await page.getByPlaceholder(/Search songs/).fill(title);
    await page.getByText(title, { exact: true }).click();
    await expect(label).toHaveText('-2 Smallest');
    expect(await scale()).toBe('0.85');
    await page.getByRole('button', { name: 'Back' }).click();
    await page.getByRole('button', { name: 'Settings' }).click();
    await expect(page.getByLabel('Chart text size')).toHaveValue('-2');
    await page.getByLabel('Chart text size').selectOption('1');
    await page.getByRole('button', { name: 'Songs' }).click();
    await page.getByPlaceholder(/Search songs/).fill(title);
    await page.getByText(title, { exact: true }).click();
    await expect(label).toHaveText('+1 Larger');
    await larger.click();
    await expect(label).toHaveText('+2 Largest');
    expect(await scale()).toBe('1.15');
    await expect(larger).toBeDisabled();
  } finally {
    const latest = await request.get(`/api/songs/${song.id}`);
    if (latest.status() !== 404) {
      const current = await latest.json();
      await request.delete(`/api/songs/${song.id}`, { data: { base_updated_at: current.updated_at } });
    }
    await page.evaluate(() => localStorage.removeItem('ccm-chart-size')).catch(() => {});
  }
});
