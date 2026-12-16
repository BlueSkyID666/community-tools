---
title: ink
tagline: Industry-proven narrative scripting runtime with path-addressed containers, visit-gated choices, and forked call-stack threads for branching game dialogue.
kind: library
category: narrative-dialogue
platforms:
  - universal
  - unity
  - godot
  - unreal
  - threejs
tags:
- narrative
- dialogue
- interactive-fiction
- scripting
- branching-story
- csharp
- inkjs
- rpg
license: MIT
repo_url: https://github.com/inkle/ink
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/inkle/ink.git
author:
  github: inkle
  name: inkle
  url: https://github.com/inkle
agent_prompt: |
  Integrate inkle's ink runtime (or port its threaded narrative interpreter architecture) from https://github.com/inkle/ink into my game project.
  1. Read the upstream README and MIT LICENSE first.
  2. Inspect the core runtime files: `ink-engine-runtime/Container.cs` (`CountFlags`, `AddToNamedContentOnly`, `ContentWithPathComponent`, `ContentAtPath`), `ChoicePoint.cs` (`pathOnChoice`, `onceOnly`), `CallStack.cs` (`temporaryVariables`, `Copy`, `currentThread`, `ForkThread`), `Flow.cs` (`Flow`, `LoadFlowChoiceThreads`), and `Story.cs` (`currentChoices`, `ChooseChoiceIndex`, `NextContent`, `TryFollowDefaultInvisibleChoice`).
  3. Ask before adding packages/dependencies (such as C# ink-engine-runtime or `inkjs` for web/Three.js projects) or overwriting existing narrative/UI code.
  4. When building a minimal clean-room interpreter or wrapper, preserve path resolution rules (ordered children fall through to parent next slot; named-only children do not), per-offer detached thread snapshots (deep-copying frames and temporary-variable maps), visit-gated once-only filtering, invisible fallback choices, and generation-token validation on UI menu selections.
  5. Verify with the branching fixture: root sets `n=9` and spawns a child setting copied `n=4` that offers `scene.A` (`"Take "` + `"key"`) when `n==4`; root offers once-only `scene.B` (`visits[B]=1`) and invisible `scene.C`. Assert only index `0` (`"Take key"`) appears, selecting it emits `"4"` with `turn=1` and `visits=(1,1,0)`, and toggling `A`'s condition to `n==5` auto-runs `C` with `turn=0`.
verify_note: Reviewed inkle/ink C# narrative VM container, choice, call-stack, flow, and story execution files at commit 4011b8c.
capabilities:
  - narrative-dialogue
  - crowd-npcs
  - foliage-vegetation
  - wind-simulation
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - branching dialogue
  - game narrative
  - realistic vegetation
  - procedural foliage
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
technology:
  - Unity
  - Godot
  - Unreal Engine
  - Three.js
  - TypeScript
  - JavaScript
threejs_integration: ready
related:
  - tracery
  - yarn-spinner
  - limboai
  - accesskit
---

> Open-source project by **[inkle](https://github.com/inkle)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Rich RPG quests, multi-character banter, and reactive world storytelling quickly outgrow flat JSON node graphs—especially when multiple sub-scenes weave choices into one shared menu while preserving local variables and return points. **ink** is inkle's open-source narrative scripting language and bytecode interpreter (battle-tested in *80 Days*, *Heaven's Vault*, and hundreds of indie titles), built around path-addressed containers, automatic visit counters, and cooperative call-stack threads.

Whether you embed the official C# runtime, run a JavaScript/TypeScript port in a browser game, or guide a coding agent to build a compact threaded dialogue VM inspired by ink's internals, this repository gives you exact semantics for scoping temporary variables across choices, gating once-only options, and serializing active narrative flows cleanly into game saves.

## Technical Architecture & Key Source Files

ink executes an immutable tree of `Container` nodes driven by a `Flow` that holds a multi-threaded `CallStack`, an output text buffer, and pending `Choice` objects:

- **Path-Addressed Containers & Visit Flags:** [`Container.cs`](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/ink-engine-runtime/Container.cs#L64-L274) implements `CountFlags` (`visits = 1`, `turns = 2`, `startOnly = 4`), separates ordered content from named-only sub-targets (`AddToNamedContentOnly`), and resolves relative/global component paths (`ContentWithPathComponent`, `ContentAtPath`). Only ordered children fall through to their parent's next instruction slot when exhausted; named-only destinations terminate rather than leaking into parent flow.
- **Choice Points & Bitflags:** [`ChoicePoint.cs`](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/ink-engine-runtime/ChoicePoint.cs#L12-L74) resolves jump targets (`pathOnChoice`) and encodes choice behavior in bitflags: condition (`1`), start text (`2`), choice-only text (`4`), invisible default (`8`), and `onceOnly` (`16`, enabled by default).
- **Forked Call-Stack Threads:** [`CallStack.cs`](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/ink-engine-runtime/CallStack.cs#L9-L309) snapshots frame stacks and clones each frame's `temporaryVariables` map (`Copy`, `currentThread`, `ForkThread`). `PushThread` activates a freshly numbered copy while `ForkThread` captures a detached snapshot for a generated choice—ensuring that when the player picks an offer later, its originating locals and tunnel return addresses resume intact even if the producing thread already finished.
- **Flows, Visible Menus & Invisible Defaults:** [`Flow.cs`](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/ink-engine-runtime/Flow.cs#L5-L91) tracks per-flow call stacks, pending choices, and persistence of detached choice threads (`LoadFlowChoiceThreads`). [`Story.cs`](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/ink-engine-runtime/Story.cs#L45-L59) exposes dense visible `currentChoices` (omitting invisible defaults), handles selection in [`ChooseChoiceIndex`](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/ink-engine-runtime/Story.cs#L1781-L1809), advances pointers in [`NextContent` / `IncrementContentPointer`](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/ink-engine-runtime/Story.cs#L2649-L2745), and falls back to the first invisible default without advancing the turn counter in [`TryFollowDefaultInvisibleChoice`](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/ink-engine-runtime/Story.cs#L2747-L2771).

## Integration & Implementation Playbook

1. **Validate & Link the Narrative Graph at Load:** Treat the compiled story graph as immutable during play. Resolve all container paths up front, rejecting missing or approximate paths before launching a dialogue session, and tag every ordered child with its parent slot index.
2. **Enforce Clean Thread Resume & Visit Counting:** When spawning a cooperative thread, advance the parent's resume pointer *before* pushing the copied child thread so popping an exhausted child resumes cleanly without double-advancing. Increment `visits[container]` once on explicit container entry or ordered descent (never on offer generation or parent fallthrough), and require once-only choice targets to have visit counting enabled.
3. **Snapshot Detached Threads Per Offer:** Evaluate each offer's predicate once, check `repeatable || visits[target] == 0`, and deep-copy the producer's frames and temporary-variable dictionaries into the choice record. Concatenate `startText + menuOnlyText` for display.
4. **Guard UI Selection With Generation Tokens & Watchdogs:** Drain all active threads before publishing the visible menu (or following the first invisible default if zero visible offers survive). Pair visible choice indices with a menu-generation token so stale UI clicks or out-of-range indices are rejected without mutating story state. Add an instruction watchdog (e.g., 10,000 steps per host run) to catch accidental infinite divert loops cleanly.
5. **Persist Detached Threads in Save Files:** Serialize graph ID, instruction pointers `(path, index)`, turn and visit counters, live threads, and any choice-attached threads whose IDs are no longer in the live thread stack.

## Performance Budget, Trade-offs & Verification

- **Runtime & Memory Profile:** With pre-linked targets and cached parent indices, instruction dispatch runs in `O(1)` time. Memory and CPU spikes scale with choice thread snapshots: `O(F + V)` per generated choice for `F` active call frames and `V` temporary bindings (e.g., 20 offers across 8 frames and 32 locals require 160 frame records and 640 binding entries).
- **Common Pitfalls:**
  - *Mutated locals across offers:* Sharing mutable temporary-variable maps between sibling threads or snapshots corrupts variable reads after selection—always clone binding maps per fork.
  - *Vanishing once-only choices:* Counting a target as visited when *generating* the choice instead of upon *entering* the target eliminates valid offers prematurely.
  - *Premature invisible fallback:* Always evaluate the full offer set across all threads before falling back to an invisible default.
- **Verification Checklist:**
  - *Threaded Choice Fixture:* Root sets `n = 9`, forks a child that updates its copy to `n = 4` and offers visible `scene.A` (`"Take "` + `"key"`) when `n == 4`, then ends. Root offers once-only `scene.B` (`visits[B] = 1`) and invisible `scene.C`. Assert only index `0` (`"Take key"`) is published; selecting `0` outputs `"4"`, increments `turn` to `1`, and leaves `visits(A, B, C) = (1, 1, 0)`.
  - *Fallback & Safety Checks:* Flip `A`'s guard to `n == 5` and add a second invisible offer after `C`: confirm `C` alone runs, `visits[C] = 1`, and `turn` stays `0`. Reject indices `-1`, `menu.length`, and replayed menu tokens without mutating state. Confirm save/load round-trips preserve `"4"` even after the child thread has ended.

## Source & Licensing

- **Repository:** [inkle/ink](https://github.com/inkle/ink)
- **License:** MIT — permissive for commercial and indie games; preserve the upstream copyright and license notice.
