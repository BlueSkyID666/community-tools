---
title: BehaviorTree.CPP
tagline: Battle-tested C++ behavior tree runtime featuring reactive priority rescans, deterministic sibling cancellation, and async leaf lifecycle hooks.
kind: library
category: gameplay-physics
platforms:
  - cpp
tags:
- behavior-tree
- game-ai
- cpp
- reactive-ai
- state-machine
- coroutines
- gameplay
license: MIT
repo_url: https://github.com/BehaviorTree/BehaviorTree.CPP
demo_url: ""
image_url: https://raw.githubusercontent.com/BehaviorTree/BehaviorTree.CPP/master/docs/groot-screenshot.png
install_cmd: git clone https://github.com/BehaviorTree/BehaviorTree.CPP.git
author:
  github: BehaviorTree
  name: BehaviorTree.CPP
  url: https://github.com/BehaviorTree
agent_prompt: |
  You are integrating BehaviorTree.CPP or porting its reactive behavior-tree traversal and cancellation semantics into this game codebase.

  1. Read the upstream README and MIT license at https://github.com/BehaviorTree/BehaviorTree.CPP first.
  2. Inspect these reference implementation files and symbols before writing code:
     - src/controls/reactive_sequence.cpp (`running_child_`, `all_skipped`)
     - src/controls/reactive_fallback.cpp (`throw_if_multiple_running`, `resetChildren`)
     - src/controls/sequence_with_memory_node.cpp (`current_child_idx_`, `SequenceWithMemory::halt`)
     - src/action_node.cpp (`SyncActionNode::executeTick`, `mco_resume`, `destroyCoroutine`, `onHalted`, `checkPreConditions`, `ThreadedAction::halt`)
     - src/bt_factory.cpp (`Tree::haltTree`, `Tree::tickExactlyOnce`, `Tree::tickRoot`)
  3. Ask the user before adding C++ dependencies, threading primitives, or overwriting existing AI modules.
  4. Preserve the strict lifecycle contract: `IDLE` is stored state only (never returned from a tick), reactive composites rescan from index 0 and halt every non-active sibling when a child returns `RUNNING`, and async workers must reject stale generation tokens after cancellation.
  5. Verify with a deterministic manually ticked fixture: a 3-child reactive sequence `[Guard, TwoStepAction, Counter]` where flipping `Guard` to false on tick 3 cancels `TwoStepAction` without ticking `Counter`, plus tests for `SKIPPED` empty composites, reactive fallback priority preemption, and canceled async result suppression.
verify_note: Reviewed BehaviorTree/BehaviorTree.CPP reactive control nodes, action leaf lifecycles, and tree tick drivers.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - foliage-vegetation
  - wind-simulation
  - procedural-cities
  - living-cities
  - crowd-npcs
  - navmesh-pathfinding
search_terms:
  - game physics
  - gameplay systems
  - realistic vegetation
  - procedural foliage
  - procedural cities
  - urban environments
  - ambient NPCs
  - crowd simulation
  - destructible environments
  - real-time fracture
technology:
  - C++
  - TypeScript
threejs_integration: reference
related:
  - mirror
  - goap
  - godot-steering-ai-framework
  - limboai
---

> Open-source project by **[BehaviorTree](https://github.com/BehaviorTree)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Responsive enemy and NPC AI needs two things that often conflict: long-running actions (patrolling, aiming, playing animations, computing paths) and instant reaction when a higher-priority condition changes (taking damage, spotting the player, losing line of sight). **BehaviorTree.CPP** solves this cleanly through **reactive control nodes** that re-evaluate guards from index 0 on every tick and deterministically halt any lower-priority subtree the instant it loses selection.

Whether you link BehaviorTree.CPP directly in a native C++ game or port its lightweight core scheduler to TypeScript/Rust for browser WebGPU games, its source code is an unusually clear blueprint for action cancellation, resumable stateful leaves, and non-blocking async work without dragging in heavyweight scripting runtimes.

## Technical Architecture & Key Source Files

BehaviorTree.CPP distinguishes between reactive composites, memory composites, leaf execution models, and the root tick driver:

- **Reactive Sequences & Fallbacks:** [`reactive_sequence.cpp`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/controls/reactive_sequence.cpp#L18-L65) marks itself `RUNNING` and rescans children starting at index `0` every tick. `SUCCESS` advances, `SKIPPED` halts that child and continues (tracking [`all_skipped`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/controls/reactive_sequence.cpp#L67-L97) so an empty or fully skipped composite returns `SKIPPED`), and `FAILURE` halts/resets every child and exits. When any child returns `RUNNING`, the node halts *every other child*—including predecessors already visited—so lower-priority branches never linger. [`reactive_fallback.cpp`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/controls/reactive_fallback.cpp#L18-L65) mirrors this scan with `SUCCESS` and `FAILURE` swapped, using [`resetChildren`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/controls/reactive_fallback.cpp#L67-L97) on resolution. Both track [`running_child_`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/controls/reactive_sequence.cpp#L18-L65) (initialized to `-1`) strictly for an optional diagnostic guard ([`throw_if_multiple_running`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/controls/reactive_fallback.cpp#L18-L65)), not as a resume cursor.
- **Memory Sequences:** By contrast, [`sequence_with_memory_node.cpp`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/controls/sequence_with_memory_node.cpp#L18-L77) keeps a persistent [`current_child_idx_`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/controls/sequence_with_memory_node.cpp#L18-L77) cursor across `RUNNING` and `FAILURE` ticks, halting trailing children on failure and resetting the cursor only upon full exhaustion rather than inside [`SequenceWithMemory::halt`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/controls/sequence_with_memory_node.cpp#L81-L98).
- **Four Leaf Execution Models:** [`src/action_node.cpp`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/action_node.cpp#L63-L75) cleanly partitions leaf behavior:
  - *Synchronous leaves* ([`SyncActionNode::executeTick`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/action_node.cpp#L63-L75)) forbid returning `RUNNING`.
  - *Stateful leaves* dispatch `onStart` from `IDLE`, `onRunning` while `RUNNING`, and invoke [`onHalted`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/action_node.cpp#L169-L208) cleanup only if currently active.
  - *Coroutine leaves* lazily allocate a `minicoro` context, resume on each tick via [`mco_resume`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/action_node.cpp#L87-L143), and tear down cleanly in [`destroyCoroutine`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/action_node.cpp#L145-L167).
  - *Threaded async leaves* evaluate [`checkPreConditions`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/action_node.cpp#L210-L258) prior to spawning background work, forward results/exceptions only if not canceled, and synchronize worker exit inside [`ThreadedAction::halt`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/action_node.cpp#L261-L291).
- **Root Scheduler & Wake Signals:** [`Tree::tickRoot`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/bt_factory.cpp#L787-L836), [`Tree::tickExactlyOnce`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/bt_factory.cpp#L739-L752), and [`Tree::haltTree`](https://github.com/BehaviorTree/BehaviorTree.CPP/blob/1cdc824e832d9499d34d46442c9207c026ac23e3/src/bt_factory.cpp#L659-L709) coordinate single-pass ticks, wake-draining loops, and full recursive tree halts, resetting completed root status after returning the captured outcome.

## Integration & Implementation Playbook

To wire BehaviorTree.CPP or port its reactive kernel to TypeScript/Rust/C#:

1. **Enforce Status & Ownership Contracts:** Treat `IDLE` strictly as stored lifecycle state—reject any child returning `IDLE`. Give each tree unique node instances with immutable child ordering, and ensure repeated `halt()` calls are idempotent and return nodes to `IDLE`.
2. **Build Reactive Composites Around Two Helpers:** Implement `resetChild(i)` (cancels active subtrees and normalizes to `IDLE`) and `resetAll()`. Implement `ReactiveFallback` by swapping the `SUCCESS`/`FAILURE` branch roles of `ReactiveSequence` without reordering children.
3. **Model Long Actions Without OS Threads in Browser Games:** In single-threaded WebGPU/JS runtimes, represent stateful actions with explicit `{ start, update, cancel }` state machines or step-index continuations whose local variables are discarded on `halt`.
4. **Guard Async Workers With Generation Tokens:** If offloading pathfinding or LLM/planner calls to Web Workers or thread pools, attach a monotonically increasing generation ID and cancellation flag to every dispatch. Drain mailbox completions at the top of the frame tick and drop stale generations before mutating blackboard or world state. Never trigger tree traversal directly from a worker wakeup callback.
5. **Drive Deterministically From Your Game Loop:** Process pending stop requests first, snapshot perception/guard inputs so guards stay fresh while actions are `RUNNING`, tick the root once per simulation frame (or use a ~16 ms fallback timer in event-driven hosts), and log child ticks, resets, and cancellation hooks for debugging.

## Performance Budget, Trade-offs & Verification

- **Per-Tick Complexity:** A reactive composite with $n$ children, $k$ ticked children, and $s$ skipped children before a `RUNNING` hit performs $k$ child ticks and up to $n - 1 + s$ child-halt checks (mostly cheap `IDLE` no-ops). Traversal uses $O(\text{depth})$ stack and constant scratch per composite. Note that blocking `ThreadedAction::halt` waits for cooperative worker exit—unresponsive workers will stall your frame unless bounded.
- **Common Pitfalls:**
  - *Zombie actions surviving guard flips:* Verify `resetAll` propagates recursively down active branches.
  - *Stale async completions committing late:* Check generation IDs both when dequeuing mailbox results and immediately before applying side effects.
  - *Unexpected multiple-running exceptions:* Remember `running_child_` flags a *switch* between active child indices when `throw_if_multiple_running` is enabled, even if only one child ran per tick.
- **Verification Harness:**
  - *Deterministic preemption fixture:* Build a reactive sequence `[Guard, Action(2 updates after start), Counter]`. With `Guard=true`, Tick 1 visits indices `0,1` (`Action` starts, `remaining=2`, siblings `0` and `2` halted); Tick 2 revisits `0,1` (`remaining=1`). Flip `Guard=false` before Tick 3: assert only index `0` ticks, `Action` cancels, root returns `FAILURE`, all children end `IDLE`, and exact totals are `guard=3, starts=1, updates=1, cancels=1, counter=0`.
  - *Edge-case assertions:* Verify `Guard=true` throughout yields `RUNNING, RUNNING, SUCCESS` with `counter=1`; empty/all-skipped composites return `SKIPPED`; returning `IDLE` throws; and a barrier-delayed canceled async job never commits its result.

## Source & Licensing

- **Repository:** [https://github.com/BehaviorTree/BehaviorTree.CPP](https://github.com/BehaviorTree/BehaviorTree.CPP)
- **License:** MIT — permissive for commercial and indie games, both for direct C++ integration and clean-room ports to other languages.
