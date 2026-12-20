---
title: WaveFunctionCollapse (3D City)
tagline: Infinite 3D voxel-tile city generator with 6-directional Wave Function Collapse, bitset domains, and exponential backtracking.
kind: library
category: level-design
platforms:
  - universal
tags:
  - wave-function-collapse
  - 3d-procgen
  - city-generation
  - chunk-streaming
  - backtracking
  - bitsets
  - unity
license: MIT
repo_url: https://github.com/marian42/wavefunctioncollapse
demo_url: ""
image_url: https://i.imgur.com/vL80izv.jpg
install_cmd: git clone https://github.com/marian42/wavefunctioncollapse.git
author:
  github: marian42
  name: Marian Kleineberg (marian42)
  url: https://github.com/marian42
agent_prompt: |
  Study or port marian42/wavefunctioncollapse's infinite 3D chunked Wave Function Collapse city generator into this game project.
  1. Read the upstream README and MIT LICENSE at https://github.com/marian42/wavefunctioncollapse first.
  2. Inspect the key source files: `Assets/Code/WaveFunctionCollapse/AbstractMap.cs` (`HISTORY_SIZE`, `FinishRemovalQueue`, `backtrackBarrier`, `createInitialModuleHealth`), `Assets/Code/WaveFunctionCollapse/Slot.cs` (`Collapsed`, `CollapseRandom`, `neighbor`, `AddModules`), `Assets/Code/WaveFunctionCollapse/InfiniteMap.cs` (`GetSlot`, `ApplyBoundaryConstraints`), `Assets/Code/WaveFunctionCollapse/ModuleSet.cs` (`Intersect`, `calculateEntropy`), and `Assets/Code/GenerateMapNearPlayer.cs` (`OnGenerateChunk`, `createChunk`, `generatorThread`).
  3. Ask before adding dependencies or overwriting files; confirm whether to integrate in Unity/C# or port the sparse 3D WFC solver + chunk streamer to TypeScript/WebWorker/Rust for Three.js/WebGPU.
  4. Preserve 6-directional opposite pairing `(d + 3) % 6`, column-template height constraints, bounded undo history with exponential backtrack doubling, single-owner solver state staged before publishing placements, and the all-ones final-word bitset mask fix for tile counts divisible by 64.
  5. Verify with deterministic fixtures: a 2-cell `+X` adjacent equality-only fixture (`weights [1, 3]`, roll `u=0.8`) must collapse cell A to tile `1`, narrow B to `{1}`, and cleanly undo both domains and counts; test range-radius caching vs. new allocation bounds, single-chunk-per-update delivery, and a 64-tile catalog with only tile `63` set.
verify_note: Reviewed marian42/wavefunctioncollapse 3D sparse slot solver, bitset domains, backtracking barrier, and background chunk streamer.
capabilities:
  - procedural-cities
  - level-design
  - dungeon-generation
search_terms:
  - Wave Function Collapse
  - procedural buildings
  - tile-based city dungeon generator
technology:
  - "C#"
  - Algorithms
threejs_integration: reference
related:
  - littlecity-io
  - threejs-procedural-dungeon
  - hauberk
  - workbench
---

> Open-source project by **[marian42](https://github.com/marian42)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Generating an *infinite* 3D modular city as the player explores requires more than classic 2D tile WFC: tiles stack vertically with sky/ground boundary rules, chunks must stream asynchronously around the player without stalling the render thread, and local dead ends need fast rollback without erasing already-built city blocks. **marian42/wavefunctioncollapse** demonstrates a clean, approachable 3D sparse-grid WFC architecture using packed 64-bit domain bitsets, 6-directional support counts, column boundary templates, and exponential backtracking over a bounded decision history.

For Directed Games builders crafting procedural towns, architectural skylines, or walkable modular worlds in Three.js/WebGPU (with a Web Worker running the solver) or Unity/Godot, this repository is a crisp reference for streaming 3D tile layouts around a moving camera.

## Technical Architecture & Key Source Files

The solver splits dense tile domains (`ModuleSet`), sparse per-cell state (`Slot`), propagation + undo history (`AbstractMap` / `InfiniteMap`), and player-driven chunk streaming (`GenerateMapNearPlayer`):

- **6-directional support counters & bitset propagation:** [`createInitialModuleHealth`](https://github.com/marian42/wavefunctioncollapse/blob/8750c537e6c8f95806ba709e2ae5d940fd51bff3/Assets/Code/WaveFunctionCollapse/AbstractMap.cs#L138-L194) builds a full-domain support table $H[d, b]$ counting how many tiles in neighbor direction $d$ permit candidate $b$ across opposite face $(d + 3) \bmod 6$. [`ModuleSet.cs`](https://github.com/marian42/wavefunctioncollapse/blob/8750c537e6c8f95806ba709e2ae5d940fd51bff3/Assets/Code/WaveFunctionCollapse/ModuleSet.cs#L147-L236) (`Intersect`, `calculateEntropy`) stores live tile possibilities in packed 64-bit words and caches Shannon entropy $\ln(W) - \frac{1}{W}\sum w \ln w$. When [`CollapseRandom`](https://github.com/marian42/wavefunctioncollapse/blob/8750c537e6c8f95806ba709e2ae5d940fd51bff3/Assets/Code/WaveFunctionCollapse/Slot.cs#L81-L112) or removal runs, [`Slot.cs`](https://github.com/marian42/wavefunctioncollapse/blob/8750c537e6c8f95806ba709e2ae5d940fd51bff3/Assets/Code/WaveFunctionCollapse/Slot.cs#L22-L205) (`Collapsed`, `neighbor`, `AddModules`) decrements neighbor counters and queues newly zeroed candidates into [`FinishRemovalQueue`](https://github.com/marian42/wavefunctioncollapse/blob/8750c537e6c8f95806ba709e2ae5d940fd51bff3/Assets/Code/WaveFunctionCollapse/AbstractMap.cs#L43-L76).
- **Bounded history & barrier-based exponential backtracking:** [`AbstractMap.cs`](https://github.com/marian42/wavefunctioncollapse/blob/8750c537e6c8f95806ba709e2ae5d940fd51bff3/Assets/Code/WaveFunctionCollapse/AbstractMap.cs#L8-L111) (`HISTORY_SIZE = 3000`, `backtrackBarrier`) logs every decision and its per-slot removed bitsets. On contradiction, pending removals clear and the solver rolls back—undoing `2` decisions whenever history has passed the previous high-water `backtrackBarrier`, or doubling the backtrack depth when stuck at the same barrier. Overflowing the 3,000-entry ring buffer "forgets" old slot domains/counters while keeping their chosen tiles immutable.
- **Column templates & radius-gated infinite streaming:** [`InfiniteMap.cs`](https://github.com/marian42/wavefunctioncollapse/blob/8750c537e6c8f95806ba709e2ae5d940fd51bff3/Assets/Code/WaveFunctionCollapse/InfiniteMap.cs#L8-L76) (`GetSlot`, `ApplyBoundaryConstraints`) pre-applies vertical floor/roof/layer connector rules to a 1×Height template column cloned on first slot allocation (rejecting *new* allocations beyond the active range radius while still serving already-cached slots). [`GenerateMapNearPlayer.cs`](https://github.com/marian42/wavefunctioncollapse/blob/8750c537e6c8f95806ba709e2ae5d940fd51bff3/Assets/Code/GenerateMapNearPlayer.cs#L11-L150) (`OnGenerateChunk`, `BuildAllSlots`, `createChunk`, `generatorThread`) scans nearest ungenerated 4×4 chunks (each cell = 2 world units, search range 30 units, allocation radius `C + 20 = 24` cells) on a background thread and dequeues at most one completed chunk per frame on the main thread.

## Integration & Implementation Playbook

1. **Author dense catalog & 6-directional compatibility tables:** Index all rotated tile variants densely (`0..P-1`) with positive finite weights, face connector tags, walkability predicates, and precomputed opposite-face compatibility lists for the six cardinal directions (`+X, -Y, +Z, -X, +Y, -Z` or matching `(d + 3) % 6` pairs).
2. **Precompute the height-layer template column:** Apply upward (`4`), downward (`1`), and horizontal boundary constraints to a single `0..Height-1` template column (supporting negative layer indexing via `+ Height`). Clone from this template whenever a new sparse slot enters range.
3. **Fix two subtle upstream edge cases in any port:**
   - *Exact-multiple-of-64 bitset mask:* When $P$ is a multiple of 64, use an all-ones (`~0ULL`) final-word mask rather than `(1ULL << (P % 64)) - 1` (which evaluates to `0` and silently hides the top 64 tiles).
   - *Staged placement commits:* Keep solver state single-owner (e.g., inside a Web Worker) and stage slot build records per chunk until collapse succeeds, so an undo never leaves stale build commands queued for the renderer.
4. **Normalize chunk ranking coordinates:** Snapshot player and map origin atomically before each background pass and add `mapOrigin` consistently when ranking candidate chunk centers `(chunk + 0.5) * S - 1`, adding a hard retry cap so unsolvable constraints fail cleanly without publishing half-built chunks.
5. **Throttle mesh instantiation on the render thread:** Dequeue at most one finished chunk per frame, batch static tiles by material (or pack into Three.js `InstancedMesh`/`BatchedMesh`), and notify gameplay/navmesh subscribers via `OnGenerateChunk`.

## Performance Budget, Trade-offs & Verification

- **Per-slot memory & scan budget:** Each resident non-forgotten slot stores `8 * ceil(P / 64) + 12 * P` raw bytes for its bitset domain and 6×`int16` directional counters (**1,552 bytes/slot** at `P = 128`). Each bitset removal scans 6 directions and updates one counter per compatible neighbor; default chunk scheduling checks at most 64 candidate chunk coordinates per pass.
- **Common pitfalls:** Skipped propagation at the allocation frontier can leave visual seams if newly allocated chunks border unpropagated slots—log rejected out-of-range neighbor lookups during tuning. Letting a singleton domain act as an already-collapsed slot breaks explicit choice/history invariants; keep `chosenTile` distinct from `domain.count == 1`.
- **Verification checks:**
  - *Two-slot `+X` propagation & undo fixture:* Two resident adjacent slots `A` and `B` (all other neighbors absent), tiles `0` and `1` allowing only themselves with weights `[1, 3]`, target `A` with roll `u = 0.8`. Roll `3.2` picks tile `1`, cascades `B`'s `-X` counter for `0` to `0`, leaving `A` chosen as `1` and `B` unchosen with domain `{1}`; undoing one decision must restore both domains to `{0, 1}`, unset both choices, and restore both edge counters to `1`.
  - *Range & delivery boundary tests:* With center `(0, 0, 0)`, radius `24`, `Height = 1`, verify new `(24, 0, 0)` allocates, new `(25, 0, 0)` rejects, previously cached `(25, 0, 0)` still returns, and `y = 1` rejects. Queue two completed chunks with three subscribers and verify one frame update pops one chunk and invokes all three subscribers once.
  - *64-tile bitset regression:* In a 64-tile catalog, set only tile `63` and assert the domain is non-empty with count `1`.

## Source & Licensing

- **Repository:** [marian42/wavefunctioncollapse](https://github.com/marian42/wavefunctioncollapse)
- **License:** MIT — permissive for commercial and indie games, both in Unity and as a blueprint for WebGPU/TypeScript/Rust city generators.
