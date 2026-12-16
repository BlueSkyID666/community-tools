---
title: Fluid HTN
tagline: Resumable total-order Hierarchical Task Network (HTN) AI planner with speculative rollback, pause continuations, and MTR screening.
kind: library
category: gameplay-physics
platforms:
  - unity
  - universal
tags:
  - htn
  - ai-planner
  - game-ai
  - npc-behavior
  - csharp
  - decision-making
  - gameplay
license: MIT
repo_url: https://github.com/ptrefall/fluid-hierarchical-task-network
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/ptrefall/fluid-hierarchical-task-network.git
author:
  github: ptrefall
  name: Pål Trefall
  url: https://github.com/ptrefall
agent_prompt: |
  Integrate ptrefall/fluid-hierarchical-task-network or port its resumable total-order HTN planner into this game's NPC/agent AI system.
  1. First read the upstream README and MIT LICENSE at https://github.com/ptrefall/fluid-hierarchical-task-network.
  2. Inspect the key source files: `Fluid-HTN/Contexts/BaseContext.cs` (`WorldStateChangeStack`, `SetState`, `TrimForExecution`), `Fluid-HTN/Tasks/CompoundTasks/Selector.cs` (`BeatsLastMTR`, `OnDecompose`, `MethodTraversalRecord`), `Fluid-HTN/Tasks/CompoundTasks/Sequence.cs` (`GetWorldStateChangeDepth`, `PausePlanTask`, `TrimToStackDepth`), `Fluid-HTN/Domain.cs` (`FindPlan`, `OnPausedPartialPlan`, `HasFoundSamePlan`), and `Fluid-HTN/Planners/Planner.cs` (`Tick`, `PrepareDirtyWorldStateForReplan`, `TryStartPrimitiveTaskOperator`, `TryTickPrimitiveTaskOperator`).
  3. Ask before adding dependencies or overwriting files; clarify whether to use the C# library directly (Unity/Godot/.NET) or port the compact byte-fact HTN engine to TypeScript/Rust/C++.
  4. Preserve speculative fact-stack checkpointing and rollback on sequence failure, separate `PlanOnly` vs. `PlanAndExecute` vs. `Permanent` effect semantics, Method Traversal Record (MTR) priority screening, and transactional rollback + inner-before-outer frame ordering on nested pauses.
  5. Verify with deterministic unit tests: run a root selector `[SetBad(Permanent x=9), Require8]` vs. `[Load(PlanAndExecute x=3), Pause, Use(Require3)]` from `x=0` asserting rollback, `Partial` queue `[Load]` with MTR `[1]`, and resumed `[Use]` after `Load` executes; test `Permanent` + `PlanOnly` commit boundary, MTR `[0,0,1]` beating `[0,1,0]` (and rejecting identical records), and nested inner pauses `[A, Pause, B, Pause, C] + D` executing `[A]`, `[B]`, `[C, D]`.
verify_note: Reviewed ptrefall/fluid-hierarchical-task-network BaseContext, Selector/Sequence decomposition, PausePlan continuations, and Planner tick lifecycle.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - dynamic-sky
  - atmospheric-scattering
  - ocean-water
  - fluid-simulation
  - foliage-vegetation
  - wind-simulation
search_terms:
  - game physics
  - gameplay systems
  - photorealistic sky
  - atmospheric scattering
  - realistic water
  - ocean waves
  - realistic vegetation
  - procedural foliage
  - procedural cities
  - urban environments
technology:
  - Unity
  - TypeScript
threejs_integration: reference
related:
  - joltphysics-js
  - threejs-conference
  - behaviortree-cpp
  - colyseus
---

> Open-source project by **[ptrefall](https://github.com/ptrefall)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Behavior trees get tangled fast when NPCs need multi-step goal reasoning ("find cover → reload → peek → suppress"), while classical GOAP planners struggle with designer-authored tactical structure and unpredictable search spikes. **Fluid HTN** is a clean, lightweight **total-order Hierarchical Task Network (HTN)** planner engineered for real-time games. It decomposes prioritized compound tasks into executable action queues using speculative world-state stacks (rolling back cleanly on failed branches), supports **partial planning with explicit pause points** so AI doesn't over-commit past uncertain future outcomes, and screens dirty-world replans via **Method Traversal Records (MTR)** so NPCs only interrupt their current plan for a strictly higher-priority branch.

For Directed Games creators building tactical enemies, squadmates, or reactive town NPCs in Unity/C# or porting a zero-dependency HTN planner into TypeScript/WebGPU games, Fluid HTN provides an unusually clear, deterministic architecture.

## Technical Architecture & Key Source Files

Fluid HTN splits speculative world state (`BaseContext`), compound decomposition (`Selector` / `Sequence`), resumable domain search (`Domain`), and action execution (`Planner`):

- **Speculative world-state stacks & effect scopes:** [`BaseContext.cs`](https://github.com/ptrefall/fluid-hierarchical-task-network/blob/c2b9fb718021404b48f91aa4c6a53e8746627f9e/Fluid-HTN/Contexts/BaseContext.cs#L13-L160) (`WorldStateChangeStack`, `SetState`, `TrimForExecution`) stores actual world facts as a dense byte array (`0–255`) paired with one stack of tagged speculative writes per fact. During planning, reads check the top of the change stack before falling back to actual facts; on plan acceptance (`Succeeded` or `Partial`), `TrimForExecution` commits only the newest `Permanent` write per fact and clears speculative stacks, while `PlanAndExecute` effects fire only when the action completes at runtime.
- **Sequence rollback & partial-plan pauses:** [`Sequence.cs`](https://github.com/ptrefall/fluid-hierarchical-task-network/blob/c2b9fb718021404b48f91aa4c6a53e8746627f9e/Fluid-HTN/Tasks/CompoundTasks/Sequence.cs#L55-L228) (`GetWorldStateChangeDepth`, `PausePlanTask`, `TrimToStackDepth`) snapshots all fact-stack depths at entry; if any child fails or rejects, it clears emitted actions and pops every fact stack back to the sequence-entry snapshot. Hitting a `PausePlanTask` returns the accumulated action prefix immediately as `Partial` and queues a continuation frame pointing to the next child index.
- **Selector MTR priority screening:** [`Selector.cs`](https://github.com/ptrefall/fluid-hierarchical-task-network/blob/c2b9fb718021404b48f91aa4c6a53e8746627f9e/Fluid-HTN/Tasks/CompoundTasks/Selector.cs#L47-L241) (`BeatsLastMTR`, `OnDecompose`, `MethodTraversalRecord`) tries children in priority order and records each chosen child index into the Method Traversal Record. During a dirty-world replan, if a proposed selector index is larger than the incumbent MTR entry at position $k$ (and no earlier entry already beat the incumbent with a smaller index), the branch prunes immediately (`Rejected`), avoiding useless low-priority decomposition work.
- **Resumable planning & operator lifecycle:** [`Domain.cs`](https://github.com/ptrefall/fluid-hierarchical-task-network/blob/c2b9fb718021404b48f91aa4c6a53e8746627f9e/Fluid-HTN/Domain.cs#L59-L358) (`FindPlan`, `OnPausedPartialPlan`, `HasFoundSamePlan`) resumes continuation frames once a partial action segment drains, falling back to a fresh root search if resumption fails. [`Planner.cs`](https://github.com/ptrefall/fluid-hierarchical-task-network/blob/c2b9fb718021404b48f91aa4c6a53e8746627f9e/Fluid-HTN/Planners/Planner.cs#L27-L520) (`Tick`, `PrepareDirtyWorldStateForReplan`, `TryStartPrimitiveTaskOperator`, `TryTickPrimitiveTaskOperator`, `IsExecutingConditionsValid`, `PlanAndExecute`) gates action entry/execution predicates, applies runtime effects on success, and aborts cleanly on operator failure.

## Integration & Implementation Playbook

1. **Model domain facts cleanly as indexed enums:** Keep all planner-visible state in a fixed-length byte array (e.g., `HasAmmo`, `InCover`, `TargetVisible`, `HealthTier`). Mark context dirty only when an external sensor or runtime effect actually changes a fact value.
2. **Keep predicates pure and route all writes through the context:** Never mutate gameplay objects inside decomposition predicates or `PlanOnly` effects. Distinguish `PlanOnly` (lookahead hints), `PlanAndExecute` (applied speculatively during planning and committed to real facts after the operator succeeds), and `Permanent` (committed on plan acceptance).
3. **Harden continuation frame ordering in custom ports:** Treat every candidate search and pause-resume attempt as a transaction over actions, fact stacks, MTR, and continuation frames. In a fresh TypeScript/Rust/C++ port, push newly paused *inner* continuation frames ahead of already-queued *outer* frames (a LIFO/stack or front-insertion rather than naive FIFO append) so nested pauses finish inner suffixes before outer siblings, and allocate context-owned output buffers instead of reusing scratch queues inside compound nodes.
4. **Disable immediate nested replan ticks during bring-up:** Fluid HTN's `allowImmediateReplanAndExecute` runs a nested follow-up tick when a queue empties or an operator fails. Turn this off during initial integration for deterministic, single-step frame traces, and expose MTR diffs + fact-stack depth logs in your AI debugger.

## Performance Budget, Trade-offs & Verification

- **Memory & decomposition cost:** With $W$ world facts and $D$ nested active sequences, depth checkpoints take just $4WD$ bytes (2 KiB for 64 facts × 8 depth). Sequence entry scans $W$ counters, rollback pops only writes pushed within that branch, and MTR screening compares at most the current selector depth—keeping per-agent planning in the low microseconds when domains stay compact.
- **Common pitfalls:** Missing rollback on a failed sequence leaks speculative writes into subsequent selector branches. Using pure FIFO queues for *nested* pauses runs outer actions before inner post-pause steps. Equal-length MTR checks reject identical records (including empty ones) so a dirty tick won't interrupt an already-identical plan; log both incumbent and candidate MTRs whenever a seemingly valid replan gets rejected.
- **Verification checks:**
  - *Rollback & pause-resume fixture:* Root selector with child `0 = [SetBad(Permanent x=9), Require(x==8)]` and child `1 = [Load(Require x==0, PlanAndExecute x=3), Pause, Use(Require x==3)]`, starting at `x = 0`. Child 0 fails `Require8` and rolls fact stack depth from `1` back to `0`; child 1 returns `Partial`, queue `[Load]`, MTR `[1]`, continuation at index `2`, and actual `x = 0`. After `Load` succeeds (`x = 3`), next tick resumes and returns `Succeeded`, queue `[Use]`, MTR `[1]`, no remaining frames.
  - *Effect scope boundary:* Predict `Permanent x = 4` then `PlanOnly x = 7` on one fact; planning reads must see `7`, while plan acceptance must commit actual `x = 4` and leave the stack empty.
  - *MTR & nested-pause checks:* Verify candidate MTR `[0, 0, 1]` beats incumbent `[0, 1, 0]` (later larger index does *not* prune because index 1 already won), while an identical MTR is rejected. For nested pauses `[A, Pause, B, Pause, C]` followed by outer `D`, assert emitted segments are `[A]`, `[B]`, `[C, D]` with each action executed once.

## Source & Licensing

- **Repository:** [ptrefall/fluid-hierarchical-task-network](https://github.com/ptrefall/fluid-hierarchical-task-network)
- **License:** MIT — permissive for commercial and indie games, both in C#/.NET and as a clean architectural blueprint for TypeScript/Rust/C++ AI ports.
