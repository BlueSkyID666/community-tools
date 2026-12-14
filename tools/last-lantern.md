---
title: Last Lantern
tagline: Headless TypeScript tower-defense simulation and deterministic bot harness for automated multi-seed gameplay balance testing.
kind: library
category: gameplay-physics
tags:
  - balance-testing
  - headless-simulation
  - tower-defense
  - deterministic
  - typescript
  - playtest-bot
  - qa
license: MIT
repo_url: https://github.com/kevintngo/last-lantern
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/kevintngo/last-lantern.git
author:
  github: kevintngo
  name: Kevin Ngo
  url: https://github.com/kevintngo
verify_note: Reviewed kevintngo/last-lantern headless simulation runner, bot spending policies, and wave-pressure attribution metrics.
agent_prompt: |
  You are helping a game developer adopt the headless balance-testing architecture from kevintngo/last-lantern (https://github.com/kevintngo/last-lantern) for their own browser or indie game.
  1. Read the repository README and MIT LICENSE before reusing or adapting code.
  2. Inspect tools/sim/bot.ts (specifically run and press) to see how the deterministic simulation world, fixed-timestep loop, bot policies, and wave-level telemetry are structured without browser dependencies.
  3. Ask the user about their game's core simulation module, legal player actions, win/loss conditions, and what balance metrics they want to track (e.g., wave pressure, leaked lives, economy curve, time-to-kill).
  4. Ask before adding dependencies or modifying existing gameplay code.
  5. Preserve key contracts: decouple simulation from DOM/WebGL/audio, feed bot decisions strictly through the same legal command boundary as human players, isolate RNG streams per run, key every run by (contentVersion, seed, layout, style, difficulty, flags), cap stalled scenarios with a hard tick budget, and attribute delayed consequences (like leaked lives) back to their originating spawn wave.
  6. Verify with a deterministic 6-enemy wave-pressure fixture (values [1, 0.8, 0.7, 0.4, 0.2, 0.1] -> top-20% pressure = 0.9, delayed leak attributed to original wave) and client-vs-headless replay state parity checks.
---

> Open-source project by **[kevintngo](https://github.com/kevintngo)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Tuning enemy health, tower DPS, economy curves, or level layouts by hand breaks down as soon as your game has multiple maps, difficulty tiers, and player strategies. **Last Lantern** showcases a clean, zero-browser **headless balance-testing harness** in TypeScript that runs the exact same deterministic game simulation used by the playable web client—driving it with parameterized AI bot policies across matched seeds to expose difficulty spikes and broken synergies in seconds.

For Directed Games teams and AI coding agents iterating on gameplay systems, this pattern turns game balance into a fast, measurable CI loop: instead of guessing whether a +10% cost tweak makes Wave 7 unwinnable, an agent can sweep hundreds of matched seeds, compare top-quintile wave pressure and leak attribution, and hand you the exact divergent seed to inspect in the live client.

## Technical Architecture & Key Source Files

The balance harness lives in `tools/sim/bot.ts` and treats both player strategy and map variants as controlled experimental variables over a pure simulation kernel.

- **Headless fixed-timestep runner** ([bot.ts#L90-L116](https://github.com/kevintngo/last-lantern/blob/7fe42d5e63d72e940849c74775cf25095e7ec420/tools/sim/bot.ts#L90-L116)): Instantiates a fresh simulation world from `(level, layoutVariant, difficulty, seed)` with rendering and audio stripped out, stepping at fixed `1/60 s` ticks until victory, defeat, or a `3,600 s` (`~216,000` ticks) safety cap prevents infinite stalls. Active policies make decisions every `0.5 s` with up to 6 spending attempts per decision window, ranking build pads by path coverage within radius `5.4` and comparing distinct playstyles (e.g., mixed-class + level-unique towers vs. single-class baseline spam).
- **Wave-pressure & causal leak telemetry** ([bot.ts#L145-L191](https://github.com/kevintngo/last-lantern/blob/7fe42d5e63d72e940849c74775cf25095e7ec420/tools/sim/bot.ts#L145-L191)): Tracks each enemy's first observed spawn wave, normalizes path progress as `min(1, distance / (pathLength - gateOffset))`, attributes leaked lives strictly to the enemy's *originating* spawn wave (even if later waves have already started), drains transient events once after recording, and summarizes each wave's danger via the mean progress of its top `ceil(count / 5)` (worst 20%) enemies (`0` for empty waves).

## Integration & Implementation Playbook

1. **Enforce a browser-free simulation boundary**: Keep your core rules, entity state, and PRNG completely free of `window`, DOM, Three.js, or Web Audio imports so Node/Bun/Deno can import and step the exact same world module at thousands of ticks per second.
2. **Route bots strictly through legal player commands**: Never let test bots teleport units, inspect hidden RNG futures, or bypass cooldowns. Implement at least two contrasting policies—for example, a baseline heuristic (buy cheapest eligible upgrade first, otherwise build on the highest-ranked free pad) plus an "optimal" mixed policy and a deliberately suboptimal policy so balance covers real player skill spreads.
3. **Tag every run with a full provenance key**: Record `(contentVersion, seed, layout, botStyle, difficulty, uniqueOptionsEnabled)` alongside outcomes, per-wave pressure, leaks, and spend logs. Always return metrics as a value per run rather than mutating shared global state so worker threads can sweep seeds in parallel.
4. **Compare balance diffs on matched seeds**: Evaluate candidate parameter edits against the *exact same seed suite* as your baseline, then load the highest-divergence seed and its recorded command log directly into the visible client to verify what happened visually.

## Performance Budget, Trade-offs & Verification

- **Simulation cost**: A worst-case timed-out 60-minute game consumes `216,000` ticks. Watch out for quadratic `O(E²)` pairwise crowd-scoring loops in bot targeting or telemetry—switch to spatial buckets or per-tick caching if enemy counts grow large, and fan out independent seeds across CPU worker threads with isolated PRNG instances.
- **Common pitfalls**:
  - *Oracle bots hiding real player frustration*: A bot with instant 60 Hz reflexes or hidden-information peeks can beat encounters that feel unfair to humans; throttle decision intervals (e.g., `0.5 s`) and restrict observations to visible HUD/board state.
  - *Misattributed wave spikes*: Charging leaked lives to the *currently spawning* wave instead of the enemy's *originating* wave shifts difficulty spikes downstream and misleads tuning.
  - *Headless/client drift*: Running separate physics or rounding logic in the bot runner invalidates every balance conclusion.
- **Verification checklist**:
  - **Wave pressure & attribution fixture**: Given six enemies reaching normalized progress `[1.0, 0.8, 0.7, 0.4, 0.2, 0.1]`, assert `ceil(6 / 5) = 2` yields top-quintile pressure `(1.0 + 0.8) / 2 = 0.9`. Have one enemy leak 2 lives after the next wave spawns and verify those 2 leaks appear *only* on its original spawn wave.
  - **Determinism & replay parity**: Re-run an identical run key and assert bitwise-identical outcomes, wave traces, and spend logs. Feed the headless spend/command log into the visible browser client and assert matching world state hashes at regular tick checkpoints.

## Source & Licensing

- **Repository**: [https://github.com/kevintngo/last-lantern](https://github.com/kevintngo/last-lantern)
- **License**: MIT — permissive for commercial and indie games and internal QA/CI balance tooling.
