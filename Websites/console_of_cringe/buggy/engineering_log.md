<!-- ... existing code ... -->
## L-003 Fix trampoline shaft entry and floor-exit cooldown so Buggy drops and bounces cleanly

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Widened findShaftAt() capture bounds to halfW + 2 and added a 0.24s shaftExitCooldown upon entering a shaft before Left/Right input can step Buggy back onto a floor.
Why: Holding Left or Right across a floor gap previously triggered the floor-exit check on the very next frame, causing Buggy to walk across shafts without dropping onto the trampolines.
Basis: ACTUAL
Evidence: R-002; buggy-bug-finder.html findShaftAt() and updatePlaying() shaft entry/exit logic; user bug report dated 2026-12-15.
Traces: R-002
Status: active

## L-004 Increase trampoline launch velocity to -730 px/s so Buggy reaches the top floor

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Increased trampoline launch velocity from -660 to -730 px/s and widened the shaft floor-exit vertical capture window from 18px to 24px.
Why: Under 680 px/s^2 gravity, a -660 px/s launch peaked at y=135.7, stopping 19.7px short of the top penthouse floor at FLOOR_Y[0] = 116.
Basis: ACTUAL
Evidence: R-002, DC-01; buggy-bug-finder.html updatePlaying() trampoline bounce velocity (-730) and floor-exit threshold (<= 24); user bug report dated 2026-12-15.
Traces: R-002, DC-01
Status: active