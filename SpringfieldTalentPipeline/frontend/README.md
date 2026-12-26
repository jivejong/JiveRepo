# Frontend

The part of the Springfield Talent Pipeline you can click. It takes a cartoon character from
applicant to hire without a single meeting.

## Description

A Vite and React front end for the [Springfield Talent Pipeline API](../README.md). Four
pages walk the whole recruiting story, with Back, forward and New requisition buttons on
each:

1. **Requisition and applications:** open a requisition, rank the candidate pool against it
   and apply someone. The **Applicants** list shows who has applied and at what stage, and
   **Continue** picks up an unfinished application with its stored interview.
2. **Fit score:** **Generate interview** starts the mock interview and moves on, or you can
   **Reject and return to requisition**.
3. **Mock interview:** **Go to decision**, or reject and return.
4. **Decision:** **Extend offer** or **Reject**.

Before you choose a requisition, the first page is the opening page: the requisition form,
candidate search, the open requisitions (**Fill** opens one's ranked matches, **Delete**
cancels it and keeps its history) and the closed ones with who was hired. Each list has its
own **Hide** and **Show** button. Ranked matches and search results have a **View profile**
link, and a search profile can add the candidate to an open or new requisition, going
straight to the fit score.

## Design/Architecture

There is no router. The page is plain state in `App.jsx`, and inactive pages stay mounted but
hidden, so going back keeps the fit score, interview and stage without a second Gemini call.

- **The proxy is the CORS answer.** `vite.config.js` forwards `/api` to `localhost:8081`, so
  the browser only makes same-origin requests. Keep new calls on relative `/api/...` paths.
- **Four render states:** loading, error, empty and results. A no-match search returns `200`
  with `[]`, so it is empty, not an error.
- **An empty query returns all 1,182 candidates (~293KB).** The list renders at most
  `RENDER_LIMIT` (50) rows and reports the true total. Give any other large list the same
  treatment.
- **Requests are abortable**, so a fast retype does not race. `AbortError` is swallowed on
  purpose: in dev, React StrictMode runs effects twice and produces one `ERR_ABORTED` per
  mount.

## Quick start

Start the API on port 8081 first, then:

```bash
npm install
npm run dev          # http://localhost:5173 or http://127.0.0.1:5173
```

## Requirements

- Node `^20.19 || >=22.12` (Vite 8)
- The [API](../README.md#quick-start) running on port 8081
- For the tests, Chromium via Playwright: run `npx playwright install chromium` once

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `VITE_API_TARGET` | `http://localhost:8081` | where `/api` is proxied |

## Tests

A successful `vite build` proves nothing about whether the app renders or reaches the API, so
these scripts drive a real Chromium and assert against the live page and network calls.

```bash
npm run verify             # candidate search
npm run verify:error       # error paths: connection refused, 500 and recovery
npm run verify:flow        # the full paged flow, live Gemini calls
npm run verify:offer       # offers: accepted, declined and fallback, live Gemini calls
npm run verify:recruiting  # opening page, lists, profiles, resume and reject, live Gemini calls
```

| Script | Covers |
|---|---|
| `verify.mjs` | Search: the 50-row cap, a real query, a no-match query, recovery and browser health. Saves screenshots to `screenshots/` |
| `verify-error.mjs` | Connection refused and a 500, faked in the browser rather than by stopping Postgres |
| `verify-stage-b.mjs` | Requisition to offer against the live backend, Back and forward without a second Gemini call, a late interview reply after New requisition, and reject from the decision page |
| `verify-offer.mjs` | The offer outcomes |
| `verify-recruiting.mjs` | Opening page lists, profiles, adding from search, reject from the fit score and interview pages, resume, Fill, Delete and the closed list. It cancels the requisitions it leaves open |

## Layout

```
src/
  App.jsx        page state and flow
  components/    one file per panel
  lib/api.js     API client
scripts/         Playwright checks
images/          title image
```

## Notes

Things learned the hard way:

- **`toStage` must be the upper-case enum constant.** `"HIRED"`, not `"Hired"`: the
  title-case form is rejected with a 400 before the state machine runs.
- **Hiring is not one call.** `HIRED` is reachable only from `OFFER`, so **Extend offer**
  walks the application through `SCREENING`, `INTERVIEWING` and `OFFER`, then submits the
  salary.
- **Match rows key on `candidateId`, not `id`.** `MatchResponse` and `CandidateResponse` are
  different shapes.
- **Wait on committed renders.** A `waitForSelector` can match the _previous_ render's list.
  Wait for the API response, then for the loading indicator to detach.
- **Chromium logs any non-2xx fetch as a console error.** `verify-stage-b.mjs` fails on any
  console error, a 409 included.
- **Auto-triggered POSTs need a ref guard, not just an AbortController.** Aborting does not
  stop a request the server already has, so StrictMode's double effect can write twice.
  `FitScore` keeps a `requestedFor` ref and clears it on failure so a retry still works.
- **Assert on requests made, not only on what rendered.** The double-fire bug still showed a
  correct score. `verify-stage-b.mjs` asserts exactly one POST to `/ai-profile`.
