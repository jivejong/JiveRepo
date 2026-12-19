## Entry 1: Virtual Jaw Harp (`index.html`)

### Objective

Add a simple, expressive, and playful breath-driven formant reed instrument to the JS Orchestra using Web Audio synthesis and zero external samples.

### Implementation Highlights

1. **Metallic Reed Engine:** Combined a `sawtooth` fundamental, `square` harmonic layer, and `3.01x` `triangle` metallic ring with a quick `1.08x → 1.0x` pitch snap on attack for an authentic _twang_.
2. **Oral Cavity Formant Filter:** Routed the reed through a high-Q (`Q = 8.5`) bandpass resonator (`220 Hz – 2800 Hz`) with five vowel presets (`OOO`, `OHH`, `AHH`, `EEE`, `YEE`), continuous slider, and horizontal canvas drag control.
3. **Zero-Feedback Breath & Auto-Twang:** Reused the `200 Hz` high-pass RMS breath sensor pattern (never routed to speakers) to sustain and boost the reed, paired with a hands-free **Auto-Twang** rhythm toggle (`340 ms`).
4. **Interactive Brass Canvas:** Built a DPR-aware canvas rendering the brass teardrop frame, vibrating steel tongue physics, and live formant indicator bar.

### Verification Status

- **Virtual Jaw Harp:** Complete, single-file, responsive across desktop and mobile, with working mic breath, Auto-Twang, vowel presets, and `C2–Bb2` tuning.
