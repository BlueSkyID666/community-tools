---
title: LimboAI
tagline: C++ hierarchical state machine (HSM) and behavior tree hybrid where active states host cloned trees and route guarded transitions.
kind: library
category: gameplay-physics
platforms:
  - godot
  - cpp
tags:
- behavior-tree
- hsm
- state-machine
- game-ai
- godot
- cpp
- gameplay
license: MIT
repo_url: https://github.com/limbonaut/limboai
demo_url: ""
image_url: https://raw.githubusercontent.com/limbonaut/limboai/master/doc/images/behavior-tree-editor-debugger.png
install_cmd: git clone https://github.com/limbonaut/limboai.git
author:
  github: limbonaut
  name: LimboAI
  url: https://github.com/limbonaut
agent_prompt: |
  You are helping integrate limbonaut/limboai or port its hybrid Hierarchical State Machine (HSM) + hosted Behavior Tree architecture into this game codebase.

  1. Read the upstream README and MIT license at https://github.com/limbonaut/limboai first.
  2. Inspect these core C++ files and symbols:
     - hsm/limbo_hsm.cpp (`_change_active_state`, `next_active`, `_get_transition`, `set_initial_state`, `guard_callable`, `_initialize`, `UpdateMode`, `previous_active`)
     - bt/bt_state.cpp (`BTState`, `success_event`)
     - bt/behavior_tree.cpp (`instantiate`)
     - bt/bt_instance.cpp (`last_status`, `mean_time_msec`)
     - bt/tasks/bt_task.cpp (`clone`, `abort`)
  3. Ask the user before installing Godot GDExtensions or modifying existing AI/blackboard systems.
  4. Preserve the key execution contracts: template trees are cloned and stripped of disabled tasks at setup, BTState aborts its hosted root on state exit, HSM dispatch checks specific transitions before wildcards (rejecting wildcard self-targets) with zero-arg boolean guards, and events accepted inside the HSM's public update defer into a single pending slot flushed post-traversal.
  5. Verify with a deterministic fixture: Root starts in state A (hosting a task returning RUNNING on dt=0.25 and SUCCESS on dt=0.50) with guarded transition A -> B on EVENT_SUCCESS -> assert elapsed=0 on tick 1, 0.50 on tick 2 then reset to 0 on exit, A's update signal emits before pending swap to B, B receives 0 ticks on that update, and dispatching two valid events inside one public update reports both consumed while entering only the first destination.
verify_note: Reviewed limbonaut/limboai LimboHSM transition dispatcher, BTState host, and BTTask clone/abort lifecycle.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - foliage-vegetation
  - wind-simulation
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - game physics
  - gameplay systems
  - realistic vegetation
  - procedural foliage
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - ambient NPCs
  - crowd simulation
technology:
  - Godot
  - C++
  - TypeScript
threejs_integration: reference
related:
  - behaviortree-cpp
  - bitecs
  - camera-controls
  - littlejs
---

> Open-source project by **[limbonaut](https://github.com/limbonaut)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Complex game characters—bosses with distinct combat phases, companions switching between exploration and stealth, or tactical squads—rarely fit cleanly into *either* a flat finite state machine or one giant monolithic behavior tree. **LimboAI** combines both worlds into a clean C++ hybrid: a **Hierarchical State Machine (HSM)** chooses the active high-level mode via guarded event transitions, while specialized **`BTState` nodes** each host a private, cloned **Behavior Tree** instance that executes only while that state is active.

Even outside Godot, LimboAI's concise C++ source code serves as a crisp reference for porting an HSM + BT architecture into TypeScript, Rust, or C#—complete with shared blackboards, deterministic transition deferral, and clean task abort semantics.

## Technical Architecture & Key Source Files

LimboAI cleanly decouples macro-level state routing from micro-level task execution across `hsm/` and `bt/`:

- **Guarded HSM Dispatch & Deferred Swaps:** [`limbo_hsm.cpp`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/hsm/limbo_hsm.cpp#L117-L151) (`_get_transition`, [`guard_callable`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/hsm/limbo_hsm.cpp#L202-L244), [`_initialize`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/hsm/limbo_hsm.cpp#L246-L277), [`UpdateMode`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/hsm/limbo_hsm.cpp#L329-L339)) routes incoming events first to the active child, then the machine's own handler, then a specific `(origin, event)` lookup, and finally a wildcard `(*, event)` fallback (wildcard self-transitions are rejected, whereas explicit self-transitions are allowed). A zero-argument guard returning Boolean `false` vetoes the transition without retrying the wildcard. Outside the machine's public update wrapper, [`_change_active_state`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/hsm/limbo_hsm.cpp#L25-L74) swaps immediately (tracking [`previous_active`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/hsm/limbo_hsm.cpp#L361-L380)); *inside* the public update, the first accepted destination and variant cargo occupy a single [`next_active`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/hsm/limbo_hsm.cpp#L76-L115) pending slot flushed after traversal completes.
- **State-Hosted Behavior Tree Instances:** [`bt_state.cpp`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/bt/bt_state.cpp#L73-L110) (`BTState`, [`success_event`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/bt/bt_state.cpp#L163-L166)) invokes [`BehaviorTree::instantiate`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/bt/behavior_tree.cpp#L81-L96) once during setup—cloning the template tree, pruning disabled tasks, and initializing children bottom-up. Retaining the cloned [`bt_instance.cpp`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/bt/bt_instance.cpp#L30-L62) (`last_status`, [`mean_time_msec`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/bt/bt_instance.cpp#L101-L109)) across state exits, `BTState` ticks the tree on update, publishes status, dispatches `EVENT_SUCCESS` or `EVENT_FAILURE` to the root HSM, and aborts the root task before exiting.
- **Task Cloning, Elapsed Time & Bottom-Up Abort:** [`bt_task.cpp`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/bt/tasks/bt_task.cpp#L180-L217) (`clone`, [`abort`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/bt/tasks/bt_task.cpp#L219-L258)) manages per-task runtime status (`FRESH`, `RUNNING`, `SUCCESS`, `FAILURE`) and `elapsed` duration. Re-entering a non-`FRESH` task first aborts its children; continuing a `RUNNING` task adds `delta` to `elapsed` prior to ticking; terminal results fire exit hooks and zero `elapsed`. `abort()` traverses children first, firing exit hooks *only* on `RUNNING` tasks before resetting them to `FRESH`.

## Integration & Implementation Playbook

1. **Separate Immutable Templates From Per-Agent Clones:** Store authored behavior trees as read-only templates with an `enabled` flag per node. On agent initialization, clone the tree, compact out disabled children (replacing a disabled non-cloneable root with a failure task), and bind each clone to the agent's scoped blackboard.
2. **Enforce Strict Transition Registration Rules:** Key transitions by `(origin | WILDCARD, nonEmptyEventName)`. Reject empty event names, duplicate keys, null destinations, wildcard self-targets, and destinations that are not immediate children of the registering machine. (Note: [`set_initial_state`](https://github.com/limbonaut/limboai/blob/65dc1ac65c48bc7f283e3891a579eccbd1b4c209/hsm/limbo_hsm.cpp#L165-L201) checks state type rather than parentage; tighten that invariant in your port if desired.)
3. **Respect Public-Wrapper Deferral vs. Nested Descent:** Drive only the root machine from your game loop (`MANUAL` mode for deterministic tests, `PHYSICS` or `IDLE` in runtime). Remember that nested child HSMs are updated via internal descent rather than a fresh public wrapper—keep transition guards side-effect-free and avoid assuming a global deferral lock across sub-machines.
4. **Clear Transient Transition Cargo After Notification:** Pass optional event cargo to the destination state's `onEnter`, fire state-change signals once entry settles (guarding against re-entrant state swaps inside `onEnter`), and clear cargo afterward so stale payloads cannot leak into future transitions.

## Performance Budget, Trade-offs & Verification

- **Scaling & Overhead:** Event dispatch performs at most 2 hash-table lookups per active HSM level $H$. State swaps pay one bottom-up `abort()` across $N$ cloned tasks ($N$ nodes, $N - 1$ edges) plus entry hooks. Memory is $O(N)$ per active agent clone plus copied task properties, with $O(\text{depth})$ recursion stack. Built-in debug timing wraps instance execution and reports accumulated $\mu\text{s} \times 0.001 / \text{samples}$ as `mean_time_msec`.
- **Common Pitfalls:**
  - *Second event silently dropped during an update:* Caused by the single `next_active` pending slot—later events still return `consumed = true` while only the first pending target enters.
  - *Double cleanup callbacks:* Ensure `abort()` triggers exit hooks *only* on tasks currently in `RUNNING`, never on tasks that already exited via `SUCCESS`/`FAILURE`.
  - *Unconsumed `EVENT_FINISHED` on a root machine:* Exits the root HSM cleanly without flipping dispatch's return value to `consumed`.
- **Verification Harness:**
  - *Lifecycle & deferral fixture:* Root starts in `BTState A` with sibling `B` and guarded `A → B` on `EVENT_SUCCESS`. Task returns `RUNNING` on `dt = 0.25` (`elapsed = 0` during tick 1) and `SUCCESS` on `dt = 0.50` (`elapsed = 0.50` during tick 2, reset to `0` at exit). Assert `A` emits its `0.50` update signal, exits `A` (resetting the task to `FRESH` with no duplicate exit hook), enters `B`, emits `(B, A)`, and gives `B` **zero ticks** on that same frame.
  - *Boundary & regression checks:* Verify `RUNNING` dispatches no event; reject duplicate transition keys and wildcard self-targets; verify disabled root produces `FAILURE`; dispatch two valid events in one public update and confirm both return consumed while only the first target enters.

## Source & Licensing

- **Repository:** [https://github.com/limbonaut/limboai](https://github.com/limbonaut/limboai)
- **License:** MIT — permissive for open-source and commercial games, Godot GDExtension usage, and cross-engine ports.
