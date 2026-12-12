# tiny_notes (EXAMPLE - fictional, for testing the chain)

A single-page notes app. It stores notes in `localStorage` and works without a network connection after the first load.

## Constraints
The whole app is one HTML file and one script, `app.js`. There is no build step.

```js
const KEY = "tiny_notes_v1";
function save(notes) { localStorage.setItem(KEY, JSON.stringify(notes)); }
```

## Known limits
Notes are stored per browser and are not synced between devices. Export and import are not implemented.
Search may be slow with a very large number of notes; this has not been tested.

## Non-goals
Collaboration, accounts and rich text are out of scope.
