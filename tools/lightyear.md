---
title: Lightyear
tagline: Modular Rust multiplayer networking library with client prediction, lag-compensated hitboxes, budgeted reliable UDP, and Hermite snapshot sync.
kind: library
category: gameplay-physics
platforms:
  - rust
tags:
- netcode
- multiplayer
- client-prediction
- lag-compensation
- reliable-udp
- snapshot-sync
- rust
- bevy
license: Apache-2.0
repo_url: https://github.com/cBournhonesque/lightyear
demo_url: ""
image_url: ""
install_cmd: cargo add lightyear
author:
  github: cBournhonesque
  name: Charles Bournhonesque
  url: https://github.com/cBournhonesque
agent_prompt: |
  Integrate Lightyear or port specific netcode subsystems from https://github.com/cBournhonesque/lightyear into my multiplayer game project.
  1. Read the upstream README and Apache-2.0 LICENSE first.
  2. Ask which subsystem(s) I need (client prediction & visual correction, lag-compensated hitbox rewind, budgeted reliable UDP, or delta-compressed Hermite snapshot interpolation), and ask before adding crates/dependencies or modifying existing files.
  3. Inspect the corresponding upstream files:
     - Prediction: `crates/replication/prediction/src/rollback.rs` (`check_rollback`, `prepare_rollback`, `restore_state`, `run_rollback`), `predicted_history.rs` (`snap_to_confirmed_during_rollback`), and `correction.rs` (`FrameInterpolationHistory`, `update_correction`).
     - Lag comp: `crates/integration/avian/src/lag_compensation/history.rs` and `query.rs` (`sample_collider`, `cast_ray_predicate_with_sample`).
     - Transport: `crates/transport/transport/src/channel/send_reliable.rs`, `packet/priority_manager.rs`, `packet/packet_builder.rs`, `packet/header.rs`, and `channel/fragments/receive.rs`.
     - Snapshots: `crates/replication/replication/src/diff_history.rs`, `crates/core/core/src/confirmed_history.rs`, `crates/replication/interpolation/src/interpolate.rs`, `timeline.rs`, and `crates/integration/avian/src/types_3d.rs` (`hermite`, `hermite_quat`).
  4. Implement cleanly with explicit tick-indexed history states (present/removed/unknown) and strict separation between simulation state and rendered smoothing offsets.
  5. Run concrete automated tests for each ported module: visual-correction isolation (base 7, offset 8, output 11, next fixed read 10), exact `k-1` rollback snaps, lag-comp moving-box raycast without mutating live poses, MTU fragmentation + early resize, and out-of-order delta/Hermite reconstruction.
verify_note: Reviewed cBournhonesque/lightyear prediction, lag compensation, reliable UDP transport, and snapshot interpolation crates at commit 95ab999.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-cities
  - living-cities
  - netcode-multiplayer
search_terms:
  - game physics
  - gameplay systems
  - procedural cities
  - urban environments
  - multiplayer netcode
  - rollback sync
  - netcode
  - multiplayer
  - client prediction
  - lag compensation
technology:
  - Rust
  - TypeScript
threejs_integration: reference
related:
  - bevy-replicon
  - box2d
  - colyseus
  - geckos-io
---

> Open-source project by **[cBournhonesque](https://github.com/cBournhonesque)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Building responsive action multiplayer requires four tightly coordinated subsystems: immediate client-side prediction with visual error smoothing, server-side hitbox rewinding for fair hit detection, bandwidth-budgeted UDP packetization, and jitter-tolerant snapshot interpolation for remote entities. **Lightyear** implements all four in modular Rust crates designed around Bevy and Avian physics.

For Directed Games teams—whether building directly in Rust or using coding agents to port proven netcode algorithms into TypeScript/WebRTC DataChannels or WebTransport games—Lightyear is an exceptionally clear architectural blueprint. Its separation of tick-indexed history buffers, isolated presentation smoothing, AABB envelope proxies, and priority-weighted MTU packing prevents the classic netcode failure modes (visual offsets leaking into physics, stale floor lookups during rollback, or bursty traffic starving critical updates).

## Technical Architecture & Key Source Files

### Client Prediction, Rollback & Visual Correction

Lightyear decouples simulation truth from rendered poses even though both share the live component slot. Before fixed simulation ticks run, the frame-interpolation schedule restores the true fixed-tick state from `FrameInterpolationHistory`. When a server checkpoint completes and reveals a mismatch, the rollback pipeline snapshots the currently displayed visual pose, rewinds all participating entities to checkpoint `C`, replays saved inputs through local tick `T` (snapping snap-enabled components only on exact `k - 1` authoritative records), repairs the `(T - 1, T)` frame-history pair, and exponentially decays the visual delta measured against the freshly interpolated base—preventing interpolation gaps from causing double pops.

- Rollback scheduling, checkpoint selection, and replay orchestration: [`rollback.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/prediction/src/rollback.rs#L141-L180) (`RollbackSystems`), [`candidate_confirmed_tick`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/prediction/src/rollback.rs#L336-L372), [`check_rollback`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/prediction/src/rollback.rs#L565-L648), [`prepare_rollback` / `restore_state`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/prediction/src/rollback.rs#L889-L1070), and [`run_rollback`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/prediction/src/rollback.rs#L1148-L1229).
- History ring buffers & exact rollback snaps: [`predicted_history.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/prediction/src/predicted_history.rs#L47-L145) (`PredictionHistory`, `update_prediction_history`) and [`snap_to_confirmed_during_rollback`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/prediction/src/predicted_history.rs#L482-L645).
- Exponential error decay & physics cache restoration: [`correction.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/prediction/src/correction.rs#L53-L78) (`FrameInterpolationHistory`), [`create_visual_correction_erased` / `update_correction`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/prediction/src/correction.rs#L606-L840), [`CorrectionPolicy`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/prediction/src/correction.rs#L952-L1060), and Avian broad-phase restore in [`avian/src/rollback.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/integration/avian/src/rollback.rs#L212-L278).

### Server-Side Lag Compensation (Hitbox Envelope Proxies)

Instead of rewinding the entire physics world on every player shot, Lightyear attaches a child proxy collider to each tracked parent entity. After every physics step, the server records the parent's world pose and AABB (retaining 35 ticks by default), computes the componentwise union of all retained AABBs, and resizes the proxy box to wrap the full motion envelope. Incoming raycasts query the spatial index against marked proxies, filter the parent, look up the exact client view tick plus its successor record, lerp/slerp the historical pose, and ray-test the parent's local collider geometry without ever mutating live physics bodies.

- History tracking & proxy envelope updates: [`lag_compensation/history.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/integration/avian/src/lag_compensation/history.rs#L29-L230) (`max_collider_history_ticks`, `LagCompensationHistory`, `update_collision_layers`, `update_collider_history`).
- Historical pose sampling & exact ray intersections: [`lag_compensation/query.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/integration/avian/src/lag_compensation/query.rs#L48-L309) (`sample_collider`, `cast_ray_predicate_with_sample`, `exact_hit_data`, `sample_history`).

### Budgeted Reliable UDP Transport & Fragmentation

Pending messages across channels accumulate priority every pass (`basePriority * multiplier`) even during retransmission cooldowns, ensuring starved messages eventually surface. Eligible fragments and singles are sorted by weighted score, staged into MTU-bounded datagrams (13-byte header carrying packet type, wrapping 16-bit sequence, 16-bit ACK head, 32-bit ACK bitmask, and 32-bit simulation tick), and checked against a token-bucket bandwidth quota on final serialized size before committing send timestamps. Final-index fragments can piggyback trailing single messages from the same priority tier, while receivers validate bounds against a 16 MiB cap and resize partial buffers immediately upon seeing the final piece.

- Reliable queues, priority scoring & token-bucket quota: [`send_reliable.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/transport/transport/src/channel/send_reliable.rs#L55-L256) and [`priority_manager.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/transport/transport/src/packet/priority_manager.rs#L19-L216).
- Packet staging, 13-byte header & fragment reassembly: [`packet_builder.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/transport/transport/src/packet/packet_builder.rs#L43-L470), [`header.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/transport/transport/src/packet/header.rs#L23-L394), and [`fragments/receive.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/transport/transport/src/channel/fragments/receive.rs#L20-L282).

### Snapshot Interpolation & Delta Compression

Remote entities run on a delayed presentation timeline (`remoteEstimate - (max(5ms, 1.2 * sendInterval) + jitterMargin) / tickDuration`). Incoming delta ranges track wrapping 16-bit diff cursors separately from tick-sorted `ConfirmedHistory` entries, queuing out-of-order patches until their predecessor cursor materializes while holding history pruning whenever pending diffs wait. Rendering brackets the delayed presentation tick and evaluates cubic Hermite translation and velocity-scaled quaternion interpolation across the bracket duration.

- Cursor-tracked delta assembly & confirmed history: [`diff_history.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/replication/src/diff_history.rs#L21-L443) and [`confirmed_history.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/core/core/src/confirmed_history.rs#L146-L353).
- Delayed timeline & Hermite pose interpolation: [`interpolate.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/interpolation/src/interpolate.rs#L29-L307), [`timeline.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/replication/interpolation/src/timeline.rs#L49-L464), and [`types_3d.rs`](https://github.com/cBournhonesque/lightyear/blob/95ab999b288f4285a7ae53c7da85e67081534891/crates/integration/avian/src/types_3d.rs#L83-L209).

## Integration & Implementation Playbook

1. **Standardize Tick & Presence Semantics:** Label every recorded state by the integer fixed tick `k` that produced it (`1/60s` baseline), and distinguish three states in every history buffer: *unknown*, *explicitly removed*, and *present*. Keep simulation inputs, predicted histories, and confirmed snapshots strictly separated from render proxies.
2. **Wire Prediction & Error Decay:** Cap rollback depth (e.g., 32 ticks) and compare authoritative floor values at the latest globally completed checkpoint without pending diffs. On mismatch, save the displayed pose, restore all participating components, replay `C + 1 .. T` applying exact `k - 1` snaps (never floor lookups) before each step, and decay the offset against the newly interpolated base using `r = 0.5^(dt / 0.2)`.
3. **Add Hitbox Rewind Without Mutating Physics:** Maintain a 36-tick ring of `(tick, position, rotation, worldAABB)` per target collider, update its broad-phase union box after each solver step, and require an exact `(viewTick, nextRecord)` bracket—rejecting out-of-window queries rather than falling back to live geometry. When multiple proxies intersect, evaluate all candidates and pick the minimum exact hit distance deterministically.
4. **Configure Budgeted Transport & Snapshot Buffers:** Default to a 1,200-byte UDP payload MTU, 56,000 B/s rate with 2,400-byte burst, and `max(100ms, 1.5 * RTT)` retry cooldown. Debit bandwidth only after a packet passes MTU and queue checks; on the receive side, flush presence insertions/removals before applying Hermite interpolation so objects never blend across spawn or despawn ticks.

## Performance Budget, Trade-offs & Verification

- **Compute & Memory Budgets:**
  - *Prediction:* Checkpoint comparisons and restores scale as `O(N log(H + 1))`; `R` replay ticks add `R` fixed-step simulations plus `O(RN log(H + 1))` snap lookups (~79 KB for 100 scalar histories at 33 ticks).
  - *Lag Compensation:* Updating union AABBs costs `2dNH` comparisons per tick (`~2 KB` per 3D collider across 36 ticks at 56 bytes/record); fast-moving targets create looser envelopes, so monitor candidate-to-hit ratios.
  - *Transport & Snapshots:* Priority scheduling runs in `O(P + C log C)` per flush with at most 33 ACK IDs checked per incoming header; 1,000 atomic 64-byte pose streams across 8 slots occupy ~512 KB.
- **Common Pitfalls:** Applying rollback snaps at tick `k` instead of `k - 1` injects future state; letting corrected visual poses leak back into the next fixed tick causes silent physics drift; endpoint-only AABBs can miss mid-turn elongated shapes during lag-comp casts unless padded conservatively.
- **Verification Checklist:**
  - *Prediction Presentation:* Feed repaired fixed samples `4m` and `10m` (`alpha = 0.5`), saved visual `15m`, and `dt = 0.2s`; assert base `7m`, initial error `+8m`, rendered output `11m`, and next fixed-step restore `10m`.
  - *Lag Comp Raycast:* Test a `2×2` rectangle moving from `(4,0)` at tick `100` to `(8,0)` at tick `101`; at `f = 0.25`, a ray from `(0,0)` along `+X` must hit at distance `4`, normal `(-1,0)`, leaving live poses unchanged and returning empty if `maxDist = 3.5` or tick `101` lacks a successor.
  - *Transport & Delta Sync:* Verify a 100-byte message at MTU `64` (`F = 41`) splits into `64`, `63`, and `49`-byte datagrams (with a 5-byte trailing single), resizes early when fragment `2` arrives first, and verify Hermite midpoint `(0.5, 0, 0)` with `+X → -X` half-turn for a full-spin `2π rad/s` bracket.

## Source & Licensing

- **Repository:** [cBournhonesque/lightyear](https://github.com/cBournhonesque/lightyear)
- **License:** Apache-2.0 — permissive for commercial and indie games; retain upstream license and NOTICE notices when bundling or adapting code.
