# GhostedIn: The Flattery Rejection Generator

Closure, on your schedule, from a company that does not exist.

## Description

A single-page app that writes you a lavishly flattering rejection letter, for when the real recruiter never writes at all.

## Design/Architecture

One `index.html` holds the styles, letter text, and rendering code. There is no backend or API key. Sound uses the Web Audio API, and three libraries load from CDNs.

## Quick start

Open `index.html` in a modern browser.

## Requirements

- A modern browser.
- An internet connection. Tailwind CSS, html2canvas, canvas-confetti, and Google Fonts load from CDNs.

## Usage

Generate a letter in one of five styles:

| Style | The problem with hiring you |
| :--- | :--- |
| Terror and Awe | The VP of Operations is trembling |
| Cosmic and Spiritual | Jira sprints cannot contain your aura |
| Financial Ruin | You would bankrupt the cap table |
| Boardroom Coup | You would control the board by day 45 |
| Tears and Mourning | Archiving your CV required bagpipes |

The letter arrives on parchment with an OVERQUALIFIED stamp, a sound, and confetti. You can copy the text or export a high-resolution PNG.

To publish, copy this folder to any static host.

## Layout

- `index.html`: the whole app

## Skills and Technologies Demonstrated

- A static single-page app with no backend
- Image export with html2canvas and clipboard copy
- Sound with the Web Audio API

## Attribution

Uses Tailwind CSS, html2canvas, and canvas-confetti. Code is under the [MIT License](./license).
