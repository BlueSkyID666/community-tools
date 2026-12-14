---
title: Castle Valley
tagline: Deterministic TypeScript scene-capture harness with manual simulation clock stepping and pose snapshots for visual regression testing in browser 3D games.
kind: tool
category: cli-pipeline
tags:
  - visual-testing
  - scene-capture
  - deterministic
  - threejs
  - typescript
  - regression-testing
  - screenshot
license: ""
repo_url: https://github.com/remorses/castle-valley
demo_url: https://omw-game.kimaki.dev
image_url: ""
install_cmd: git clone https://github.com/remorses/castle-valley.git
author:
  github: remorses
  name: remorses
  url: https://github.com/remorses
verify_note: Reviewed remorses/castle-valley manual-clock gating, zero-delta still capture, and fixed-step tick capture hooks.
agent_prompt: |
  You are helping a game developer adopt the deterministic scene-capture pattern from remorses/castle-valley (https://github.com/remorses/castle-valley) for visual regression testing or automated screenshot pipelines in a Three.js / WebGPU browser game.
  1. Read the repository README and check the upstream repository for license terms before reusing code verbatim; offer to implement a clean-room manual-clock capture harness tailored to the user's game loop.
  2. Inspect src/main.ts (specifically advance and manual around lines 475-535) to see how manual clock gating, zero-delta pose stills, and explicit tick-advance captures share the real game update/render loop.
  3. Ask the user about their engine loop (requestAnimationFrame, Three.js/WebGPU, post-processing temporal effects) and whether they will drive captures from Playwright/headless browser CI or a dev console.
  4. Ask before adding dependencies or modifying existing game-loop files.
  5. Preserve key contracts: centralize scene time under one authoritative clock, activate manual mode before automatic frames run, route animated shaders/materials through that clock (never wall-clock Date.now/performance.now), distinguish zero-delta stills from fixed-step ticks, warm up temporal effects deterministically for N ticks, and tag every captured frame with tick index, simulation time, pose hash, and scene revision.
  6. Verify by starting at t = 3.0 s under manual mode, waiting 2 real seconds and confirming two stills stay at t = 3.0 s, advancing 60 ticks at 1/60 s to reach t = 4.0 s, and comparing pose hashes before pixel diffs across two post-reset captures.
---

> Open-source project by **[remorses](https://github.com/remorses)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Visual regression testing in 3D browser games falls apart when every screenshot lands on a different animation phase, camera bob, or wall-clock shader offset. **Castle Valley** demonstrates a pragmatic, lightweight **deterministic scene-capture architecture** in TypeScript that lets a test harness or AI coding agent freeze the game's real-time loop, inject an exact player/camera pose, step the authentic gameplay simulation forward by exact fixed ticks, and read back comparable frames on demand.

For Directed Games teams iterating on lighting, shaders, or level layouts (especially when pairing automated Playwright verification with **Directed Lighting**, **Directed Ocean**, or **Directed Desert** scenes), this manual-clock capture pattern turns subjective "looks fine on my monitor" checks into repeatable, frame-accurate before/after diffs.

## Technical Architecture & Key Source Files

The capture control hooks live inside the main loop in `src/main.ts`, separating live animation scheduling from deterministic stepping without duplicating update or rendering logic.

- **Explicit simulation advance** ([main.ts#L475-L494](https://github.com/remorses/castle-valley/blob/186d90fd5d37b76c3700c65158c07932ad1770be/src/main.ts#L475-L494)): Routes fixed-delta progression (`advance`) through the exact same simulation, dependent-actor, and render pipeline used during interactive play, ensuring automated captures never drift into a divergent "test-only" render path.
- **Manual clock mode, stills vs. ticks** ([main.ts#L495-L535](https://github.com/remorses/castle-valley/blob/186d90fd5d37b76c3700c65158c07932ad1770be/src/main.ts#L495-L535)): Initializes the debugging clock at `3.0 s` and exposes a `manual` gate that suspends automatic time advancement while the browser's `requestAnimationFrame` callback keeps refreshing its internal wall-clock timestamp cleanly. Exposes two distinct capture primitives:
  - *Still capture*: Merges a partial pose override into the player (inheriting unspecified fields), updates dependent actors/hands with `dt = 0`, renders at the stored simulation timestamp, and reads back the canvas without advancing simulation time.
  - *Tick capture*: Adds the requested `dt` to the authoritative clock, executes the full simulation and render path, and reads back the resulting canvas.

## Integration & Implementation Playbook

1. **Consolidate every animated system onto one authoritative clock**: Pass a single simulation time scalar (in seconds) into character animations, physics, particle systems, and Three.js/WebGPU shader uniforms (`uTime`). Audit for stray `performance.now()` or `Date.now()` calls inside material updates or idle animations.
2. **Initialize manual mode cleanly before rendering**: Wait for all textures, GLB meshes, and shaders to finish loading, switch to manual mode before automatic ticks fire, restore a complete known snapshot (player transform, PRNG seed, camera projection, exposure, and temporal effect history), and flush queued pointer/keyboard events.
3. **Warm up temporal rendering state deterministically**: If your pipeline uses TAA, auto-exposure, SSR, or temporal clouds, step a fixed number of `1/60 s` ticks after restoring the snapshot before issuing a zero-delta still capture—and expose a debug toggle to disable temporal jitter/history independently when diagnosing diffs.
4. **Emit structured frame metadata alongside pixels**: Return `{ image, tickIndex, simTimeSec, poseHash, sceneRevision }` from every capture call so CI pipelines can pair before/after shots and catch pose drift before running pixel-diff thresholds. Always restore live timing and input listeners in a `finally` cleanup block.

## Performance Budget, Trade-offs & Verification

- **Readback overhead**: A single `1920 × 1080` `RGBA8` canvas readback transfers `~7.9 MiB` of uncompressed pixels before PNG/WebP encoding and typically flushes the GPU command queue. Never run synchronous readbacks inside FPS benchmarks; keep capture strictly in offline QA mode or route frames through a bounded staging-buffer ring tagged by tick index.
- **Common pitfalls**:
  - *Wall-clock shader drift*: Shaders reading `Date.now()` or un-gated `THREE.Clock` instances will vary even across two consecutive `dt = 0` stills.
  - *Hidden temporal state*: Even at `dt = 0`, repeated renders can change pixels if Halton camera jitter, auto-exposure adaptation, or particle emitters advance per draw call instead of per simulation tick.
  - *Async asset races*: Taking a snapshot before HDRIs, shadow maps, or skinned meshes finish uploading causes flaky diffs.
  - *Whole-game nondeterminism*: Controlling the clock does not automatically make randomized audio schedulers or unseeded particle RNG deterministic—seed or mute them during capture runs.
- **Verification checklist**:
  - **Clock freeze & step fixture**: Start in manual mode at `t = 3.0 s`, sleep `2` real wall-clock seconds, capture two stills, and assert both report `t = 3.0 s` with identical pose hashes. Advance `60` ticks at `1/60 s` and assert `t = 4.0 s` within float tolerance.
  - **Reset reproducibility**: Reset to the same snapshot twice, capture independent frames at the same tick, verify identical camera matrices and pose hashes, and assert zero (or localized, jitter-explained) pixel delta before confirming live replay parity.

## Source & Licensing

- **Repository**: [https://github.com/remorses/castle-valley](https://github.com/remorses/castle-valley)
- **Live Demo**: [https://omw-game.kimaki.dev](https://omw-game.kimaki.dev)
- **License**: Not specified in catalog metadata — **verify the upstream repository's license terms** before reusing source code directly in commercial or indie projects.
