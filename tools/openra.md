---
title: OpenRA
tagline: Open-source RTS engine featuring deterministic lockstep order batching with desync hash diagnostics and incrementally repaired hierarchical chunk pathfinding.
kind: library
category: gameplay-physics
tags:
- rts
- lockstep
- deterministic
- pathfinding
- hierarchical-astar
- desync-detection
- csharp
- multiplayer
license: GPL-3.0
repo_url: https://github.com/OpenRA/OpenRA
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/OpenRA/OpenRA.git
author:
  github: OpenRA
  name: OpenRA
  url: https://github.com/OpenRA
agent_prompt: |
  Study OpenRA's deterministic lockstep netcode or incremental hierarchical pathfinder from https://github.com/OpenRA/OpenRA and help me adapt the architecture for my strategy/tactics game.
  1. Read the upstream README and GPL-3.0 LICENSE carefully first! IMPORTANT: OpenRA is licensed under GPL-3.0—ask me whether my project is GPL-3.0 compatible or whether we should implement a clean-room version of the algorithms rather than copying GPL source code.
  2. Inspect the relevant upstream files:
     - Lockstep & desync diagnostics: `OpenRA.Game/Network/OrderManager.cs` (`TryTick`, `ProcessOrders`, `ReceiveSync`, `OutOfSync`), `Connection.cs` (`EchoConnection`, `ackFrame`), `SyncReport.cs` (`NumSyncReports`, `DumpSyncReport`, `VerifySyncAttribute`), and `World.cs` (`SharedRandom`, `WorldTick`, `SyncHash`).
     - Hierarchical pathfinding: `OpenRA.Mods.Common/Pathfinder/HierarchicalPathFinder.cs` (`GridSize`, `ExpandAll`, `AddAbstractEdges`, `RebuildDirtyGrids`, `RebuildDomains`, `FindPath`, `Heuristic`, `IntersectsLine`) and `PathSearch.cs` (`DefaultCostEstimator`, `heuristicWeightPercentage`).
  3. Ask before adding dependencies or overwriting existing simulation/pathfinding files.
  4. For lockstep, keep frame boundaries integer-indexed, validate all sender FIFO heads before mutating world state, hash actors/traits/effects/RNG in canonical order, and retain a 7-frame diagnostic ring. For pathfinding, partition grids into 10×10 chunks, update dirty chunks + touching neighbors, and use the coarse graph purely as an informed heuristic for cell-level A*.
  5. Verify with unit tests: run the 2-peer lockstep fixture (`interval=2`, frame-1 hash `34`, frame-2 hash `46` + defeat mask `2` flagging desync against `(46, 0)`) in opposite arrival orders, and test the `21×1` pathfinding strip (cost `160`, block/unblock `x=10`) plus an `11×11` diagonal chunk-corner crossing.
verify_note: Reviewed OpenRA/OpenRA deterministic lockstep OrderManager/SyncReport and HierarchicalPathFinder sources at commit b70cab2.
---

> Open-source project by **[OpenRA](https://github.com/OpenRA)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Real-time strategy, grand tactics, and factory-builder games frequently simulate thousands of autonomous units simultaneously—making full per-entity state replication prohibitively expensive while demanding crisp cross-map pathing across dynamically changing terrain and buildings. **OpenRA** (the open-source engine powering modern *Command & Conquer* / *Red Alert* / *Dune 2000* recreations) offers two battle-proven subsystems built for that exact scale: **deterministic lockstep order batching** with built-in desync forensics, and **incrementally repaired hierarchical chunk pathfinding**.

For Directed Games teams prototyping browser or native RTS/tactics titles, studying OpenRA's order-frame gates, 7-frame desync rings, and 10×10 chunk region graphs saves months of debugging subtle multiplayer divergence and pathfinding frame spikes. *(Note: OpenRA is GPL-3.0 licensed—treat it as an architectural study for clean-room reimplementation unless your game is also GPL-3.0.)*

## Technical Architecture & Key Source Files

### Deterministic Lockstep & Desync Diagnostics

OpenRA separates integer `localFrame` (simulation ticks) from `networkFrame` (command batches occurring every `interval` local ticks). At each network boundary, every non-bot client FIFO must be non-empty before advancing: orders are popped in canonical roster order, verified against the exact required frame, and applied identically on every peer. Immediately after applying orders, every peer computes a weighted 32-bit `SyncHash` over actors, synchronized traits, effects, and `SharedRandom`, paired with a 64-bit player defeat bitmask—stopping cleanly on the first tuple mismatch and dumping a 7-slot diagnostic snapshot ring to pinpoint the offending field.

- Boundary gates, order dispatch & sync-tuple checking: [`OrderManager.cs`](https://github.com/OpenRA/OpenRA/blob/b70cab2b43d831039b21528ac88f46180ae02b88/OpenRA.Game/Network/OrderManager.cs#L86-L332) (`OutOfSync`, `ReceiveSync`, `SuggestedTimestep`, `ProcessOrders`, `TryTick`).
- Relay/echo frame assignment & acknowledgment: [`Connection.cs`](https://github.com/OpenRA/OpenRA/blob/b70cab2b43d831039b21528ac88f46180ae02b88/OpenRA.Game/Network/Connection.cs#L42-L355) (`EchoConnection`, `queuedSyncPackets`, `ackFrame`).
- Deterministic world hashing & 7-frame diagnostic ring: [`World.cs`](https://github.com/OpenRA/OpenRA/blob/b70cab2b43d831039b21528ac88f46180ae02b88/OpenRA.Game/World.cs#L30-L627) (`actors`, `SharedRandom`, `WorldTick`, `SyncHash`, `OnClientDisconnected`) and [`SyncReport.cs`](https://github.com/OpenRA/OpenRA/blob/b70cab2b43d831039b21528ac88f46180ae02b88/OpenRA.Game/Network/SyncReport.cs#L23-L252) (`NumSyncReports`, `DumpSyncTrait`, `DumpSyncReport`, `VerifySyncAttribute`).

### Incrementally Rebuilt Hierarchical Region Pathfinding

OpenRA divides the cell grid into `10 × 10` chunks (`GridSize`), flood-filling each chunk-layer into passable connected regions and picking a representative cell nearest each region's XY bounding-box midpoint. Legal straight, diagonal, and interlayer steps across chunk borders form a compact coarse graph with connected-domain IDs for instant unreachable-target rejection. When terrain or immovable buildings change, only dirty chunks and their touching (including diagonal) neighbors rebuild adjacency. At query time, short local moves (`dist² < 400` on the same layer) try a bounded local search first; longer routes run a goal-rooted coarse search whose line-of-chunk-intersection lookahead supplies an informed heuristic `h` to cell-level A*—guiding the exact cell search without ever sacrificing cell-level legality.

- Chunk decomposition, dirty repair, domain labeling & hierarchical heuristic: [`HierarchicalPathFinder.cs`](https://github.com/OpenRA/OpenRA/blob/b70cab2b43d831039b21528ac88f46180ae02b88/OpenRA.Mods.Common/Pathfinder/HierarchicalPathFinder.cs#L97-L1270) (`GridSize`, `GridInfo`, `ExpandAll`, `AddAbstractEdges`, `AddAbstractCustomLayerEdges`, `RequireCostRefreshInCell`, `ActorIsBlocking`, `FindPath`, `CloseGridDistance`, `RebuildDirtyGrids`, `RebuildDomains`, `Heuristic`, `IntersectsLine`).
- Octile cost estimation & weighted A* relaxation: [`PathSearch.cs`](https://github.com/OpenRA/OpenRA/blob/b70cab2b43d831039b21528ac88f46180ae02b88/OpenRA.Mods.Common/Pathfinder/PathSearch.cs#L112-L380) and [`Locomotor.cs`](https://github.com/OpenRA/OpenRA/blob/b70cab2b43d831039b21528ac88f46180ae02b88/OpenRA.Mods.Common/Traits/World/Locomotor.cs#L165-L184).

## Integration & Implementation Playbook

1. **Lock Down Determinism Before Networking:** Use integer frame counters (never wall-clock floats), deterministic integer or fixed-point gameplay math, ascending entity-ID traversal, and a gameplay-only seeded PRNG isolated from audio/VFX draws.
2. **Enforce Atomic Frame-Boundary Consumption:** Seed each client's frame `1` with an empty batch and deliver commands sent on frame `f` for execution on `f + 1`. At each boundary (`localFrame % interval == 0`), verify *all* sender FIFO heads match `networkFrame` before mutating world state, traverse senders in ascending client ID, retire disconnected senders after the batch, and never fabricate missing batches when stalled.
3. **Compute & Compare Sync Tuples With a Diagnostic Ring:** Accumulate `H += n * (1 + actorID) * leafHash` over canonical actors/traits, `n * effectHash` over effects, plus `SharedRandom.Last` (incrementing ordinal `n` on every item) and pair `H` with the 64-bit defeat mask indexed by world-player slot. Retain the last 7 pre-mutation diagnostic snapshots so desyncs report the exact divergent field immediately.
4. **Build the 10×10 Chunk Hierarchy Safely:** Share one single cell/step legality predicate across region flood-fill, cross-chunk border probing, and final cell A*. When a chunk dirties, publish all updated chunk mappings first, then regenerate outgoing edges for the dirty chunk and its up-to-8 touching neighbors, and re-run domain labeling (`O(R + E)`). Fall back to flat cell Dijkstra whenever strict minimum-cost optimality is required or asymmetric one-way edges exist.

## Performance Budget, Trade-offs & Verification

- **Lockstep Overhead:** Each boundary executes `O(C + Q + S)` dispatch and hashing work (`25` boundaries/sec at `20 ms` step and `interval = 2`). A 7-slot diagnostic ring copying 1,000 8-byte fields consumes ~56 KB. Keep sync-frame comparison maps pruned in long matches so memory does not grow unbounded.
- **Pathfinding Repair Cost:** One `10 × 10` chunk-layer scans 100 cells and probes up to `4 × 10 × 3 = 120` border crossings; dirtying an interior chunk repairs adjacency for up to 9 chunks. Because coarse edge weights use octile distances between representatives rather than exact border-cell paths, tune `heuristicWeightPercentage` (start at `100%`) and verify detour ratios against flat Dijkstra.
- **Verification Checklist:**
  - *Lockstep Fixture:* Run a 2-peer relay (`interval = 2`, 1 actor ID `2` with base hash `7`, trait `x = 5` incrementing `+1`/step, effect hash `4`, RNG `11`): frame `1` yields `H = 34, mask = 0`; submitting a frame-1 command (`x += 2`, player `1` defeated) yields `H = 46, mask = 2` at frame `2`, and comparing `(46, 2)` vs `(46, 0)` must trigger desync despite equal hashes. Confirm identical results under reversed inter-peer arrival order and verify 7-slot ring eviction across frames `1–8`.
  - *Hierarchical Pathing Fixture:* On a passable `21 × 1` strip (`cost = 10`, source `(4, 0)`, target `(20, 0)`), verify representatives `x = 4, 14, 20`, 17-cell route with total cost `160`, domain-split failure when `x = 10` is blocked, and exact route recovery upon reopening. Also test an `11 × 11` diagonal crossing `(9, 9) ↔ (10, 10)` across chunk corners.

## Source & Licensing

- **Repository:** [OpenRA/OpenRA](https://github.com/OpenRA/OpenRA)
- **License:** GPL-3.0 — copyleft license; shipping OpenRA source directly requires GPL-3.0 compliance for derivative works. For proprietary or MIT/Apache games, use the repository as a technical reference and write a clean-room implementation.
