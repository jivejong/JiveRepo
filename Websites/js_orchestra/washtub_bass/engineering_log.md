## Entry 1: Virtual Washtub Bass (`index.html`)

### Objective

Round out the JS Orchestra with a single-string **Virtual Washtub Bass** (gutbucket) featuring a 2-octave pitch slider, Fretless/Fretted modes, and four distinct bass tones (**Upright**, **Electric**, **Slap**, **Synth Bass**).

### Iterative Refinements & Tuning

1. **Speaker-Friendly Range Shift:** Transposed the 2-octave range up from `E1–E3` (`41.2 Hz`) to **`E2–E4` (`82.4–329.6 Hz`)** so fundamental notes project cleanly through laptop and desktop speakers.
2. **De-Synthifying Electric & Slap:** Replaced raw sawtooth/square waves on **Electric** and **Slap** with warm **triangle + sine** blends, reduced WaveShaper drive, and added a procedural **thumb-knock sine transient** (`240 Hz → 75 Hz`) and tight **fret-clack noise burst** (`2800 Hz`, `30 ms`) to **Slap**.
3. **Separating Electric from Upright:** Added a dedicated peaking `BiquadFilterNode` (`midFilter`) into the signal chain, tuned to **`400 Hz` (`+7.5 dB`, `Q = 1.6`)** exclusively on the **Electric** preset to give it articulate midrange growl distinct from the **Upright**.

### Verification Status

- **Virtual Washtub Bass:** Complete, single-file, zero-dependency, verified clean dual-oscillator glide, fretless/fretted toggling, and interactive canvas physics.
