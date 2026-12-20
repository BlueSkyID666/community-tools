---
title: CrashKonijn GOAP
tagline: Multi-threaded, jobified backward GOAP planner in C# that resolves goal-to-action chains with spatial distance costs.
kind: library
category: gameplay-physics
platforms:
  - unity
tags:
- goap
- ai-planner
- game-ai
- csharp
- unity-jobs
- pathfinding
- gameplay
license: Apache-2.0
repo_url: https://github.com/crashkonijn/GOAP
demo_url: ""
image_url: https://raw.githubusercontent.com/crashkonijn/GOAP/master/Package/Documentation/images/goap-viewer.png
install_cmd: git clone https://github.com/crashkonijn/GOAP.git
author:
  github: crashkonijn
  name: CrashKonijn
  url: https://github.com/crashkonijn
agent_prompt: |
  You are helping integrate CrashKonijn/GOAP (Unity/C#) or port its backward GOAP graph builder and jobified search resolver into this game project.

  1. First read the upstream README and Apache-2.0 license at https://github.com/crashkonijn/GOAP.
  2. Inspect these core C# source files and symbols:
     - Package/Runtime/CrashKonijn.Goap.Resolver/GraphBuilder.cs (`ConnectNodes`, `AreConflicting`)
     - Package/Runtime/CrashKonijn.Goap.Resolver/GraphResolverJob.cs (`NodeSorter`, `RunData`, `openList`, `AddConnections`, `GetDistanceCost`, `GetCheapestCostForCondition`)
     - Package/Runtime/CrashKonijn.Goap.Resolver/ResolveHandle.cs (`Schedule`, `Complete`)
     - Package/Runtime/CrashKonijn.Goap.Runtime/Classes/Runners/AgentTypeJobRunner.cs (`NoActionFound`, `FillBuilders`, `SetExecutable`, `MayResolve`)
  3. Ask the user before installing Unity packages, adding worker threads, or overwriting existing AI planners.
  4. Preserve the key contracts: prebuild immutable condition-to-producer adjacency tables once, filter already-satisfied goals before copying request snapshots into worker buffers, inherit downstream target positions when an action lacks its own, and validate request tokens before applying completed plans.
  5. Verify using a deterministic 2-action fixture (Goal `Done` cost 2 -> `Finish` cost 3 at (10,0,0) -> `Gather` cost 4 at (4,0,0), agent at origin, distance multiplier 0.5): assert exact P/G/H/F scores (`Finish`: P=5,G=10,H=4; `Gather`: P=12,G=14,H=0), output `[Gather, Finish]`, position inheritance when `Gather` has no position, dead-end pruning, and stale request cancellation cleanup.
verify_note: Reviewed crashkonijn/GOAP graph builder, Burst resolver job, resolve handles, and agent runner lifecycle.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-cities
  - living-cities
  - crowd-npcs
  - navmesh-pathfinding
  - destruction-fracture
search_terms:
  - game physics
  - gameplay systems
  - procedural cities
  - urban environments
  - ambient NPCs
  - crowd simulation
  - destructible environments
  - real-time fracture
  - goap
  - ai planner
technology:
  - Unity
  - TypeScript
threejs_integration: reference
related:
  - behaviortree-cpp
  - godot-steering-ai-framework
  - mirror
  - polyanya
---

> Open-source project by **[crashkonijn](https://github.com/crashkonijn)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Hard-coded state machines grow brittle as soon as NPCs juggle dozens of needs, tools, and spatial targets—gathering resources, crafting, eating, or taking cover. **CrashKonijn GOAP** is an Apache-2.0 **Goal-Oriented Action Planning** framework built for Unity Jobs/Burst that precompiles goal-and-action dependencies into flat integer adjacency arrays and runs asynchronous **backward A\*-style searches** per agent, factoring real 3D travel distance directly into plan costs.

Even outside Unity—for example, in a TypeScript/WebWorker simulation or Rust ECS game—CrashKonijn GOAP offers a pragmatic, data-oriented planner design: immutable pre-linked graphs, zero-allocation per-request snapshots, and clean separation between sensing, off-thread planning, and execution.

## Technical Architecture & Key Source Files

The codebase cleanly separates offline graph compilation, off-thread backward search, and main-thread lifecycle orchestration:

- **Pre-Linked Dependency Graph:** [`GraphBuilder.cs`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Resolver/GraphBuilder.cs#L16-L74) (`ConnectNodes`) indexes producers by effect key and consumers by condition key, recursing outward from goal roots to link every condition to compatible producers while filtering conflicts via [`AreConflicting`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Resolver/GraphBuilder.cs#L76-L128). At runtime, workers only read compact node-to-condition and condition-to-producer adjacency maps.
- **Jobified Backward Search:** [`GraphResolverJob.cs`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Resolver/GraphResolverJob.cs#L60-L114) (`RunData`, [`openList`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Resolver/GraphResolverJob.cs#L116-L145), [`NodeSorter`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Resolver/GraphResolverJob.cs#L9-L57)) searches backward from requested goals through conditions currently false in the agent's world snapshot until it pops an immediately executable action. Rather than using the repository's separate [`NativeHeap.cs`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Resolver/NativeHeap.cs#L343-L377), the job maintains a native hash map frontier keyed by node ID and sorts a copied slice by $G + H$ each step.
- **Distance-Weighted Costs & Heuristic:** Inside [`AddConnections`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Resolver/GraphResolverJob.cs#L147-L205), each producer inherits its downstream parent's 3D target position if it has none of its own. [`GetDistanceCost`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Resolver/GraphResolverJob.cs#L210-L256) scales Euclidean distance by the request's distance multiplier, setting path cost $P = P_{\text{parent}} + \text{cost} + D(\text{pos}_{\text{parent}}, \text{pos})$ and total $G = P + D(\text{agent}, \text{pos})$. [`GetCheapestCostForCondition`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Resolver/GraphResolverJob.cs#L258-L300) computes heuristic $H$ on insertion as the sum of minimum raw producer costs across unmet conditions.
- **Snapshot Runner & Async Handles:** [`AgentTypeJobRunner.cs`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Runtime/Classes/Runners/AgentTypeJobRunner.cs#L108-L160) (`FillBuilders`, [`SetExecutable`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Runtime/Classes/Runners/AgentTypeJobRunner.cs#L163-L210), [`MayResolve`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Runtime/Classes/Runners/AgentTypeJobRunner.cs#L212-L251), [`NoActionFound`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Runtime/Classes/Runners/AgentTypeJobRunner.cs#L41-L90)) senses global and local state, fills reusable builders, drops already-satisfied goals, and only then copies immutable arrays into [`ResolveHandle.cs`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Resolver/ResolveHandle.cs#L20-L51) (`Schedule` / [`Complete`](https://github.com/crashkonijn/GOAP/blob/7fb29cfe59dc61aa8cf1f69880d3ef95fc29126c/Package/Runtime/CrashKonijn.Goap.Resolver/ResolveHandle.cs#L54-L87)).

## Integration & Implementation Playbook

To integrate or port this planner into a C#, TypeScript, or Rust game architecture:

1. **Assign Stable Integer IDs & Flatten Adjacencies:** Compile your goal/action catalog once into dense integer IDs and CSR-style offset+index arrays for `node -> conditions` and `condition -> producers`. Keep the compiled graph alive longer than any in-flight worker job.
2. **Enforce the Sensing-to-Snapshot Order:** Update global sensors first; per agent, check if the active goal completed, then run local sensing into reusable builders, filter out satisfied goals, and copy booleans (conditions, enabled, executable), scalar costs, optional 3D target positions, and agent position into a request-owned buffer. Use an explicit validity bit for missing positions (upstream uses `float.MaxValue` triples).
3. **Run Backward Frontier Expansion:** Close every retained goal root and expand its unmet conditions to enabled, unclosed producers. Keep one frontier record per producer ID, updating only on strictly smaller $G$. On pop, if `executable` is true, immediately trace parent pointers to emit `[firstAction, ..., lastAction]` alongside the selected goal ID (no reversal required because you searched backward). Otherwise close the node and prune it if any unmet condition has zero producer links.
4. **Add Deterministic Tie-Breaking & Stale-Request Guards:** Start with a distance multiplier of `1.0` cost unit per world unit and add `nodeId` as a secondary sort key for deterministic tie-breaking. Tag every scheduled request with a generation token so completion disposes worker memory and discards plans if the agent changed state mid-flight.

## Performance Budget, Trade-offs & Verification

- **Memory & Search Cost:** Copying and sorting frontier slices costs $O(\sum k_i \log k_i)$ across iterations of size $k_i$, plus extra producer scans when evaluating $H$. With 32-bit IDs and floats, each search record fits in **32 bytes** (~32 KB for 1,000 frontier entries), and flattened adjacencies need 4 bytes per link/offset.
- **Important Planner Semantics & Risks:**
  - *Not a full forward world-state simulator:* The search tracks single-condition producer links rather than simulating full conjunctive effects along the chain. A returned chain guarantees its *first* action is executable now, not that every later action will remain valid without re-planning.
  - *Heuristic distortion from disabled actions:* Because `GetCheapestCostForCondition` scans all linked producers without filtering disabled ones (whose builders store cost `0`), zero-cost disabled actions can under-estimate $H$; audit raw costs and enabled flags when tuning priorities.
- **Verification Harness:**
  - *Two-step distance fixture:* Goal `Done` (cost 2, unmet `Done`) ← `Finish` (cost 3, pos `(10,0,0)`, enabled, unmet `Ready`) ← `Gather` (cost 4, pos `(4,0,0)`, enabled & executable). With agent at `(0,0,0)` and multiplier `0.5`, assert `Finish` (`P=5, G=10, H=4, F=14`), `Gather` (`P=12, G=14, H=0, F=14`), and output `[Gather, Finish]` for goal `Done`.
  - *Edge checks:* Strip `Gather`'s position and verify it inherits `(10,0,0)` (`P=9, G=14`); break the `Ready` link or disable `Gather` and expect empty output; mark `Done=true` and verify builders fill before filtering and worker start-goals are empty; bump the request token before `Complete()` and confirm buffers dispose without dispatching an action.

## Source & Licensing

- **Repository:** [https://github.com/crashkonijn/GOAP](https://github.com/crashkonijn/GOAP)
- **License:** Apache-2.0 — permissive for commercial and open-source games with patent grant and standard attribution/NOTICE preservation.
