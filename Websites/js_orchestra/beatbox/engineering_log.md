## Entry 1: BEATBOX LAB — Voice-to-Drum Synthesizer (`index.html`)

### Objective

Mutate the zero-feedback microphone capture architecture from **MIGHTY WIND** into a real-time 3-band beatbox-to-drum-machine classifier, TR-808/909 synthesizer, and 4×16 step sequencer with live `ARM REC` quantization.

### Tuning & Acoustic Troubleshooting Log

1. **Kick Double-Triggering Up Close:**
   - _Symptom:_ Blowing/beatboxing close to the mic caused rapid double kicks due to proximity-effect bass bloom and slow plosive tail-off.
   - _Fix:_ Raised default `threshKick` to `0.34`, extended Kick cooldown to `160 ms`, and added a **62% drop-back re-arm gate** (`kickArmed`) so the low-band energy must decay before another kick can fire.
2. **Closed vs. Open Hi-Hat Expressiveness:**
   - _Symptom:_ A single hi-hat voice lacked dynamic feel between short clicks and sustained sibilants.
   - _Fix:_ Added a sustain-duration tracker (`hatOpenAfterMs = 68 ms`) to distinguish short **Closed Hat** hits from sustained **Open Hat** hisses across a 4×16 sequencer grid.
3. **Snare Bleed Into Hi-Hat:**
   - _Symptom:_ Broadband snare transients spilled into the high band and falsely triggered hi-hats, especially when hi-hat preamp gain was set to `2.8x`.
   - _Fix:_ Raised Hi-Hat high-pass cutoff from `4800 Hz` → **`6200 Hz`**, lowered `hatInputGain` (`2.8x` → `1.9x` → **`1.4x`**), raised `threshHat` (`0.08` → `0.13` → **`0.19`**), lowered `threshSnare` (`0.20` → **`0.13`**), tightened the **Spectral Ratio Gate** (`rawHat > rawSnare * 1.15`), and extended the **Snare-to-Hat blanking window** to **`120 ms`**.
4. **Refined Vocal Mapping:**
   - Locked in a cleaner acoustic separation: **`"boots"`** = Kick, percussive **`"kuh"` / `"t"`** = Snare, short **`"chh"`** = Closed Hat, held **`"chhhh"`** = Open Hat.

### Verification Status

- **BEATBOX LAB:** Complete, single-file, zero-dependency, verified clean JS syntax and DOM bindings (`threshKick`/`valKick`, `threshSnare`/`valSnare`, `threshHat`/`valHat`), playable via live microphone, manual pads, keyboard, and 4×16 step sequencer.
