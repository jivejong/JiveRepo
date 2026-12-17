import { afterEach, describe, expect, it, vi } from 'vitest';
import { songs } from '../../src/lib/api.js';

afterEach(() => vi.unstubAllGlobals());

describe('API request timeout', () => {
  it('R-121 a request the server never answers ends with an error after about 15 seconds', async () => {
    vi.stubGlobal('fetch', (_url, { signal }) => new Promise((_resolve, reject) => {
      signal.addEventListener('abort', () => reject(signal.reason));
    }));
    const started = Date.now();
    await expect(songs.list()).rejects.toMatchObject({ name: 'TimeoutError' });
    const elapsed = Date.now() - started;
    expect(elapsed).toBeGreaterThanOrEqual(14_500);
    expect(elapsed).toBeLessThan(17_000);
  }, 20_000);
});
