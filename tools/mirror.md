---
title: Mirror Networking
tagline: Open-source C# networking library with ghosted rigidbody prediction, square/hex spatial interest grids, adaptive snapshot clocks, and dirty masks.
kind: library
category: gameplay-physics
platforms:
  - unity
tags:
- netcode
- multiplayer
- interest-management
- snapshot-sync
- state-replication
- client-prediction
- csharp
- unity
license: MIT
repo_url: https://github.com/MirrorNetworking/Mirror
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/MirrorNetworking/Mirror.git
author:
  github: MirrorNetworking
  name: Mirror Networking
  url: https://github.com/MirrorNetworking
agent_prompt: |
  Integrate Mirror Networking or port one of its core multiplayer subsystems from https://github.com/MirrorNetworking/Mirror into my game project.
  1. Read the upstream README and MIT LICENSE first.
  2. Ask which subsystem(s) I want (ghosted rigidbody prediction, square/hex spatial interest management, adaptive snapshot playback clock, or 64-bit dirty-mask state replication) and confirm my target stack (Unity/C# vs. TypeScript/Rust/Three.js port). Ask before adding packages or overwriting existing files.
  3. Inspect the matching upstream source files:
     - Prediction: `Assets/Mirror/Components/PredictedRigidbody/PredictedRigidbody.cs` (`CorrectHistory`, `OnReceivedState`, `UpdateGhosting`, `MoveTowardsCustom`) and `Assets/Mirror/Core/Prediction/Prediction.cs` (`Sample`, `rotationDelta`).
     - Interest: `Assets/Mirror/Components/InterestManagement/SpatialHashing/Grid2D.cs`, `HexGrid2D.cs` (`RoundToCell`), `SpatialHashingInterestManagement.cs`, `HexSpatialHash2DInterestManagement.cs`, and `Assets/Mirror/Core/InterestManagement.cs`.
     - Snapshot clock: `Assets/Mirror/Core/SnapshotInterpolation/SnapshotInterpolation.cs` (`Timescale`, `TimelineClamp`, `StepInterpolation`) and `NetworkClient_TimeInterpolation.cs`.
     - Replication: `Assets/Mirror/Editor/Weaver/Processors/SyncVarAttributeProcessor.cs`, `NetworkBehaviourProcessor.cs`, `Assets/Mirror/Core/NetworkBehaviour.cs`, and `NetworkIdentity.cs`.
  4. Keep simulation and visual transforms decoupled for rigidbody reconciliation, use double-precision sender/receiver time domains cleanly in snapshot clocks, and never clear dirty masks on spawn snapshots.
  5. Verify with targeted tests: rigidbody delta-replay fixture (`x = 0,2,5 → 4.5`, visual `4.125`), square vs. hex visibility sets at `range=30`, adaptive clock step (`S=0.125`, `P=9.5 → 9.5625`, `Q̂=42`), and dirty-mask spawn/delta wire bytes (`01 0A 05 08 00 00 00 05 07 00 00 00`).
verify_note: Reviewed MirrorNetworking/Mirror prediction, spatial interest hashing, adaptive snapshot clock, and SyncVar dirty-mask weaver at commit ff17fbd.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - weather-precipitation
  - wind-simulation
  - procedural-cities
  - living-cities
  - crowd-npcs
  - navmesh-pathfinding
search_terms:
  - game physics
  - gameplay systems
  - realistic weather
  - dynamic weather
  - procedural cities
  - urban environments
  - ambient NPCs
  - crowd simulation
  - multiplayer netcode
  - rollback sync
technology:
  - Unity
threejs_integration: reference
related:
  - behaviortree-cpp
  - gloot
  - goap
  - godot-steering-ai-framework
---

> Open-source project by **[MirrorNetworking](https://github.com/MirrorNetworking)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Multiplayer game engines solve four recurring problems at scale: keeping physics objects responsive on clients without full server-side rewind loops, filtering world updates so players only receive nearby entities, absorbing packet jitter smoothly on a shared interpolation clock, and packing sparse property edits into minimal byte payloads. **Mirror** is one of the most widely shipped open-source C# networking frameworks, and its source code isolates each of these mechanisms into focused, readable modules.

Whether you are shipping a Unity title directly on Mirror or having a coding agent port its algorithms into a browser WebSocket/WebTransport server and Three.js client, Mirror's spatial grids, adaptive EMA clock steering, and 64-bit dirty-mask codecs translate cleanly across languages and engines.

## Technical Architecture & Key Source Files

### Ghosted Rigidbody Reconciliation

Instead of stepping an entire physics scene backward on misprediction, Mirror records a bounded 32-entry history of absolute poses, velocities, and frame-to-frame deltas (`deltaRot = q_curr * inv(q_prev)`). When a server snapshot diverges past tolerance (`0.10 m` or `5°`), it shortens the first successor's vector/rotation deltas proportionally to the remaining time fraction, replays deltas forward to update the physics body, and lets a detached visual ghost smoothly follow (`min(1, 15 * dt)` position, `clamp(10 * dt, 0, 1)` slerp, snapping past `10×` collider diagonal).

- History recording, delta shortening & ghost transitions: [`PredictedRigidbody.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Components/PredictedRigidbody/PredictedRigidbody.cs#L38-L293) (`stateHistoryLimit`, `CreateGhosts`, `DestroyGhosts`), [`MoveTowardsCustom` / `UpdateGhosting`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Components/PredictedRigidbody/PredictedRigidbody.cs#L326-L473), and [`RecordState` / `OnReceivedState` / `CorrectHistory`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Components/PredictedRigidbody/PredictedRigidbody.cs#L555-L875).
- Interpolation & delta helpers: [`PredictionUtils.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Components/PredictedRigidbody/PredictionUtils.cs#L62-L428), [`RigidbodyState.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Components/PredictedRigidbody/RigidbodyState.cs#L8-L58), and [`Prediction.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Core/Prediction/Prediction.cs#L32-L192).

### Square & Hex Grid Spatial Interest Management

Mirror provides two planar (`XZ` or `XY`) cell-adjacency visibility managers that avoid expensive `O(E × C)` Euclidean distance sweeps: a periodically rebuilt **9-cell square hash** indexing connections, and an incrementally updated **7-cell pointy-top axial hex grid** (`±9000` flat-array bounds) indexing entities with movement thresholds and slower refresh cadence for static objects.

- Square grid & base observer reconciliation: [`SpatialHashingInterestManagement.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Components/InterestManagement/SpatialHashing/SpatialHashingInterestManagement.cs#L14-L141), [`Grid2D.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Components/InterestManagement/SpatialHashing/Grid2D.cs#L21-L102), and [`InterestManagement.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Core/InterestManagement.cs#L42-L139).
- Axial hex rounding & flat-array bucket indexing: [`HexGrid2D.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Components/InterestManagement/SpatialHashing/HexGrid2D.cs#L20-L111) (`neighborCellsBase`, `RoundToCell`) and [`HexSpatialHash2DInterestManagement.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Components/InterestManagement/SpatialHashing/HexSpatialHash2DInterestManagement.cs#L10-L350).

### Adaptive Snapshot Playback Clock

A single client-side playback clock buffers incoming `(senderTime R, receiverArrival A, senderScaledTime Q)` tuples in `float64` precision. Delivery-interval variance `σ` dynamically scales the buffer delay `D = S * ((S + σ) / S + tolerance)`, while a drift EMA steers playback timescale (`1 + catchup` / `1 - slowdown`) within `[R - 2D, R]` so every `NetworkTransform` consumer interpolates smoothly against one unified clock `P`.

- Adaptive EMA delay, clamping & stepping: [`SnapshotInterpolation.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Core/SnapshotInterpolation/SnapshotInterpolation.cs#L16-L364) (`Timescale`, `TimelineClamp`, `deliveryTimeEma`, `driftEma`, `Sample`, `StepInterpolation`) and [`SnapshotInterpolationSettings.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Core/SnapshotInterpolation/SnapshotInterpolationSettings.cs#L17-L68).
- Session integration & transform consumer: [`NetworkClient_TimeInterpolation.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Core/NetworkClient_TimeInterpolation.cs#L18-L160) and [`NetworkTransformBase.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Components/NetworkTransform/NetworkTransformBase.cs#L44-L293).

### Build-Time Dirty Masks & Entity State Replication

Mirror's IL weaver assigns up to 64 `SyncVar` bits per component in base-to-derived metadata order, rewrites ordinary field writes into change-detecting setters (leaving constructors raw), and generates paired base-first codecs. Spawn packets serialize full state without clearing dirty bits; delta broadcasts write a compressed component mask followed by per-layer 64-bit field masks and only the latest values of modified properties.

- Compile-time weaving & codec generation: [`SyncVarAttributeProcessor.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Editor/Weaver/Processors/SyncVarAttributeProcessor.cs#L10-L512), [`SyncVarAttributeAccessReplacer.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Editor/Weaver/Processors/SyncVarAttributeAccessReplacer.cs#L142-L212), and [`NetworkBehaviourProcessor.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Editor/Weaver/Processors/NetworkBehaviourProcessor.cs#L340-L750).
- Runtime dirty masks & component framing: [`NetworkBehaviour.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Core/NetworkBehaviour.cs#L32-L1200) and [`NetworkIdentity.cs`](https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17dd9229a9fb1e1ffd7ee58ce33e1f8/Assets/Mirror/Core/NetworkIdentity.cs#L213-L1199).

## Integration & Implementation Playbook

1. **Rigidbody Delta Replay:** Expose one stable gameplay handle to the active physics body while keeping visual rendering decoupled on a child/ghost transform. When porting `CorrectHistory`, overwrite exact-oldest timestamp matches in place rather than evicting before insertion so full 32-entry buffers never produce an invalid `-1` index.
2. **Spatial Interest Grids:** Choose square (`cellWidth = visRange / 2`, 9-cell stencil) for fast periodic connection indexing or axial hex (`a = visRange / 2`, cube-coordinate rounding with 7-cell stencil) for lower false-positive area. Reconcile observer add/remove diffs in a dedicated pass after spatial refreshes, always keeping a force-hidden entity visible to its owning connection.
3. **Shared Adaptive Clock:** Keep `R` (sender unscaled seconds), `A` (monotonic receiver seconds), and `Q` (sender scaled seconds) in `float64`—never subtract across clock domains. Replace or implement exponential mean/variance (`α = 2 / (N + 1)`) for jitter `σ`, clamp `P` to `[R - 2D, R]`, step `P += unscaledDt * rate` once per frame, and let transform buffers sample independently at `P` without extrapolating past endpoints.
4. **Dirty-Mask Replication:** Cap components and fields at 64 bits each, validate schema manifest versions at handshake, serialize full spawn snapshots before any deltas *without* clearing dirty bits, and clear component masks only after all recipient queues accept the serialized bytes.

## Performance Budget, Trade-offs & Verification

- **Memory & CPU Profile:**
  - *Rigidbody History:* 32 entries occupy **~3,840 bytes per predicted body**; worst-case replay executes 32 vector adds + quaternion multiplies. Remember that delta replay approximates trajectory without re-simulating new contacts or joints.
  - *Spatial Grids:* Square hashing runs `O(H + C + 9E)` per rebuild; hex bounds (`33 × 25 = 825` slots at default settings) cost ~6.6 KB of slot references plus per-connection sets.
  - *Clock & Dirty Masks:* 32 `float64` clock records take **768 bytes**; dirty bitmasks add **8–16 bytes per component** (`1–10` bytes per LEB128 varint mask on the wire).
- **Common Pitfalls:** In Mirror's `RemoveRange`, pruning while incrementing an index against a shrinking count leaves part of the old prefix behind (decide explicitly whether to preserve parity or erase the exact prefix); in `HexSpatialHash`, an entity leaving `±9000` retains stale bucket membership unless explicitly evicted; bypassed setters or clearing dirty bits on spawn cause silent state loss.
- **Verification Checklist:**
  - *Prediction:* Preload `t = 1, 1.125, 1.25 s` (`x = 0, 2, 5`, `vx = 4, 6, 7`); deliver server `t = 0.9375, dt = 0.0625` (`x = 0.5, vx = 8`) yielding bias time `1.0625` → recomputed final `x = 4.5, vx = 10` and visual follow `4 → 4.125` at `dt = 1/60 s`.
  - *Interest:* Place viewer at `(0,500,0)` and entities at `x = 15, 26, 52` (`range = 30`): square grid observes `{A}` only; hex grid observes `{A, B}` and omits `C`.
  - *Clock & Masks:* Verify `S = 0.125, σ = 0.0625, P = 9.5` + insert `(10, 30.1875, 48)` advances to `P = 9.5625, Q̂ = 42` after `0.0625 s`; verify base/derived fields `(health=10→8, ammo=4, charge=6→7)` emit exact delta hex `01 0A 05 08 00 00 00 05 07 00 00 00` and reject truncated frames cleanly.

## Source & Licensing

- **Repository:** [MirrorNetworking/Mirror](https://github.com/MirrorNetworking/Mirror)
- **License:** MIT — permissive for commercial and indie games; preserve the upstream copyright and license notice.
