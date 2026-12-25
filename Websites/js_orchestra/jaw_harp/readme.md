# Virtual Jaw Harp

The one instrument here that already sounded like a synthesizer.

## Description

A single-page Web Audio mouth harp (vargan): a droning metal reed fed through a filter that stands in for your mouth, for the classic boing-wau-wee-wau.

- **Reed:** sawtooth and square oscillators plus a triangle ring at 3.01 times the pitch, with a bend on each pluck.
- **Mouth shape:** a resonant band-pass filter (Q 8.5, 220–2800 Hz) set by five vowel presets (`OOO`, `OHH`, `AHH`, `EEE`, `YEE`), a slider, or dragging.
- **Breath:** the microphone, high-passed at 200 Hz, sustains the reed. **Auto-Twang** plucks a rhythm so you can shape vowels hands-free.
- **Keys:** `C2`, `D2`, `E2`, `F2`, `G2`, `A2`, and `Bb2`.

## Quick start

1. Open `index.html` in a modern browser and click **Power On / Arm Mic**.
2. Allow microphone access to sustain the reed with your breath. If you skip it, use **Hold to Blow**.
3. Tap the reed or press `Space` to twang, then drag sideways or pick a vowel to shape the sound.

## Requirements

- A modern browser with Web Audio support.
- An internet connection. The page loads Tailwind CSS from a CDN.
- Optional: a microphone, on localhost or HTTPS.

## Usage

| Input | Function |
| --- | --- |
| Tap or swipe the reed, or `Space` | Twang |
| Drag sideways, the formant slider, or vowel buttons | Change the mouth shape (`OOO` to `YEE`) |
| Mic breath or **Hold to Blow** | Sustain and boost the reed |
| **Auto-Twang** | Toggle rhythmic plucking |
