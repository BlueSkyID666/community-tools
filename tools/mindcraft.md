---
title: Mindcraft
tagline: JavaScript framework for LLM-driven game NPCs pairing async model command dispatch with a priority-ordered reflexive survival and unstuck mode loop.
kind: library
category: gameplay-physics
tags:
  - llm-npcs
  - game-ai
  - agents
  - javascript
  - behavior-modes
  - minecraft
  - cooperative-cancellation
license: MIT
repo_url: https://github.com/mindcraft-bots/mindcraft
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/mindcraft-bots/mindcraft.git
author:
  github: mindcraft-bots
  name: Mindcraft Bots
  url: https://github.com/mindcraft-bots
agent_prompt: |
  Study `mindcraft-bots/mindcraft` before editing files in the user's project.
  1. Read the repository README and verify MIT license compliance.
  2. Inspect the interruptible LLM action runner, stale-prompt guard, and reflexive mode loop:
     - `src/agent/agent.js` (`requestInterrupt`, `handleMessage`, `checkInterrupt`, `executeCommand`, `lastDamageTime`, `resumeAction`)
     - `src/models/prompter.js` (`promptConvo`)
     - `src/agent/coder.js` (`generateCode`, `executionModule`, `_lintCode`, `_stageCode`)
     - `src/agent/modes.js` (`self_preservation`, `prev_dig_block`, `should_reprompt`, `unPauseAll`, `loadJson`)
     - `src/agent/action_manager.js` (`_executeResume`, `currentActionLabel`, `_startTimeout`)
  3. Ask the user how they want to integrate this dual-loop NPC architecture (typed command runner + priority reflexive modes, optional bounded skill sequences) into their game, and confirm before overwriting files or adding packages.
  4. Enforce production-safe port invariants: per-NPC state (never module-scoped singletons), serialized job-start arbiter with per-job cancellation and timeout flags, never executing arbitrary unsandboxed LLM code or engine console text, strict 300 ms reflexive mode ticks (`self_preservation` ahead of `unstuck`), and exact target-reference identity checks in `unstuck`.
  5. Verify with deterministic fake-clock tests: hold a movement skill open while injecting fire (assert cooperative stop before a 5-block retreat with zero LLM calls); replay the unstuck fixture (`t=1000` anchor `(0,0,0)` → `t=21000` pos `(1,0,0)` with new stone target `T` → accumulator `20.0` no trigger → `t=21300` accumulator `20.3` triggers one 5-block retreat); check exact 2-block reset and 40s obsidian boundary.
verify_note: Reviewed mindcraft-bots/mindcraft agent.js, prompter.js, coder.js, modes.js, and action_manager.js interruptible NPC architecture.
---

> Open-source project by **[mindcraft-bots](https://github.com/mindcraft-bots)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Wiring an LLM directly to an NPC's main loop breaks down fast in real-time worlds: model round-trips take seconds, while lava, incoming attacks, or a wedged pathfinding corner need millisecond reactions. Waiting for a fresh prompt to say "step out of the fire" gets your NPC killed every time.

**Mindcraft** demonstrates a practical **dual-loop LLM NPC architecture** in JavaScript: high-level model turns emit structured game commands through an interruptible action manager, while a fast, local, priority-ordered **mode loop** (`self_preservation`, `unstuck`, etc.) monitors the world every 300 ms and cooperatively preempts active skills—without burning an extra LLM call. For Directed Games builders experimenting with autonomous companions, agent-directed sandboxes, or hybrid utility-AI/LLM characters, Mindcraft is a clear reference for keeping slow reasoning safe inside fast real-time games.

## Technical Architecture & Key Source Files

Mindcraft splits slow conversational planning from fast cooperative preemption across five modules:

- **Interrupt-aware command dispatcher** ([`requestInterrupt`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/agent.js#L233-L244), [`handleMessage`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/agent.js#L254-L289), [`checkInterrupt`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/agent.js#L299-L343), [`executeCommand`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/agent.js#L362-L382), [`resumeAction`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/agent.js#L488-L528)): Checks cancellation before prompting and before command dispatch, truncates history cleanly at the executed command, feeds execution outputs or unknown-command errors back into the conversation, and ends turns on plain chat or empty results.
- **Stale-response prompter guard** ([`promptConvo` in `prompter.js`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/models/prompter.js#L206-L262)): Retries up to 3 times and compares a latest-request timestamp before and after generation so slow superseded completions collapse to empty instead of hijacking newer orders.
- **Cooperative action handoff & watchdog** ([`_executeResume`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/action_manager.js#L1-L59), [`currentActionLabel`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/action_manager.js#L85-L125), [`_startTimeout` in `action_manager.js`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/action_manager.js#L126-L175)): Signals the active action to stop (halting pathfinding, digging, collection, and combat, retrying every 300 ms with a 10 s forced termination watchdog), awaits cooperative exit, clears prior output, and launches the replacement—optionally resuming or triggering a fresh LLM turn after an uninterrupted mode finishes.
- **Priority reflexive modes** ([`self_preservation`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/modes.js#L24-L83), [`prev_dig_block`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/modes.js#L90-L139), [`should_reprompt`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/modes.js#L306-L347), [`unPauseAll`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/modes.js#L361-L379)): Runs a serialized 300 ms scan over enabled, unpaused modes whose allowlist matches the active action label. `self_preservation` outranks `unstuck`, reacting immediately to drowning, falling blocks (retreat 2), fire/lava (douse or seek water within 20 blocks or retreat 5), and critical recent damage (`< 3000 ms`, low health → retreat 20). `unstuck` tracks anchor proximity (`< 2` blocks) and target-object identity, retreating 5 blocks if stalled strictly over `20 s` (or `40 s` on obsidian).
- **Optional LLM code synthesis stage** ([`generateCode`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/coder.js#L31-L85), [`_lintCode`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/coder.js#L116-L156), [`_stageCode` in `coder.js`](https://github.com/mindcraft-bots/mindcraft/blob/e1c1fc3ffa481506c2445fc639e16dba504b5920/src/agent/coder.js#L159-L214)): Pauses `unstuck` during generation, injects cooperative interrupt checks at statement boundaries, and lints generated code before execution (note: neither linting nor JS compartments provide a hard security sandbox—replace with typed skill sequences in production games).

## Integration & Implementation Playbook

1. **Scope all mode and timeout state per NPC:** Upstream stores mode tables at module scope and keeps a manager-level `timedout` flag that can leak into later actions. In your game engine, instantiate all mode state, anchors, and per-job cancellation/timeout tokens per NPC instance.
2. **Route model outputs strictly through typed commands:** Parse structured command calls from model replies, reject unregistered commands before touching gameplay adapters, cap multi-step turns (e.g., max 2 model replies per trigger), and never pipe raw LLM text to a debug console or `eval`.
3. **Serialize action transitions cleanly:** Funnel both LLM commands and mode preemptions through a single action arbiter that sets the outgoing job's cancellation token, waits for cooperative unwind, clears stale output buffers, and starts the replacement job cleanly.
4. **Implement exact `unstuck` state transitions:** On idle ticks, clear only the anchor and accumulator (do *not* overwrite the timestamp or stored target; clear the target on unpause). On busy ticks, adopt a newly present target first if the stored target is null; if an anchor exists, distance `< 2` blocks, and target references match, add `(now - lastSample) / 1000`—otherwise clone the current position as the new anchor, zero the accumulator, and clear the target. Trigger strictly above `20 s` (`40 s` for slow targets), then refresh `lastSample`.
5. **Use bounded typed skill scripts instead of raw codegen:** If your game needs multi-step plans beyond single commands, expose an opt-in bounded list of typed skill invocations, validate every step up front, check cancellation between steps and inside long adapters, and feed mode behavior logs back into the next LLM turn.

## Performance Budget, Trade-offs & Verification

- **Runtime overhead:** At a 300 ms tick cadence, 10 modes perform only ~33 eligibility checks/second per NPC with O(1) memory (`unstuck` executes at most one distance test per tick). Real latency lives in model inference, world queries (such as 20-block water searches), and how quickly movement/digging adapters honor cooperative cancellation.
- **Common pitfalls:** Recovery modes failing silently because an earlier mode stayed active or unpaused flags mismatched; hung cancellations from non-yielding custom scripts; stale `timedout` flags poisoning subsequent healthy commands; and treating `coder.js` linting/compartments as a security boundary against untrusted prompts.
- **Verification checks:**
  - *Hazard preemption:* Hold a movement command open, spawn fire with no water bucket nearby, and assert the action manager cancels the active skill cleanly before executing exactly one 5-block retreat—with zero extra LLM calls.
  - *Unstuck accumulator fixture:* Start busy at `t = 1000 ms`, anchor `(0, 0, 0)`, null target, accumulator `0`. At `21000 ms`, sample `(1, 0, 0)` with stone target `T` → `T` is adopted, accumulator becomes `20.0 s`, zero recovery. At `21300 ms`, same position and `T` → accumulator hits `20.3 s`, triggering one 5-block retreat and resetting accumulator to `0`.
  - *Boundaries & identity:* Assert distance `== 2.0` resets the anchor and clears target; assert obsidian does not trigger at exact `40.0 s` and triggers strictly above `40.0 s`; assert replacing `T` with a distinct target object resets the accumulator even within 2 blocks; verify idle ticks preserve target and timestamp while unpausing clears target.

## Source & Licensing

- **Repository:** [mindcraft-bots/mindcraft](https://github.com/mindcraft-bots/mindcraft)
- **License:** MIT — free to integrate, adapt, and port into commercial or open-source games with attribution.
