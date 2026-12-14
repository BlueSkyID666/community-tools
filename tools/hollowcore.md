---
title: Hollowcore
tagline: Deterministic TypeScript run seeding and manual frame-stepping primitives for reproducible scenario replays, bug bisection, and gameplay tests.
kind: library
category: gameplay-physics
tags:
- replay
- deterministic
- seeded-rng
- roguelike
- gameplay-testing
- typescript
- debugging
- simulation
license: MIT
repo_url: https://github.com/kevintngo/hollowcore
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/kevintngo/hollowcore.git
author:
  github: kevintngo
  name: Kevin Ngo
  url: https://github.com/kevintngo
agent_prompt: |
  Study and adapt the seeded scenario replay and manual frame-stepping pattern from https://github.com/kevintngo/hollowcore into my game project.
  1. Read the upstream README and MIT LICENSE first.
  2. Inspect `src/main.ts` around `manual` (lines 586-604) and `startRun` (lines 605-615) to review the seed/depth entry point, manual clock stepping, and per-step input overrides.
  3. Ask before adding dependencies or modifying my main game loop/debug harness, and confirm whether we should gate replay hooks strictly to dev/test builds.
  4. Implement a clean replay harness with explicit run metadata `(contentRevision, seed, startDepth, fixedDtSec)` and run-length-encoded input spans distinguishing one-tick edge presses from held states, invoking the real production update tick and exposing deterministic entity-ID-sorted state hashes.
  5. Verify with automated tests: start depth `2` with seed `1234` twice, compare 60 single neutral steps vs. one 60-tick batch at `1/60s` asserting identical entity counts, simulation time, and state hashes, then flip one input at tick `30` and confirm identical hashes for ticks `0..29` with divergence only at/after tick `30`.
verify_note: Reviewed kevintngo/hollowcore manual stepping and seeded run initialization hooks in src/main.ts at commit 7d97fb5.
---

> Open-source project by **[kevintngo](https://github.com/kevintngo)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Chasing down an intermittent combat bug on floor 7 of a procedural roguelike—or letting an AI coding agent verify that a balance refactor did not break movement physics—is miserable if you have to play through six floors manually every time. **Hollowcore** provides a crisp, minimal TypeScript reference for **seeded scenario replay**: spinning up a specific procedural floor from a fixed seed, pausing live scheduling, and stepping the real simulation forward `N` fixed ticks with scripted input overrides.

For Directed Games teams building web/Three.js games with AI agents in the loop, this pattern turns gameplay QA and balance tuning into deterministic, headless-friendly regression suites. Agents can boot a target biome or encounter directly, feed run-length-encoded control traces, hash logical world state at checkpoints, and prove fixes without flaky wall-clock timers.

## Technical Architecture & Key Source Files

Hollowcore exposes a lightweight debug/automation surface directly inside its main game entry point so external scripts or browser test runners can seize deterministic control without duplicating simulation logic:

- **Manual Clock Stepping & Input Overrides:** [`manual`](https://github.com/kevintngo/hollowcore/blob/7d97fb5ec71820a0f06d5d9ca355cf25642ee78f/src/main.ts#L586-L604) switches the loop out of real-time `requestAnimationFrame` scheduling into manual stepping mode, optionally injects an input override for the step batch, invokes the production tick `n` times with matching fixed deltas across its simulation clocks, clears the override, and returns a readable state snapshot. Manual mode persists cleanly until an explicit resume call.
- **Seeded Floor Initialization:** [`startRun`](https://github.com/kevintngo/hollowcore/blob/7d97fb5ec71820a0f06d5d9ca355cf25642ee78f/src/main.ts#L605-L615) boots a fresh run at an arbitrary depth (default `1`) and PRNG seed (default `1234`). Note a subtle upstream detail to watch when reading the code: the public helper accepts `(depth, seed)` while the internal run constructor takes `(seed, ...)` first—keep parameter order explicit with an options object in your own port.

## Integration & Implementation Playbook

1. **Define a Self-Contained Trace Contract:** Persist `(contentRevision, runSeed, startingDepth, fixedDtSec)` alongside an ordered array of run-length-encoded input spans `(frameCount, inputSnapshot)`. Represent one-frame button presses distinctly from held axes/buttons so edge-triggered actions (jumps, dashes, parries) replay faithfully.
2. **Isolate Gameplay RNG From Cosmetics:** Seed the deterministic gameplay PRNG before generating the floor and keep a separate RNG stream for particles, screen shake, and audio variation so visual tweaks never perturb gameplay draws.
3. **Wait for Readiness, Then Seize Scheduling:** Wait for async asset/level initialization to finish before entering manual mode. Disable live keyboard/gamepad polling while replaying, inject one-tick press edges followed by held/released spans, and advance solely through the production fixed-update function.
4. **Emit Deterministic State Snapshots:** Serialize logical simulation state sorted by stable entity ID (omitting render handles, memory addresses, and wall-clock timestamps), compute a fast checkpoint hash after key spans, and always restore input overrides in a `try/finally` block if a scripted step throws.
5. **Gate Direct Controls to Dev/Test Builds:** Strip or feature-flag manual step and seed-override hooks out of release builds (or lock them behind a dedicated replay viewer) to prevent accidental tampering in competitive modes.

## Performance Budget, Trade-offs & Verification

- **Execution Cost:** Replaying `N` ticks costs `N` normal fixed updates—typically running tens to hundreds of times faster than real time when rendering is skipped or throttled. Run-length encoding compresses held inputs dramatically, while saving periodic full-state checkpoints enables binary-search bisection across multi-minute traces.
- **Common Pitfalls:**
  - *Hidden nondeterminism:* Matching seeds cannot rescue divergent RNG call order, async timer callbacks (`setTimeout`), wall-clock `Date.now()` reads, or iterating over unordered collections with insertion-order drift.
  - *Consuming an extra tick on resume:* When handing control back to the live loop, clear accumulated frame time so the first live frame does not immediately consume an unscripted catch-up update.
- **Verification Checklist:**
  - *Batch Equivalence Test:* Boot depth `2` with seed `1234` twice; compare 60 individual 1-tick neutral steps against a single 60-tick batch at `dt = 1/60 s` and assert identical entity counts, simulation time, and logical state hashes.
  - *Targeted Divergence Test:* Flip a single input at tick `30`: confirm state hashes remain identical through tick `29` and diverge cleanly at tick `30`.
  - *Reload Reproducibility:* Reload the page/process, replay a recorded real-player trace, and verify matching entity positions, counts, and objective flags.

## Source & Licensing

- **Repository:** [kevintngo/hollowcore](https://github.com/kevintngo/hollowcore)
- **License:** MIT — permissive for commercial and indie games; retain upstream copyright and license notice.
