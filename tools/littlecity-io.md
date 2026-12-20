---
title: littlecity.io
tagline: TypeScript browser city builder demonstrating age-preserving, frame-budgeted deferred mesh rebuilding (6 ms queue) for hitch-free world edits.
kind: library
category: worlds-terrain
platforms:
  - threejs
  - webgl
tags:
  - city-builder
  - mesh-streaming
  - frame-budget
  - typescript
  - threejs
  - deferred-remeshing
  - procedural-worlds
license: MIT
repo_url: https://github.com/yaoderek/littlecity.io
demo_url: ""
image_url: https://raw.githubusercontent.com/yaoderek/littlecity.io/main/docs/readme/welcome.jpg
install_cmd: git clone https://github.com/yaoderek/littlecity.io.git
author:
  github: yaoderek
  name: Derek Yao (yaoderek)
  url: https://github.com/yaoderek
agent_prompt: |
  Study `yaoderek/littlecity.io` before modifying files in the user's project.
  1. Read the repository README and verify the MIT license terms.
  2. Inspect the age-preserving frame-budgeted rebuild scheduler in `src/render/rebuild-budget.ts`:
     - `oldestFirst` (lines 6–16) — ordered union of prior waiting IDs + current dirty IDs intersected with the live dirty set
     - `buildWithin` (lines 22–48) — monotonic clock 6 ms rebuild loop guaranteeing at least one completion and returning the unbuilt suffix
  3. Ask the user how they want to integrate this deferred remeshing budget into their Three.js/WebGPU chunked city, voxel terrain, or tile editor, and confirm before editing files or adding packages.
  4. Preserve key streaming invariants: simulation always publishes the *complete* outstanding dirty set (not just single-tick deltas), first-occurrence ordering preserves deferral age even when dirty IDs reorder across frames, keep existing meshes visible until replacements finish (discarding stale async worker results via generation counters), and compare immutable cell/edge keys plus order-independent attachment anchor matrices before deferring cosmetic-only rebuilds.
  5. Verify with deterministic checks: given `waiting = [B, A]` and `dirty = [A, C, B, C]`, assert `oldestFirst` returns `[B, A, C]`; with synthetic build times `4, 3, 1 ms` under a `6 ms` budget, assert `B` and `A` complete while `[C]` remains waiting; remove `C` from dirty before the next tick and confirm zero builds; confirm a `0 ms` budget on a nonempty queue still completes one item.
verify_note: Reviewed yaoderek/littlecity.io src/render/rebuild-budget.ts oldest-first queue ordering and frame-budgeted remeshing loop.
capabilities:
  - procedural-cities
  - living-cities
  - level-design
  - urban-generation
search_terms:
  - procedural city generator
  - desert city buildings
  - urban street layout
  - city blocks
technology:
  - JavaScript
  - Three.js
  - WebGL
threejs_integration: adaptation
related:
  - wavefunctioncollapse
  - ai-town
  - rvo2
  - threejs-skills
---

> Open-source project by **[yaoderek](https://github.com/yaoderek)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

In interactive city builders, voxel editors, and procedural open worlds, dragging a road or painting zoning blocks across twenty tiles at once can trigger dozens of synchronous geometry rebuilds in a single frame—freezing the browser for 100+ ms right when camera responsiveness matters most.

**littlecity.io** isolates an elegantly tiny TypeScript solution: **age-preserving, time-budgeted deferred remeshing**. Instead of rebuilding every dirty structure immediately or letting newly touched tiles starve older pending ones, it maintains an oldest-first queue intersected against the simulation's live dirty set and services complete structure rebuilds within a tight per-frame millisecond allowance (6 ms baseline). For Directed Games builders working on procedural towns, terrain editors, or live-editable **Directed Workbench** scenes, this two-function pattern keeps 60–120 fps rock-solid under heavy player painting.

## Technical Architecture & Key Source Files

The entire scheduling core lives in under 50 lines inside `src/render/rebuild-budget.ts`:

- **Age-preserving dirty queue merge** ([`oldestFirst` in `rebuild-budget.ts`](https://github.com/yaoderek/littlecity.io/blob/dc6db1187aa241887afb423b1ba26b76fdf4d4b1/src/render/rebuild-budget.ts#L6-L16)): Builds a deduplicated, first-occurrence union of last frame's deferred `waiting` IDs followed by the current frame's `dirty` IDs, filtered to retain only IDs still present in the current `dirty` set. Even if the simulation reports dirty cells in an arbitrary hash-map order every tick, previously deferred buildings stay at the front of the line while deleted or reverted structures vanish automatically without wasting work.
- **Monotonic time-boxed rebuild loop** ([`buildWithin` in `rebuild-budget.ts`](https://github.com/yaoderek/littlecity.io/blob/dc6db1187aa241887afb423b1ba26b76fdf4d4b1/src/render/rebuild-budget.ts#L22-L48)): Starts a monotonic timer, always builds at least one complete structure (preventing total starvation even on slow hardware or tiny budgets), checks elapsed milliseconds against the `6 ms` cap after each unit, and returns the remaining unbuilt suffix as next frame's `waiting` list.

## Integration & Implementation Playbook

1. **Publish the full outstanding dirty set every frame:** A critical contract of `oldestFirst` is that your simulation must report *all* currently out-of-date structure IDs—including deferred ones not yet rebuilt—rather than a single-frame edit delta. Passing only this tick's fresh edits will silently drop unbuilt items from the prior frame's waiting queue.
2. **Coalesce neighbor invalidations before queuing:** When a player edits a block or road, mark the cell and its affected neighbors dirty inside the simulation first, then run `oldestFirst` and `buildWithin` once after edits settle and right before building the visible draw list.
3. **Snapshot topology & attachment anchors beside resident meshes:** Store an immutable snapshot of ordered cell/edge keys and named attachment matrices alongside each GPU mesh. Defer cosmetic updates only while topology and anchors match exactly (checking anchor names independently of key order); if an attachment anchor moves, rebuild dependent props together or explicitly hide obsolete props until ready.
4. **Swap GPU buffers atomically with generation guards:** Keep the previous mesh rendered until the rebuilt geometry finishes so no holes flash in the city. If offloading meshing to Web Workers, stamp every request with a per-structure generation number, discard stale worker responses if the building changed again mid-flight, and dispose old GPU buffers only after the last referencing draw completes.
5. **Split outlier structures before tightening the millisecond cap:** Because `buildWithin` completes an entire structure before re-checking the clock, a single giant megastructure can still overshoot a 6 ms budget; partition huge blocks into smaller sub-chunks rather than shrinking the timer.

## Performance Budget, Trade-offs & Verification

- **Queue & frame-time profile:** Maintaining the queue takes linear `O(|waiting| + |dirty|)` time and temporary set storage per frame. Frame overshoot is bounded by the single worst individual structure rebuild time—track `maxSingleBuildMs`, `maxQueueAgeFrames`, and `peakLiveBuffers` while continuously painting blocks and orbiting the camera.
- **Common pitfalls:** Feeding single-tick dirty deltas instead of the cumulative dirty set (silently dropping deferred meshes); single massive structures blowing past the 6 ms frame budget; starving distant tiles if you add camera-distance priority without an aging cap; and freeing WebGL/WebGPU buffers while still referenced by an in-flight render pass.
- **Verification checks:**
  - *Queue ordering & budget fixture:* Pass `waiting = [B, A]` and `dirty = [A, C, B, C]` → assert `oldestFirst` outputs `[B, A, C]`. Run `buildWithin` with synthetic durations `4, 3, 1 ms` and a `6 ms` budget → assert `B` and `A` build (stopping after `7 ms >= 6 ms`) and `[C]` returns as waiting.
  - *Deletion & zero-budget edge cases:* Delete `C` from the live dirty set before the next frame and assert zero builds execute; pass a `0 ms` budget to a nonempty queue and verify exactly one item still completes so the queue always makes forward progress.
  - *Stress test:* Rapidly repaint overlapping blocks while panning the camera and verify zero visual holes, zero stale floating props, and bounded worst-case rebuild latency.

## Source & Licensing

- **Repository:** [yaoderek/littlecity.io](https://github.com/yaoderek/littlecity.io)
- **License:** MIT — permissive for commercial and open-source browser/native world builders with attribution.
