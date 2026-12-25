# ELIZA // Through the Eras

The same patient listener since 1966, now with four wardrobes.

## Description

A browser chatbot based on Joseph Weizenbaum's 1966 `DOCTOR` script. You talk to it in one of four eras, and an **Under the Hood** panel shows how each reply was chosen. It runs entirely in the page, with no language model and no server-side code.

| Era | Persona | Visual theme |
| :--- | :--- | :--- |
| 1966 // Boomer | Stoic MIT mainframe analyst | Green phosphor CRT |
| 1994 // Gen X | Deadpan latchkey slacker | Windows 95 |
| 2014 // Millennial | Burnout-aware therapy-speak | Soft pastel cards |
| 2026 // Gen Z | Terminally online lore-hunter | Dark mode with neon lime |

## Design/Architecture

```text
index.html / styles.css  <->  app.js  ->  engine.js  <-  eras.js
     the page                 events      ElizaEngine    rules as data
```

- **Engine without a DOM:** `engine.js` holds the conversation state and returns a reply with a trace.
- **Rules as data:** `eras.js` holds the synonyms, ranked rules, and fallbacks for each era.
- **Ranking across clauses:** input is split on punctuation and words such as `but`, and the highest-weighted rule anywhere in it wins.
- **Memory:** the engine tracks recurring themes and names, and brings them up later.
- **Trace:** every reply records the strategy used, the rule weight, the captured words, and the memory queue depth.

## Quick start

The app uses ES modules, so serve it over HTTP. From this folder:

```sh
python -m http.server 8000
```

Open `http://localhost:8000`.

## Requirements

- A modern browser.
- A static web server, such as Python 3.

## Usage

Pick an era, type a message, and press send. Switching era changes both the rules and the look.

### Add a persona

1. Export a new object from `eras.js` with `id`, `name`, `greeting`, `synonyms`, `reflections`, `rules`, `fallbacks`, and optionally `memory`.
2. Add a matching `<option>` in `index.html`.
3. Add a `[data-era="your-id"]` block to `styles.css`.

## Layout

- `index.html`: chat window and inspector
- `styles.css`: era themes
- `eras.js`: rules and synonyms
- `engine.js`: the chatbot engine
- `app.js`: page wiring
- `docs/`: [specification](docs/SPEC.md) and [engineering log](docs/engineering_log.md)

## Skills and Technologies Demonstrated

- Separating engine, data, and view in vanilla JavaScript
- Pattern matching, pronoun reflection, and session memory
- Theming with CSS custom properties

## Notes

The files total about 110 KB, within the 200 KB budget in the specification. Multi-word keys in a synonym table do not match, because input is normalized one word at a time.

## Attribution

Based on Joseph Weizenbaum's ELIZA. Code is under the [MIT License](./license).
