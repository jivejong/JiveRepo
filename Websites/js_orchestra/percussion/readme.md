# Virtual Hand Percussion

Six small instruments that will not roll under the sofa.

## Description

A mobile-first percussion stage with six synthesized instruments that you tap, swipe, or shake.

- **Voices:** tambourine, cowbell, clave, castanet, shaker/cabasa, and güiro.
- **Shaking:** **Enable Shake** plays the tambourine or shaker from your phone's motion sensor, including the permission prompt on iOS 13 and later.
- **Swiping:** long swipes turn the shaker into a cabasa pass. Dragging across the güiro ticks ridge by ridge, scaled to your speed.

## Quick start

1. Open `index.html` in a modern browser and click **Power On**.
2. Pick an instrument, or press `1` to `6`.
3. Tap the stage or press `Space` to strike. Swipe to shake or scrape.
4. On a compatible phone, click **Enable Shake** and grant motion access.

## Requirements

- A modern browser with Web Audio support.
- An internet connection. The page loads Tailwind CSS from a CDN.
- For shaking: a phone with motion sensors, with the page served over localhost or HTTPS.

## Usage

| Input | Function |
| --- | --- |
| Tap the stage or `Space` | Strike the active instrument (a quick scrape on the güiro) |
| Swipe the stage | Shake the tambourine or shaker, or scrape the 18-notch güiro |
| **Enable Shake** | Play the tambourine or shaker by moving the phone |
| `1` to `6` | Tambourine, cowbell, clave, castanet, shaker, güiro |
