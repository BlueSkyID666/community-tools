---
title: Papertrails
tagline: Lightweight bounded requestAnimationFrame loop that caps tab-stall delta spikes and prevents double-scheduling in JavaScript.
kind: library
category: cli-pipeline
tags:
  - game-loop
  - frame-timing
  - delta-clamp
  - requestanimationframe
  - javascript
  - browser-games
  - web-runtime
license: MIT
repo_url: https://github.com/xikhar/papertrails
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/xikhar/papertrails.git
author:
  github: xikhar
  name: xikhar
  url: https://github.com/xikhar
agent_prompt: |
  First read the README and MIT license in xikhar/papertrails.
  Inspect the minimal browser frame-loop controller in `src/core/loop.js` (`createLoop`, `stop`).
  Integrate or port this bounded `requestAnimationFrame` loop into the user's browser/Three.js/WebGPU game: guard against duplicate `start()` calls, reserve the next frame handle before invoking user callbacks (so `stop()` inside `update()` cancels cleanly), substitute `1/60 s` on initial start/restart, cap large stall deltas at `50 ms` (`0.05 s`), use an explicit `null` sentinel for absent previous timestamp (since `0` can be a valid monotonic timestamp), clamp negative deltas to `0`, reject non-finite deltas, and add a monotonic generation counter to ignore stale in-flight callbacks after stop/restart.
  Ask before replacing an existing fixed-timestep or engine-managed render loop.
  Verify with a fake-clock test delivering timestamps `100`, `116`, and `316` ms (expecting deltas `~0.016667`, `0.016`, `0.05` s, 3 renders, accumulated time `0.082667`), followed by `stop()` and restart 10 seconds later (expecting synthetic `1/60 s` delta on frame 4).
verify_note: Reviewed xikhar/papertrails src/core/loop.js bounded requestAnimationFrame loop and cancellation lifecycle.
---

> Open-source project by **[xikhar](https://github.com/xikhar)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Switch browser tabs for ten seconds in a naive `requestAnimationFrame` game and when you come back, `dt = 10.0` seconds teleports your player through walls, explodes spring dampers, and spawns a hundred queued enemies in a single frame. **Papertrails** distills the fix into a crisp, zero-dependency JavaScript **bounded frame loop** that clamps tab-stall spikes at `50 ms`, prevents accidental double-scheduling, and lets game code cleanly halt the loop from inside its own `update()` callback.

For browser-first Directed Games prototypes, WebGPU sandboxes, and lightweight interactive tools built in **Directed Workbench** or Three.js, this 30-line loop pattern eliminates an entire class of lifecycle and tab-switch bugs right from day one.

## Technical Architecture & Key Source Files

`src/core/loop.js` manages six tiny pieces of state—running flag, active `rAF` handle, previous monotonic timestamp, accumulated simulation seconds, and frame counter—with carefully ordered callback scheduling:

- **Idempotent Start & Delta-Capped Tick:** [`createLoop`](https://github.com/xikhar/papertrails/blob/5a284f71164ea3bd54ee788553e21f7f21a1b7b7/src/core/loop.js#L3-L19) ignores redundant `start()` calls when already active, schedules the successor `requestAnimationFrame` *before* running `update(dt)` and `render(dt)` so stopping mid-update cleanly cancels the queued handle, substitutes a synthetic `1000 / 60 ms` (`~0.016667 s`) on the very first tick after start or restart, and clamps subsequent elapsed seconds to `min(rawDt, 0.05)` (`1/20 s`)—passing the exact same bounded `dt` to both simulation and rendering.
- **Re-Entrant Safe Shutdown:** [`stop`](https://github.com/xikhar/papertrails/blob/5a284f71164ea3bd54ee788553e21f7f21a1b7b7/src/core/loop.js#L20-L32) cancels any pending animation frame handle, resets the timestamp baseline so a later restart resumes with a clean `1/60 s` first step without zeroing accumulated simulation time or frame counts, and safely handles being called from inside an active update callback.

## Integration & Implementation Playbook

1. **Order Per-Frame Systems Cleanly:** Inside each tick, sample edge-triggered input transitions once before `update(dt)`, advance gameplay/animation state with the clamped `dt`, and then call `render(dt)` on the freshly updated state.
2. **Harden Timestamp Edge Cases in Your Port:**
   - Use an explicit `null` sentinel (not `0`) to mark an uninitialized previous timestamp, because `performance.now()` or synthetic test clocks can start at `0`.
   - Clamp backward clock jumps to `0` and reject `NaN`/`Infinity` deltas before they reach simulation code.
   - Increment a generation counter on every `start()`/`stop()` so an already-dispatched callback from a previous lifecycle exits immediately without double-ticking.
3. **Separate Real-World Deadlines & Held Input:** Keep UI toast expirations, cooldowns tied to real time, or network heartbeats on an independent wall clock (`performance.now()` / `Date.now()`), and listen to `document.visibilitychange` to decide whether held movement keys should release automatically when the player tabs away.
4. **Add a Fixed-Step Accumulator When Physics Demands It:** Because a bounded variable-step loop discards excess stall time and varies `dt` across 60 Hz, 120 Hz, and 144 Hz monitors, wrap deterministic rigid-body physics or netcode inside a fixed-step accumulator (e.g., `1/60 s` steps with a max catch-up cap of 3–5 steps) fed by this bounded frame delta.

## Performance Budget, Trade-offs & Verification

- **Runtime Cost:** $O(1)$ constant memory and zero per-frame allocations—strictly one `update(dt)` and one `render(dt)` call per animation frame.
- **Trade-offs & Pitfalls:**
  - *Discarded time during stalls:* A 200 ms main-thread stall advances simulation by `50 ms` and permanently drops `150 ms`—safe for preventing tunneling, but gameplay slows down in real time if frame rate drops persistently below 20 FPS.
  - *High-refresh-rate drift:* Variable `dt` alone does not guarantee bitwise-identical physics across 60 Hz and 144 Hz displays; test jump arcs and damping curves on both refresh rates or move gameplay math to a fixed timestep.
- **Verification Checklist:**
  - *Fake-clock replay fixture:* Start the loop and feed timestamps `100`, `116`, and `316` ms → assert exact delivered deltas `~0.016667 s`, `0.016 s`, and `0.05 s`, `3` render calls, and accumulated simulation time `~0.082667 s`.
  - *Restart & re-entrancy checks:* Call `stop()` from inside `update()`, verify no subsequent callback fires, then restart 10 seconds later (`10316 ms`) and confirm frame 4 receives the synthetic `~0.016667 s` initial delta rather than `10 s` or `0.05 s`. Call `start()` twice rapidly and confirm only one `rAF` callback runs per frame.
  - *Manual browser check:* Hide the game tab for 10 seconds and switch back; verify zero giant movement leaps and smooth first-frame recovery across both 60 Hz and high-refresh displays.

## Source & Licensing

- **Repository:** [https://github.com/xikhar/papertrails](https://github.com/xikhar/papertrails)
- **License:** MIT
