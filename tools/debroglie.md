---
title: DeBroglie
tagline: C# Wave Function Collapse library with reversible AC-4 constraint propagation, heap entropy tracking, and configurable backjumping.
kind: library
category: level-design
platforms:
  - universal
  - unity
tags:
  - wave-function-collapse
  - procgen
  - ac-4
  - backtracking
  - constraint-solver
  - level-generation
  - csharp
license: MIT
repo_url: https://github.com/BorisTheBrave/DeBroglie
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/BorisTheBrave/DeBroglie.git
author:
  github: BorisTheBrave
  name: BorisTheBrave
  url: https://github.com/BorisTheBrave
agent_prompt: |
  Integrate or port BorisTheBrave/DeBroglie's reversible AC-4 Wave Function Collapse solver into this game project.
  1. Read the repository README and MIT LICENSE at https://github.com/BorisTheBrave/DeBroglie first.
  2. Inspect the key solver files: `DeBroglie/Wfc/Ac4PatternModelConstraint.cs` (`Clear`, `DoSelect`, `UndoBan`, `PropagateBanCore`), `DeBroglie/Wfc/Wave.cs` (`RemovePossibility`), `DeBroglie/Wfc/WavePropagator.cs` (`InternalBan`, `RecordBacktrack`, `GetBackjump`, `DoBacktrack`, `ToTopoArray`), `DeBroglie/Wfc/IBacktrackPolicy.cs`, and `DeBroglie/Trackers/HeapEntropyTracker.cs` (`RecomputeEntropy`, `GetRandomIndex`).
  3. Ask before adding dependencies or overwriting existing project files, and clarify whether to reference the C# library directly (Unity/Godot/.NET) or port the topology-agnostic AC-4 engine to TypeScript/Rust/C++.
  4. Preserve strict reciprocity in forward/reverse adjacency tables, keep world-space placement inside a topology adapter rather than inside the wave state, and keep pending vs. processed ban events cleanly distinguished during rollback.
  5. Verify with deterministic unit tests: run a 2-cell equality-adjacency fixture with weights `[1, 3]` and draw `0.10` to verify propagation to `[{A}, {A}]` and exact counter restoration on undo, test masked/disconnected cells produce zero neighbor events, and verify 1-frame vs. 2-frame backjump ban semantics.
verify_note: Reviewed BorisTheBrave/DeBroglie AC-4 propagator, backtracking trail, and heap entropy tracker.
capabilities:
  - level-design
  - procedural-cities
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
  - living-cities
search_terms:
  - level design
  - procedural worlds
  - realistic weather
  - dynamic weather
  - realistic water
  - ocean waves
  - procedural cities
  - urban environments
  - wave function collapse
  - procgen
technology:
  - Unity
  - TypeScript
threejs_integration: reference
related:
  - ldtk
  - material-maker
  - tone-js
  - tiled
---

> Open-source project by **[BorisTheBrave](https://github.com/BorisTheBrave)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Vanilla Wave Function Collapse implementations often restart the entire grid from scratch on every contradiction—fine for 16×16 pixel sprites, painful for large dungeon rooms, village blocks, or constrained architectural modules. **DeBroglie** solves this with a production-grade **reversible AC-4 arc-consistency propagator**, incremental Shannon entropy tracking, and pluggable backtracking/backjumping policies that unwind dead ends without throwing away valid regions.

For Directed Games creators assembling modular level layouts, stylized towns, or tile-constrained puzzles in **Directed Workbench** or browser-based TypeScript/WebGPU games, DeBroglie cleanly decouples topology (2D grids, hex boards, 3D volumes, arbitrary graphs) from constraint propagation—making it an ideal blueprint for deterministic, backtrack-capable procedural level generation.

## Technical Architecture & Key Source Files

DeBroglie separates the domain bitset (`Wave`), support-count constraint propagation (`Ac4PatternModelConstraint`), search orchestration (`WavePropagator`), and cell selection (`HeapEntropyTracker`).

- **AC-4 support counters & ban propagation:** [`Ac4PatternModelConstraint.cs`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/Ac4PatternModelConstraint.cs#L61-L117) (`Clear`) allocates an integer support counter per `(cell, pattern, direction)` tuple seeded from each edge's allowed neighbor list. When a pattern is banned via [`InternalBan`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/WavePropagator.cs#L128-L177) and [`RemovePossibility`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/Wave.cs#L27-L68), its counters shift down by pattern count $P$ to mark it banned and push a LIFO event. [`PropagateBanCore`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/Ac4PatternModelConstraint.cs#L203-L245) walks outgoing moves and decrements each neighbor's reverse-direction support counter; any live counter hitting zero enqueues a cascade ban, while an empty cell domain flags a contradiction. (Note: [`DoSelect`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/Ac4PatternModelConstraint.cs#L119-L145) and [`PropagateSelectCore`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/Ac4PatternModelConstraint.cs#L246-L276) implement a fast single-pattern selection shortcut, though ordinary bans should be used when full undo symmetry is required.)
- **Reversible trail & patience backjumping:** [`RecordBacktrack`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/WavePropagator.cs#L390-L417), [`GetBackjump`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/WavePropagator.cs#L419-L469), and [`DoBacktrack`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/WavePropagator.cs#L472-L494) checkpoint decision frames so [`UndoBan`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/Ac4PatternModelConstraint.cs#L147-L201) can restore domains and counters in reverse order—cancelling unapplied pending events on the stack while inverting only processed decrements. [`IBacktrackPolicy.cs`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/IBacktrackPolicy.cs#L55-L127) implements exponentially spaced patience levels (`4 * 2^k` jump depth after `10 * 2^k` stalls) to escape deep thrashing.
- **Shannon entropy selection:** [`HeapEntropyTracker.cs`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Trackers/HeapEntropyTracker.cs#L62-L226) (`Tiebreaker`, `GetRandomIndex`, `RecomputeEntropy`) maintains $H = \ln(S) - T/S$ (where $S = \sum w_i$, $T = \sum w_i \ln w_i$) with tiny per-reset random jitter (`U * 1e-10`) and lazy heap rebuilds when over half the indices change. Final resolved IDs export via [`ToTopoArray`](https://github.com/BorisTheBrave/DeBroglie/blob/27b37fa7a54f7c532b52634622f36eddd2a3c7da/DeBroglie/Wfc/WavePropagator.cs#L528-L555) (`-1` undecided, `-2` contradiction).

## Integration & Implementation Playbook

1. **Enforce strict adjacency reciprocity up front:** Represent cells, patterns, directions, and edge labels as dense integers. Before solving, validate that whenever moving from cell $i \to j$ with edge label $e$ allows pattern $q$ next to $p$, the reverse move's label lists $p$ for $q$, with zero duplicate entries.
2. **Keep topology separate from solver memory:** Map active-cell masks and world transforms in an outer adapter. Masked cells and missing boundary edges impose no constraints and stay out of observation picks.
3. **Unify selection and edits through a single ban trail:** In a clean TypeScript/Rust/C++ port, seed all existing arc counters before firing root zero-support bans, and route both solver observations and user/quest-pinned edits through one ban queue that marks each trail entry `pending` until its outgoing decrements complete.
4. **Track decision checkpoints and jump semantics:** Save the trail length before each observation choice. On single-frame unwind, ban the failed `(cell, pattern)` pair (unless unwinding a manual marker); on multi-frame backjumps, pop frames without banning the intermediate choices. Add an explicit stop condition when history is empty or a policy returns `<= 0`.
5. **Resolve game assets at the output boundary:** Run a deterministic lowest-entropy scan (or heap) with seeded weighted draws until every active cell collapses, then map integer pattern IDs to modular meshes, colliders, or navmesh tiles only after propagation settles.

## Performance Budget, Trade-offs & Verification

- **Memory & work scaling:** With $N$ cells, $P$ patterns, and $D$ directions, 32-bit AC-4 counters take $4NPD$ bytes (e.g., 10,000 cells × 64 patterns × 4 directions ≈ 10.24 MB), plus roughly $NP/8 + 4N$ bytes for packed bitsets and live counts. Each processed ban touches $D$ slots and decrements one counter per compatible neighbor entry; undo replays only processed bans.
- **Common pitfalls:** Asymmetric adjacency tables or duplicate entries trigger phantom contradictions. Undoing a *pending* ban as if it were already processed corrupts neighbor support counts—always snapshot and compare against a fresh recount during bring-up. Remember that in DeBroglie's default `Clear`, an early zero-support break leaves later direction slots unseeded at `-P` instead of `count - P`; a fresh port that seeds all arcs before root bans avoids signed-slot surprises.
- **Verification checks:**
  - *Propagation & undo fixture:* Two reciprocal cells with patterns `{A, B}`, equality-only adjacency, weights `[1, 3]`, and draw `0.10` (index tie-break) must collapse cell 0 to `A`, cascade cell 1 to `{A}`, and upon undo restore both domains to `{A, B}`, all four raw counters to `1`, and an empty work stack.
  - *Mixed pending/processed rollback:* Trigger a contradiction while one ban event is processed and another is still queued, unwind to checkpoint, and verify zero inverse decrements occur for the unapplied event.
  - *Boundary & backjump checks:* Mask cell 1 (or remove moves) and confirm choosing `A` at cell 0 emits no neighbor events; test jump depths 1 vs. 2 to confirm only depth 1 rejects the popped choice.

## Source & Licensing

- **Repository:** [BorisTheBrave/DeBroglie](https://github.com/BorisTheBrave/DeBroglie)
- **License:** MIT — permissive for indie and commercial games, both as a NuGet/C# library and as an algorithmic reference for custom ports.
