---
title: "FableFlight"
tagline: "Rust fixed-timestep flight simulation loop with 180 Hz substeps, bounded catch-up debt, and replay-safe control cadence."
kind: library
category: gameplay-physics
tags:
  - flight-physics
  - fixed-timestep
  - rust
  - replay
  - simulation
  - determinism
  - game-loop
license: "MIT"
repo_url: "https://github.com/FableFlightTeam/FableFlight"
demo_url: ""
image_url: ""
install_cmd: "git clone https://github.com/FableFlightTeam/FableFlight.git"
author:
  github: "FableFlightTeam"
  name: "FableFlightTeam"
  url: "https://github.com/FableFlightTeam"
agent_prompt: |
  Before integrating or porting the fixed-step flight loop from `FableFlightTeam/FableFlight`, read the upstream `README.md` and `LICENSE` (MIT).

  Inspect these key source ranges:
  - `src/game/frame.rs#L335-L348` (`replay_step`)
  - `src/game/frame.rs#L362-L392` (`max_substeps`)

  Then integrate or port the decoupled fixed-step simulation and replay architecture into the target game repo (Rust, TypeScript/Three.js, C#, etc.):
  1. Ask the user before modifying existing game-loop, input, or physics files.
  2. Use a double-precision time debt accumulator with fixed `1/180 s` physics ticks, bounded catch-up (`45 * playbackRate` ticks max per render frame), and `1/60 s` controller decision cadence (every 3rd tick) with discrete edge inputs consumed on their first tick only.
  3. Keep replay pose ownership completely isolated from the live integrator, clearing interpolation history on handoffs, pauses, restarts, and teleports.
  4. Interpolate rendered aircraft pose (linear position + shortest-arc quaternion slerp) using `alpha = debt / h` after all scheduled substeps finish.
  5. Add automated tests replaying an identical 1-second command trace at 30 Hz, 60 Hz, and 120 Hz presentation rates (plus a 500 ms pause stall) to verify identical tick count, position, and orientation.
verify_note: "Reviewed FableFlightTeam/FableFlight frame loop replay_step and max_substeps implementation at commit 9f4b559."
---

> Open-source project by **[FableFlightTeam](https://github.com/FableFlightTeam)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Aerodynamic forces, control-surface damping, and angular moments blow up quickly when integrated directly against fluctuating display frame deltas—and even subtle timing drift breaks ghost replays and AI flight trainers. **FableFlight** provides a crisp, minimal Rust reference for decoupling high-frequency aircraft physics (`180 Hz`) from arbitrary monitor refresh rates while maintaining deterministic `60 Hz` autopilot/trainer control intervals and clean replay playback.

For Directed Games engineers building flight sims, drone controllers, or high-speed vehicle physics in Rust, WASM, or browser Three.js engines, FableFlight's accumulator pattern demonstrates how to prevent spiral-of-death frame stalls, handle fast-forward playback rates (`1x`–`4x+`), and keep rendered motion buttery smooth across 30, 60, and 120+ Hz displays.

## Technical Architecture & Key Source Files

FableFlight cleanly isolates live physical integration from recorded replay playback inside its per-frame orchestration routine.

- **Exclusive replay pose ownership**: [`src/game/frame.rs#L335-L348`](https://github.com/FableFlightTeam/FableFlight/blob/9f4b559d958e424503527ac725749a83d8c00e62/src/game/frame.rs#L335-L348) (`replay_step`) bypasses the live physics integrator entirely whenever replay mode is active, writing aircraft poses directly from recorded playback state so live aerodynamic forces never fight or drift against replayed trajectories.
- **Rate-scaled fixed-step accumulator & substep ceiling**: [`src/game/frame.rs#L362-L392`](https://github.com/FableFlightTeam/FableFlight/blob/9f4b559d958e424503527ac725749a83d8c00e62/src/game/frame.rs#L362-L392) (`max_substeps`) gates live simulation on menu, crash, and replay states, scales wall time by the integer playback speed multiplier, and steps physics at an exact fixed increment of `h = 1 / 180 s` up to a hard per-frame catch-up cap of `45 * playbackRate` substeps. Trainer or accelerated controllers evaluate commands on a `1 / 60 s` cadence (every third physics tick) and hold those analogue outputs steady across intermediate substeps.

## Integration & Implementation Playbook

Core state contracts to preserve when porting this loop to Rust, TypeScript, or C++:

- **Double-precision clock separation**: Maintain `debt` in `f64` seconds alongside an integer `physicsTick` counter, separate wall-clock delta from playback-rate-scaled simulation delta, and keep `previousPose` and `currentPose` strictly distinct.
- **Single-writer pose discipline**: During live play, only the fixed-step integrator may write physical position, attitude, and velocity. When switching into replay mode, pausing, restarting, or teleporting, clear accumulated debt and reset both pose snapshots to avoid interpolation streaks.
- **Persistent controller phase**: While the upstream excerpt initializes its controller timer inside the frame scope, carrying the tick-modulo phase (`physicsTick % 3 == 0`) across frames guarantees exact refresh-rate-independent decision timing for replays and RL/AI trainers.

Implementation steps:

1. **Accumulate and clamp simulation debt**: At each frame boundary with integer playback rate `r >= 1`, add `r * wallDelta` to `debt` once. Clamp `debt` to `45 * r * h` before entering the physics loop and log any discarded overflow seconds for telemetry.
2. **Step physics at fixed `h = 1/180 s`**: While `debt >= h` and the per-frame substep budget remains, shift `previousPose = currentPose`, sample buffered analogue controls or invoke the AI/trainer controller when `physicsTick % 3 == 0`, consume one-shot discrete button edges only on their first tick, advance aircraft aerodynamics and environment state, and record controls keyed by `physicsTick`.
3. **Interpolate for presentation**: Once the substep loop finishes, compute `alpha = debt / h` in `[0, 1)`, linearly interpolate position between `previousPose` and `currentPose`, and apply shortest-arc quaternion slerp for aircraft orientation before handing transforms to the renderer.
4. **Reset cleanly on discontinuities**: Zero `debt` and sync `previousPose = currentPose` on pause resume, crash reset, respawn, or teleport; drop history buffers whenever handing control to `replay_step`.

## Performance Budget, Trade-offs & Verification

- **Worst-case frame cost**: At `1x` speed, the 45-substep ceiling caps catch-up at `250 ms` of simulated flight per frame. At `4x` fast-forward, the ceiling climbs to `180` aerodynamic evaluations per frame, which can saturate CPU time even when GPU rendering is trivial. Track `debt`, discarded catch-up seconds, controller invocations, and total physics milliseconds per frame; when sustained overload hits, automatically throttle playback acceleration `r` instead of widening `h`.
- **Trade-offs & failure modes**:
  - *Wall-clock accuracy vs. responsiveness*: Capping catch-up protects frame interactivity after OS stalls or browser tab switches, intentionally trading exact wall-clock sync for bounded latency.
  - *Replay divergence*: Sampling raw OS input asynchronously inside render frames—or failing to record exact tick-indexed controller updates—introduces subtle attitude drift between 60 Hz and 120 Hz sessions.
- **Verification checks**:
  - *Substep & stall budget fixture*: At `60 Hz` rendering (`1/60 s` per frame), verify `1x` consumes exactly `3` physics ticks and `4x` consumes `12`. From zero debt, inject a `500 ms` frame stall at `1x` and assert exactly `45` ticks execute while `250 ms` of excess debt is discarded.
  - *Multi-refresh determinism test*: Replay an identical 1-second flight control trace sliced into 30 Hz, 60 Hz, and 120 Hz render frames (including an injected mid-flight pause), and confirm matching `physicsTick`, position, and quaternion attitude at every shared tick boundary.

## Source & Licensing

- **Repository**: [https://github.com/FableFlightTeam/FableFlight](https://github.com/FableFlightTeam/FableFlight)
- **License**: `MIT` — permissive open-source license suitable for indie and commercial integration with attribution.
