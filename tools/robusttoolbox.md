---
title: RobustToolbox
tagline: Multiplayer C# engine featuring chunked PVS interest management with moving-grid queries, LOD admission budgets, and ACK-tracked entity leaves.
kind: library
category: gameplay-physics
tags:
- interest-management
- pvs
- netcode
- multiplayer
- spatial-chunks
- entity-sync
- csharp
- sandbox-mmo
license: ""
repo_url: https://github.com/space-wizards/RobustToolbox
demo_url: https://spacestation14.com
image_url: ""
install_cmd: git clone https://github.com/space-wizards/RobustToolbox.git
author:
  github: space-wizards
  name: Space Wizards
  url: https://github.com/space-wizards
agent_prompt: |
  Study and adapt the chunked PVS interest-management and ACK-tracked delta/leave pipeline from https://github.com/space-wizards/RobustToolbox for my multiplayer server.
  1. Read the upstream README and check the repository's LICENSE file first (registry metadata here does not declare a license—verify upstream licensing terms before reusing code or prefer a clean-room port).
  2. Inspect `Robust.Server/GameStates/PvsSystem.Chunks.cs` (`GetVisibleChunks`, `ChunkIndicesEnumerator`, `GetSessionViewers`, `LastPvsLocation`, `AttachedChunkEntity`, `GridParentChanged`), `PvsSystem.ToSendSet.cs` (`LodCounts`, `EntityLastAcked`, `IsEnteringPvsRange`), `PvsSystem.GetStates.cs` (`GetEntityState`, `GetFullEntityState`), `PvsSystem.Ack.cs` (`PendingAcks`, `PreviouslySent`), and `PvsSystem.Leave.cs` (`CullingEnabled`, `MsgStateLeavePvs`).
  3. Ask before adding dependencies or modifying my server replication/session loop, and confirm my target language/stack.
  4. Preserve floor-based negative chunk indexing, moving-grid inverse-transform queries and clean-chunk center refreshes, per-tick new/enter admission budgets, per-entity ACK baselines for re-entering entities, and reliable leave messages that are distinct from authoritative deletion.
  5. Verify with the multi-tick fixture (`S=8, viewSize=8, range=4`, map `M` + entity `E` at `(-1,1)` → chunk `(-1,0)`): tick 10 full admission (`M, E`), tick 11 silent unchanged continuation, tick 12 eye move to `(18,2)` emitting reliable exit `{M, E}`, component edit to `9`, and tick 13 eye return re-entering from entity baseline `10` charging 2 enter / 0 new budget slots.
verify_note: Reviewed space-wizards/RobustToolbox chunked PVS, admission budgeting, ACK snapshots, and leave messaging in Robust.Server/GameStates at commit e534d8d.
---

> Open-source project by **[space-wizards](https://github.com/space-wizards)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Large sandbox multiplayer worlds—spaceships drifting across star maps, dense bases packed with thousands of interactive items, or multi-deck vessels—cannot naively stream every entity to every client. **RobustToolbox** (the open-source C# engine behind *Space Station 14*) implements a production-hardened **chunked Potentially Visible Set (PVS)** system that handles both static maps and moving local coordinate grids, throttles bursty entity-entry traffic with per-tick budgets, tracks per-entity client acknowledgments for bandwidth-light re-entry, and sends reliable PVS-leave notifications without conflating out-of-range culling with entity destruction.

For Directed Games teams building persistent worlds, co-op ships, or high-entity-count servers in C#, Rust, or TypeScript, RobustToolbox's PVS architecture shows exactly how to prevent bandwidth spikes and stale re-entry bugs when players move rapidly between rooms or grids.

## Technical Architecture & Key Source Files

RobustToolbox structures visibility and delta dispatch across five cleanly separated server modules:

- **Map & Moving-Grid Chunk Indexing:** [`PvsSystem.Chunks.cs`](https://github.com/space-wizards/RobustToolbox/blob/e534d8db0371f99f299939c67f198d15ed957d9e/Robust.Server/GameStates/PvsSystem.Chunks.cs#L89-L461) (`GetVisibleChunks`, `ChunkIndicesEnumerator`, `GetSessionViewers`, `CacheGlobalOverrides`, `LastPvsLocation`, `AttachedChunkEntity`, `GridParentChanged`) keys chunks by `(rootID, floor(localPos / S))`, unions each session's attached viewer and subscribed eyes, queries both map chunks and intersecting moving grids (inverse-transforming the view center into each grid's local frame), and refreshes transformed chunk centers even for clean chunks so moving grids stay prioritized accurately.
- **LOD Prefixes, Visibility Masks & Admission Budgets:** [`PvsSystem.ToSendSet.cs`](https://github.com/space-wizards/RobustToolbox/blob/e534d8db0371f99f299939c67f198d15ed957d9e/Robust.Server/GameStates/PvsSystem.ToSendSet.cs#L18-L235) (`LodCounts`, `EntityLastAcked`, `IsEnteringPvsRange`) admits map and grid root dependencies first, scans full chunk contents within Chebyshev distance `(viewSize + S) / 2` and only the `LodCounts[0]` priority prefix beyond it, enforces session visibility bitmasks, and caps fresh admissions per tick with separate `new` (never ACKed) and `enter` (re-entering) budgets.
- **Baseline-Aware Delta & Component Inventory Generation:** [`PvsSystem.GetStates.cs`](https://github.com/space-wizards/RobustToolbox/blob/e534d8db0371f99f299939c67f198d15ed957d9e/Robust.Server/GameStates/PvsSystem.GetStates.cs#L24-L129) (`GetEntityState`, `GetFullEntityState`) sends full state on explicit full requests, diffs re-entering entities against their own `EntityLastAcked` tick, diffs continuing entities against the session baseline (skipping unchanged records), and attaches an authoritative permitted component-ID inventory whenever a component was removed after the baseline.
- **Exact-Tick ACK Tracking & Reliable PVS Exits:** [`PvsSystem.Ack.cs`](https://github.com/space-wizards/RobustToolbox/blob/e534d8db0371f99f299939c67f198d15ed957d9e/Robust.Server/GameStates/PvsSystem.Ack.cs#L23-L145) (`PendingAcks`, `PreviouslySent`) stamps `EntityLastAcked` only for entity IDs stored in the exact acknowledged send snapshot (including overflow-slot handling). [`PvsSystem.Leave.cs`](https://github.com/space-wizards/RobustToolbox/blob/e534d8db0371f99f299939c67f198d15ed957d9e/Robust.Server/GameStates/PvsSystem.Leave.cs#L20-L83) (`CullingEnabled`, `MsgStateLeavePvs`) compares the prior sent set against each entity's `lastSeen` tick and emits reliable `ordinary` and `chunk-entity` leave lists.

## Integration & Implementation Playbook

1. **Index Entities With Floored Local Coordinates:** Partition every map and moving grid root by `floor(localPos / S)` (never integer truncation toward zero, which breaks across `0`). Keep chunks alive while they hold either direct members or an attached chunk entity, and re-associate grid chunks cleanly on reparenting.
2. **Refresh Moving Chunk Centers Every Tick:** After processing ACKs and freezing transforms for the tick, gather each session's viewer union, rebuild dirty chunk member lists once globally across sessions, and refresh world-space chunk centers for clean chunks on moving grids before sorting by Chebyshev distance.
3. **Separate Admission, Budgets & Baselines:** Track `lastSeen`, `entityLastAcked`, and `lastLeft` per `(session, entity)` plus a rolling history (e.g., 32 ticks) of exact admitted entity-ID snapshots (including unchanged entities). Charge `enter` (and `new` if `entityLastAcked == 0`) budgets only on fresh admissions (`baseline == 0 || lastSeen != T - 1`). Emit deltas strictly newer than the chosen baseline (`entityLastAcked` on re-entry, session baseline while continuing).
4. **Treat PVS Leave as Visibility-Only:** Emit reliable leave notifications containing `prevAdmitted - currAdmitted` tagged with tick `T`. On the client, ignore any leave message older than a newer admission for that entity ID, apply authoritative component inventories to prune removed components, and keep entity IDs generation-stable while any history references them.

## Performance Budget, Trade-offs & Verification

- **CPU & Per-Session History Memory:** Per-tick work scales as `O(V + D + K log K + E + C + A + P)` across chunk probes `V`, dirty rebuilds `D`, selected chunks `K`, scanned entities `E`, inspected components `C`, and ACK/previous snapshot sizes `A, P`. Retaining 32 snapshots of 1,000 8-byte entity IDs uses **256 KB per session** before hash-table overhead.
- **Common Pitfalls:**
  - *Origin seams:* Truncating negative coordinates instead of using `Math.floor` folds `(-S, 0)` into chunk `0`.
  - *Moving-grid pop-in:* Skipping world-center refreshes on clean chunks leaves moving ships prioritized at stale coordinates.
  - *False exits from budget exhaustion:* Rejecting a chunk's root entity or newly entering cluster due to exhausted `enter`/`new` limits can delay visibility—log budget rejections separately from range exits.
- **Verification Checklist:**
  - *Multi-Tick Entry / Exit / Re-Entry Fixture:* With `S = 8`, `viewSize = 8`, `range = 4`, place entity `E` at `(-1, 1)` on map `M` → chunk `(-1, 0)`, center `(-4, 4)`. At tick `10` with eye `(-2, 2)`, assert full admission of `M` then `E` (`new=2, enter=2`); ACK `10`; tick `11` emits no state records while keeping `{M, E}` admitted; tick `12` moves eye to `(18, 2)` emitting reliable exit `{M, E}` and mutates `E` to `9`; tick `13` restores eye without new ACKs, re-entering from baseline `10` (`new=0, enter=2`) and emitting `E`'s delta `9`.
  - *Edge & Protocol Checks:* Verify LOD threshold equality vs. `+ε`, negative-axis floor (`-0.01 → -1`, `0 → 0`), component-removal inventory emission, overflow-slot ACK ordering, and client retention when a stale leave arrives after a newer admission.

## Source & Licensing

- **Repository:** [space-wizards/RobustToolbox](https://github.com/space-wizards/RobustToolbox)
- **Live Game Built on RobustToolbox:** [spacestation14.com](https://spacestation14.com)
- **License:** Not declared in registry metadata — inspect the upstream repository's `LICENSE.TXT` / license files to verify redistribution and commercial usage terms before incorporating code.
