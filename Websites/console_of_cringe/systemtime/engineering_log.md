<!-- ... existing code ... -->
## L-003 Fix infinite cascade audio loop when a falling layer hits another layer

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Positioned the landing upper layer 16px above the triggered stationary layer (`layer.y = other.y - 16`) instead of setting both to identical `y` coordinates during chain drops.
Why: Placing both layers at the exact same `y` caused the newly falling lower layer to immediately re-collide with the upper layer on the next frame in an infinite audio loop.
Basis: ACTUAL
Evidence: R-003; systemtime-stack-builder.html updateLayers() chain-drop collision handler; user bug report dated 2026-12-15.
Traces: R-003
Status: superseded by L-004

## L-004 Seat upper cascade layer directly onto floor platform and offset triggered lower layer

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Set `layer.y = other.y` when an upper layer lands on a stationary layer and offset the newly falling lower layer downward (`other.y += 14`) after `triggerLayerDrop(other)`.
Why: Seating the upper layer 16px above the floor put it outside `checkPlayerLayerSteps()`'s 8px floor tolerance so Chef Architect could not walk across it.
Basis: ACTUAL
Evidence: R-003; systemtime-stack-builder.html updateLayers() and checkPlayerLayerSteps(); user bug report dated 2026-12-15.
Traces: R-003
Status: active