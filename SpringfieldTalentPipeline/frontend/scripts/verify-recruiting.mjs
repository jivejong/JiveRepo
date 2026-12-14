/**
 * The opening page, profiles and reject, driven in real Chromium against the live backend.
 *
 * Makes live Gemini calls. It creates requisitions of its own and deletes (cancels) the ones still
 * open when it finishes.
 *
 * Usage: node scripts/verify-recruiting.mjs [baseUrl]
 */
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';

const BASE_URL = process.argv[2] ?? 'http://localhost:5173';
const SHOTS = new URL('../screenshots/recruiting/', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1');
const AI_TIMEOUT = 120000;
const STAMP = Date.now();
const FIRST = `Recruit A ${STAMP}`;
const SECOND = `Recruit B ${STAMP}`;

let failures = 0;
function check(label, condition, detail) {
  if (!condition) failures += 1;
  console.log(`  [${condition ? 'PASS' : 'FAIL'}] ${label}${detail ? ` — ${detail}` : ''}`);
}

mkdirSync(SHOTS, { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage();
const consoleErrors = [];
// Portraits come from a third-party CDN, so a missing image is not a fault of the app.
page.on('console', (m) => {
  if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) consoleErrors.push(m.text());
});
page.on('dialog', (dialog) => dialog.accept());

const testId = (id) => page.getByTestId(id);
const visible = (id, timeout = 30000) => page.waitForSelector(`[data-testid="${id}"]`, { state: 'visible', timeout });
const openRow = (title) => testId('open-requisition-row').filter({ hasText: title });
const closedRow = (title) => testId('closed-requisition-row').filter({ hasText: title });
const moeRow = () => testId('match-row').filter({ hasText: 'Moe Szyslak' });

async function addMoeFromSearch(targetLabel) {
  await testId('toggle-search').click();
  await testId('search-input').fill('szyslak');
  await testId('search-button').click();
  const row = testId('result-row').filter({ hasText: 'Moe Szyslak' });
  await row.getByTestId('view-profile').click();
  await visible('profile-details');
  const value = await testId('add-target').locator('option', { hasText: targetLabel }).getAttribute('value');
  await testId('add-target').selectOption(value);
  await testId('add-submit').click();
}

console.log(`\nRecruiting flow against ${BASE_URL}\n`);

console.log('1. Opening page, then a new requisition');
await page.goto(BASE_URL, { waitUntil: 'domcontentloaded' });
check('search is offered on the opening page', (await testId('toggle-search').count()) === 1);

/** True when the search button sits above both lists on screen. */
async function searchIsAboveLists() {
  const top = async (id) => (await testId(id).boundingBox()).y;
  const search = await top('toggle-search');
  return (
    search < (await top('toggle-open-requisitions')) &&
    search < (await top('toggle-closed-requisitions'))
  );
}
await visible('toggle-closed-requisitions');
check('search sits above the open and closed lists', await searchIsAboveLists());

for (const name of ['open', 'closed']) {
  const list = testId(`${name}-requisitions`);
  await list.first().waitFor({ timeout: 15000 });
  await testId(`toggle-${name}-requisitions`).click();
  check(`the ${name} list can be hidden`, (await list.count()) === 0);
  await testId(`toggle-${name}-requisitions`).click();
  check(`and the ${name} list shown again`, (await list.count()) > 0);
}
await testId('toggle-closed-requisitions').click();

await testId('req-title').fill(FIRST);
await testId('req-submit').click();
await visible('matches-list');
check('search is gone once a requisition is chosen', (await testId('toggle-search').count()) === 0);

console.log('\n2. Profile on a ranked match');
await moeRow().getByTestId('view-profile').click();
await visible('profile-details');
const details = await testId('profile-details').innerText();
check('profile shows the occupation', /Bartender/i.test(details), details.replace(/\n/g, ' / ').slice(0, 90));
await page.screenshot({ path: `${SHOTS}1-match-profile.png`, fullPage: true });

console.log('\n3. Reject from the fit score page');
await moeRow().getByRole('button', { name: 'Apply' }).click();
await visible('fit-result', AI_TIMEOUT);
check('reject is offered on the fit score page', await testId('nav-reject').isVisible());
await testId('nav-reject').click();
await visible('matches-list');
check('reject returns to the requisition', await testId('page-applications').isVisible());
check('the candidate can be applied again', await moeRow().getByRole('button', { name: 'Apply' }).isEnabled());

console.log('\n4. Fill an open requisition');
await testId('restart').click();
await visible('open-requisitions');
check('the new requisition is listed as open', (await openRow(FIRST).count()) === 1);
check(
  'a hidden list stays hidden after visiting a requisition',
  (await testId('closed-requisition-row').count()) === 0 &&
    (await testId('toggle-closed-requisitions').innerText()) === 'Show',
);
await testId('toggle-closed-requisitions').click();
await page.screenshot({ path: `${SHOTS}2-open-requisitions.png`, fullPage: false });
await openRow(FIRST).getByTestId('fill-requisition').click();
await visible('matches-list');
check('Fill opens that requisition', (await testId('requisition-title').innerText()) === FIRST);

console.log('\n4b. Leave an application half way, then resume it');
await moeRow().getByRole('button', { name: 'Apply' }).click();
await visible('fit-result', AI_TIMEOUT);
await testId('nav-forward').click();
await visible('interview-result', AI_TIMEOUT);
const assessment = await testId('interview-assessment').innerText();
await testId('restart').click();
await openRow(FIRST).getByTestId('fill-requisition').click();
await visible('applicants');
const waiting = testId('applicant-row').filter({ hasText: 'SOURCED' });
// The list from the last visit shows until the new one arrives.
await waiting.first().waitFor({ timeout: 15000 });
check('the application is listed with its stage', (await waiting.count()) === 1);
check(
  'its match row says Applied and cannot apply again',
  await moeRow().getByRole('button', { name: 'Applied' }).isDisabled(),
);
await page.screenshot({ path: `${SHOTS}2b-applicants.png`, fullPage: true });
let generations = 0;
const countGenerations = (r) => {
  if (r.method() === 'POST' && r.url().endsWith('/mock-interview')) generations += 1;
};
page.on('request', countGenerations);
await waiting.getByTestId('continue-application').click();
await visible('fit-result', AI_TIMEOUT);
check('Continue reopens the fit score from cache', (await testId('fit-origin').innerText()) === 'from cache');
await testId('nav-forward').click();
await visible('interview-result');
check(
  'with the stored interview, not a new one',
  (await testId('interview-assessment').innerText()) === assessment && generations === 0,
  `${generations} generation(s)`,
);
page.off('request', countGenerations);
await testId('nav-reject').click();
await testId('applicant-stage').filter({ hasText: 'SOURCED' }).waitFor({ state: 'detached', timeout: 15000 });
await moeRow().getByRole('button', { name: 'Apply', exact: true }).waitFor({ timeout: 15000 });
check('a rejected application has nothing to continue', (await testId('continue-application').count()) === 0);

console.log('\n5. Add from search to an open requisition, then reject from the interview page');
await testId('restart').click();
await visible('open-requisitions');
await addMoeFromSearch(FIRST);
await visible('fit-result', AI_TIMEOUT);
check('adding goes straight to the fit score', await testId('page-fit').isVisible());
await testId('nav-forward').click();
await visible('interview-result', AI_TIMEOUT);
check('reject is offered on the interview page', await testId('nav-reject').isVisible());
await testId('nav-reject').click();
await visible('matches-list');
check('reject returns to that requisition', (await testId('requisition-title').innerText()) === FIRST);

console.log('\n6. Add from search to a new requisition, then hire');
await testId('restart').click();
await testId('req-title').fill(SECOND);
await addMoeFromSearch('New requisition from the form');
await visible('fit-result', AI_TIMEOUT);
await testId('nav-forward').click();
await visible('interview-result', AI_TIMEOUT);
await testId('nav-forward').click();
await testId('offer-amount').fill('45000');
await testId('offer-submit').click();
await visible('offer-outcome', 60000);
check('the offer was accepted', /ACCEPTED/.test(await testId('offer-decision').innerText()));
await testId('nav-back').click();
check('no reject once hired', (await testId('nav-reject').count()) === 0);
await testId('restart').click();
await visible('open-requisitions');
check('a hired requisition leaves the open list', (await openRow(SECOND).count()) === 0);
await visible('closed-requisitions');
check('and is listed as closed', (await closedRow(SECOND).count()) === 1);
check(
  'with the name of who was hired',
  /Hired: Moe Szyslak/.test(await closedRow(SECOND).innerText()),
);
await page.screenshot({ path: `${SHOTS}3-closed-requisitions.png`, fullPage: true });

console.log('\n7. Delete');
await openRow(FIRST).getByTestId('delete-requisition').click();
await openRow(FIRST).waitFor({ state: 'detached', timeout: 15000 });
await page.reload({ waitUntil: 'domcontentloaded' });
await visible('open-requisitions');
check('a deleted requisition stays gone after a reload', (await openRow(FIRST).count()) === 0);
await visible('closed-requisitions');
check('a deleted requisition is not listed as closed', (await closedRow(FIRST).count()) === 0);

console.log('\n8. Browser-level health');
check('no unexpected console errors', consoleErrors.length === 0, consoleErrors.join(' | ') || 'clean');

await browser.close();
console.log(`\n${failures === 0 ? 'ALL CHECKS PASSED' : `${failures} CHECK(S) FAILED`}`);
console.log(`screenshots: ${SHOTS}\n`);
process.exit(failures === 0 ? 0 : 1);
