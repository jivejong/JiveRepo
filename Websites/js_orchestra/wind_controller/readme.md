# Mighty Wind

The only instrument here that asks you to blow at your computer.

## Description

A Web Audio wind synthesizer that uses your microphone as a breath controller, with a chromatic or microtonal pitch ribbon and a touch layout for phones (v1.1).

- **Microphone processing:** the input is split into a breath level path (200 Hz high-pass) and a voice path (80 Hz high-pass).
- **Four voices:** Bamboo Flute, Jazz Tenor Sax, Brass Trumpet, and Ocarina.
- **Pitch glide:** Chromatic snaps in steps (8 ms), Microtonal slides continuously (45 ms). The ribbon covers -12 to +12 semitones.
- **Talk box:** a hidden 12-band vocoder unlocks when you say "once upon a time, long ago" in a browser with speech recognition, such as Chromium.

## Quick start

1. Open `index.html` in a modern browser and click **Power On / Arm Mic**.
2. Allow microphone access and blow to play. Without a microphone, hold `Space`, use **Hold to Blow**, or press a note key.
3. Play notes with `A S D F J K L ;` or the on-screen keys.
4. Slide the ribbon to bend notes.

## Requirements

- A modern browser with Web Audio support.
- Optional: a microphone, on localhost or HTTPS. Headphones help keep the synth out of it.

## Usage

| Input | Function |
| --- | --- |
| Mic breath, `Space`, or **Hold to Blow** | Open the volume and filter |
| `A` `S` `D` `F` `J` `K` `L` `;` or touch keys | Upper-octave scale notes |
| `Z` `X` `C` `V` `B` `N` `M` `,` | Lower-octave scale notes |
| Pitch ribbon | Bend -12 to +12 semitones |
| `P` | Switch between chromatic and microtonal glide |
| `Shift` or **+1 Oct** | Up one octave |
| `Escape` | Mute everything |

## Notes

In browsers that support speech recognition, arming the microphone also starts it, to listen for the talk box phrase. Some browsers send that audio to their vendor's servers for processing.
