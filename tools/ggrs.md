---
title: GGRS
tagline: Request-driven peer-to-peer rollback netcode in Rust that predicts missing inputs, rewinds snapshots, and replays deterministic simulation steps.
kind: library
category: gameplay-physics
platforms:
  - rust
  - universal
tags:
- rollback-netcode
- ggpo
- multiplayer
- deterministic
- fighting-games
- rust
- wasm
- peer-to-peer
license: ""
repo_url: https://github.com/gschup/ggrs
demo_url: ""
image_url: ""
install_cmd: cargo add ggrs
author:
  github: gschup
  name: Georg Schuppe
  url: https://github.com/gschup
agent_prompt: |
  Integrate GGRS or port its request-driven rollback netcode planner from https://github.com/gschup/ggrs into my deterministic multiplayer game.
  1. Read the upstream README and check the repository license files (GGRS is typically dual-licensed MIT/Apache-2.0 upstream, though repo metadata here is unset—verify the exact LICENSE files in the repo first).
  2. Inspect `src/lib.rs` (`NULL_FRAME`, `GgrsRequest`, `InputPredictor`), `src/input_queue.rs` (`MAX_INPUT_DELAY`, `reset_prediction`, `discard_confirmed_frames`, `add_input_by_frame`), `src/sync_layer.rs` (`GameStateCell`, `SavedStates`, `load_frame`, `synchronized_inputs`), and `src/sessions/p2p_session.rs` (`advance_frame`, `handle_rollback_and_save`, `adjust_gamestate`, `sparse_saving`, `advance_lockstep_frame`).
  3. Ask before adding crates/dependencies or modifying my game loop, and confirm whether we are integrating GGRS directly (Rust/WASM) or porting the request-batch rollback planner to TypeScript/WebRTC.
  4. Keep simulation state strictly deterministic (including seeded PRNG) and isolate presentation/audio side effects from replayed ticks.
  5. Verify with the deterministic rollback fixture: `M=8`, dense saves, state `x += remoteInput`; confirmed frame 0 (`2`), predicted frames 1–2 (`2`), then deliver late frames 1–2 (`4`) at `C=3` and assert the exact request sequence `Load(1), Advance(1), Save(2, x=6), Advance(2), Save(3, x=10), Advance(3)` ending at frame `4, x=14`, plus sparse-save and `M=0` lockstep boundary tests.
verify_note: Reviewed gschup/ggrs input queue, sync layer, and P2P rollback request planner at commit 5ad0e63.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-cities
  - living-cities
  - destruction-fracture
  - netcode-multiplayer
search_terms:
  - game physics
  - gameplay systems
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - multiplayer netcode
  - rollback sync
  - rollback netcode
  - ggpo
technology:
  - Rust
  - TypeScript
  - WebAssembly
threejs_integration: ready
related:
  - netfox
  - bevy-replicon
  - box2d
  - colyseus
---

> Open-source project by **[gschup](https://github.com/gschup)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Fast-paced peer-to-peer games—fighting games, arena brawlers, co-op twin-stick shooters, and competitive sports—feel sluggish when forced to wait a full network round-trip before executing local button presses. **GGRS** is a Rust re-imagination of GGPO that decouples rollback netcode from any specific engine via an inverted **request-batch architecture**: rather than holding pointers into your game world, GGRS returns an ordered list of `Save`, `Load`, and `Advance` commands each tick so your simulation stays completely in control of memory, rendering, and WASM/browser portability.

For Directed Games developers building responsive P2P browser games (over WebRTC DataChannels + WASM or pure TypeScript ports), GGRS's clean separation between input ring buffers, `M + 1` snapshot cells, and dense vs. sparse checkpointing makes it straightforward to bolt deterministic rollback onto an existing fixed-timestep loop.

## Technical Architecture & Key Source Files

GGRS structures rollback across three tight layers—per-player input queues with latched mismatch detection, a circular snapshot buffer, and a session planner that emits ordered state commands:

- **Request Model & Input Predictors:** [`src/lib.rs`](https://github.com/gschup/ggrs/blob/5ad0e634f98ddb7dd80aff9329a4b454e8945b45/src/lib.rs#L148-L153) defines `NULL_FRAME` (`-1`), [`GgrsRequest`](https://github.com/gschup/ggrs/blob/5ad0e634f98ddb7dd80aff9329a4b454e8945b45/src/lib.rs#L309-L334) (`SaveGameState`, `LoadGameState`, `AdvanceFrame`), and [`InputPredictor`](https://github.com/gschup/ggrs/blob/5ad0e634f98ddb7dd80aff9329a4b454e8945b45/src/lib.rs#L587-L620) (repeat-previous or neutral-default prediction).
- **128-Entry Per-Player Input Rings:** [`src/input_queue.rs`](https://github.com/gschup/ggrs/blob/5ad0e634f98ddb7dd80aff9329a4b454e8945b45/src/input_queue.rs#L5-L283) maintains actual inputs alongside a prediction comparison cursor (`MAX_INPUT_DELAY = 127`, `reset_prediction`, `discard_confirmed_frames`, `add_input_by_frame`, `advance_queue_head`). When a sequential arrival contradicts the held speculative payload, the earliest mismatch frame is latched and further reads are blocked until the sync layer rewinds.
- **Circular Snapshot Store (`M + 1` Cells):** [`src/sync_layer.rs`](https://github.com/gschup/ggrs/blob/5ad0e634f98ddb7dd80aff9329a4b454e8945b45/src/sync_layer.rs#L14-L350) manages reusable `GameStateCell` handles indexed by `frame % (M + 1)` (`SavedStates`, `load_frame`, `synchronized_inputs`, `check_simulation_consistency`). Each snapshot `S[f]` represents complete simulation state *before* applying frame `f`.
- **P2P Session Planner & Dense/Sparse Checkpointing:** [`src/sessions/p2p_session.rs`](https://github.com/gschup/ggrs/blob/5ad0e634f98ddb7dd80aff9329a4b454e8945b45/src/sessions/p2p_session.rs#L195-L1239) drives polling (`poll_remote_clients`), input delay (`set_input_delay`), disconnect markers (`disconnect_player_at_frame`), pure lockstep fallback (`advance_lockstep_frame` when `M = 0`), and rollback replay planning (`advance_frame`, `handle_rollback_and_save`, `adjust_gamestate`, `sparse_saving`). Dense mode saves every frame for minimum replay depth; sparse mode trades extra replay steps to save only confirmed checkpoints when state serialization is expensive.

## Integration & Implementation Playbook

1. **Build a Deterministic Simulation Adapter:** Implement `save(frame, cell)`, `load(frame, cell)`, and `step(inputs[])` over all mutable gameplay state—including PRNG state, timers, and physics—while gating audio triggers, particles, and UI notifications so replayed frames never fire duplicate side effects.
2. **Track Input Delay & Speculative Prediction:** Maintain separate raw-submission and effective-frame indices (`target = raw + delay`, `delay <= 127`), filling forward gaps on delay increases with the previous input (or neutral default). Compare incoming sequential remote inputs against the latched speculative value via exact equality on a canonical bitmask/struct.
3. **Follow the Exact Frame Planning Sequence:** Each tick: poll network events → check running state and staged local inputs → propagate disconnect rewind markers (`lastLive + 1`) → repair any earliest mismatch `L` by loading `L` (dense) or the latest saved checkpoint `<= L` (sparse) and replaying `L .. C - 1` → prune confirmed queues at `K - 1` → register fresh local input → append a new `Advance` only if `C - K < M`.
4. **Consume Every Returned Batch Strictly in Order:** Even when hitting the prediction cap `M` (where no fresh `Advance` is appended), always execute the returned `Load`/`Save`/`Advance` repair requests rather than stepping the simulation independently. Start with `60 Hz`, `M = 8`, `delay = 0`, and dense saves before tuning sparse checkpoints or frame delay.

## Performance Budget, Trade-offs & Verification

- **Memory & Replay Cost:** For `P` players, snapshot size `S`, and input record size `I`, core payload memory is `(M + 1)S + 128PI` (at `M = 8`, `P = 2`, `S = 64 KiB`, `I = 8 B`, that is ~**578 KiB**). A dense rollback of depth `R` executes `1` load, `R` simulation steps, `RP` input reads, and `R` snapshot saves before the new frame.
- **Common Pitfalls:**
  - *Desync after rollback:* Missing a single piece of mutable state (e.g., an un-snapshotted RNG seed or unordered map iteration) causes irreversible divergence—compare per-frame state checksums against an all-confirmed trace.
  - *Duplicate sound/VFX bursts:* Triggering effects inside `step()` replays them on every rewind; defer or key audio/VFX by frame number.
  - *Stalling at prediction limit `M`:* Hitting `C - K >= M` is a normal flow-control pause, not an error—keep polling inbound packets until confirmation advances.
- **Verification Checklist:**
  - *Core Rollback Fixture:* Run dense mode (`M = 8`, `x += remoteInput`, local input `0`). Confirm frame `0` (`remote=2`), predict frames `1–2` (`remote=2`, so `S[1]=2`, live `x=6`). At `C=3`, deliver remote frames `1–2` as `4`: assert exact batch `Load(1), Advance(1), Save(2, x=6), Advance(2), Save(3, x=10), Advance(3)` yielding frame `4, x=14`.
  - *Zero-Mismatch & Cap Checks:* Verify matching late arrivals (`2, 2`) emit zero `Load` requests (`x = 8`); verify `M = 0` emits an empty batch while remote input is withheld and zero snapshots once supplied; verify sparse mode at `C = 4, lastSave = 0, M = 4, F = 2` loads `0`, replays `0–3`, and emits only `Save(2)` before replaying frame `2`.

## Source & Licensing

- **Repository:** [gschup/ggrs](https://github.com/gschup/ggrs)
- **License:** Not specified in the registry metadata — check the upstream repository's license files (e.g., `LICENSE-MIT` / `LICENSE-APACHE`) to verify exact commercial redistribution terms before shipping.
