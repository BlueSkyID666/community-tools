---
title: GGPO (Good Game Peace Out)
tagline: Canonical C++ peer-to-peer rollback netcode SDK implementing predicted input queues, circular state snapshots, and earliest-mismatch deterministic replay.
kind: library
category: gameplay-physics
platforms:
  - cpp
tags:
  - rollback-netcode
  - multiplayer
  - netcode
  - cpp
  - deterministic
  - fighting-games
  - p2p
license: MIT
repo_url: https://github.com/pond3r/ggpo
demo_url: ""
image_url: https://repository-images.githubusercontent.com/212619879/5484b080-ea0c-11e9-8551-6ab900ecc2df
install_cmd: git clone https://github.com/pond3r/ggpo.git
author:
  github: pond3r
  name: Tony Cannon (pond3r)
  url: https://github.com/pond3r
agent_prompt: |
  Study `pond3r/ggpo` before modifying the user's project.
  1. Read the repository README and verify the MIT license terms.
  2. Inspect GGPO's input queue, snapshot synchronization, and P2P rollback driver:
     - `src/lib/ggpo/input_queue.cpp` (`Init`, `DiscardConfirmedFrames`, `GetInput`, `_prediction`, `AddInput`, `AddDelayedInputToQueue`, `AdvanceQueueHead`)
     - `src/lib/ggpo/sync.cpp` (`Init`, `AddLocalInput`, `SynchronizeInputs`, `AdjustSimulation`, `SaveCurrentFrame`, `CheckSimulationConsistency`)
     - `src/lib/ggpo/backends/p2p.cpp` (`MAX_PREDICTION_FRAMES`, `DoPoll`, `AddLocalInput`, `IncrementFrame`, `OnUdpProtocolPeerEvent`)
  3. Ask the user whether they want to integrate GGPO natively (C++) or port its rollback synchronization core into TypeScript/Rust/WASM (e.g., over WebRTC DataChannels for browser action games), and confirm before adding dependencies or overwriting files.
  4. Preserve exact rollback invariants: snapshot `S[F]` represents state *before* executing tick `F`, save frame `0` before stepping, separate input assembly (`SynchronizeInputs`) from earliest-mismatch correction (`CheckSimulationConsistency` / `AdjustSimulation`), reset prediction cursors without deleting actual inputs on rollback, enforce prediction barrier `F >= M && F - C >= M`, and suppress presentation/outbound resend/irreversible SFX during replay ticks.
  5. Verify with deterministic tests: start `x = 0` adding remote byte each tick, deliver remote tick `0 = 1`, step ticks `0..3` (`x = 4, F = 4`), then deliver `1 = 1` and `2 = 3`: assert rollback loads `S[2]` (`x = 2`), runs exactly 2 replay ticks (`actual 3`, `predicted 3`) to produce `x = 8` matching an all-actual `[1, 1, 3, 3]` run, and check delivering `3 = 3` triggers zero extra rollbacks.
verify_note: Reviewed pond3r/ggpo input_queue.cpp, sync.cpp, and backends/p2p.cpp rollback prediction and snapshot ring logic.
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
  - rollback netcode
  - multiplayer
  - netcode
  - cpp
technology:
  - C++
  - TypeScript
threejs_integration: reference
related:
  - bevy-replicon
  - box2d
  - colyseus
  - geckos-io
---

> Open-source project by **[pond3r](https://github.com/pond3r)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Waiting for remote player inputs every frame turns crisp action games, fighters, and arcade sports into molasses whenever latency spikes. **GGPO** (Tony Cannon's MIT-licensed rollback SDK) pioneered the technique that fixes this: run local inputs immediately with zero perceived lag, **predict** missing remote inputs, and whenever an actual packet contradicts a guess, silently snap back to an older state snapshot and fast-forward deterministically to the present frame.

For Directed Games builders shipping peer-to-peer action games—either natively in C++ or ported to TypeScript/Rust over WebRTC DataChannels—GGPO's core (`InputQueue`, `Sync`, `Peer2PeerBackend`) is the gold-standard reference for getting prediction windows, snapshot rings, and disconnect masks bug-free on the first try.

## Technical Architecture & Key Source Files

GGPO isolates transport polling from deterministic input prediction and state-ring replay across three core files:

- **Per-player predicted input queue** ([`InputQueue::Init`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/input_queue.cpp#L23-L45), [`DiscardConfirmedFrames`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/input_queue.cpp#L62-L102), [`GetInput`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/input_queue.cpp#L117-L149), [`_prediction`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/input_queue.cpp#L151-L181), [`AddInput`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/input_queue.cpp#L185-L214), [`AddDelayedInputToQueue`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/input_queue.cpp#L217-L266)): Serves retained actual bytes when present; otherwise holds neutral bytes (frame 0 / empty) or repeats the most recent actual input across speculative reads. On packet arrival, compares canonical payload bytes against the prediction cursor, latches *only* the earliest mismatch, and exits prediction once matching arrivals catch up to the latest requested frame. Supports optional fixed input delay (`f -> f + delay`).
- **Snapshot ring & replay engine** ([`Sync::Init`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/sync.cpp#L10-L44), [`AddLocalInput`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/sync.cpp#L47-L81), [`SynchronizeInputs`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/sync.cpp#L106-L141), [`AdjustSimulation`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/sync.cpp#L144-L195), [`SaveCurrentFrame`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/sync.cpp#L199-L241), [`CheckSimulationConsistency`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/sync.cpp#L245-L289)): Strictly separates `SynchronizeInputs` (packing `P × B` bytes + disconnect bitmask; asserts zero pending mismatch) from `CheckSimulationConsistency` (scanning all queues for the minimum mismatched tick, loading `S[minTick]`, clearing prediction cursors *without* discarding actual inputs, and invoking the advance callback synchronously up to the prior tick).
- **Prediction barrier & polling order** ([`MAX_PREDICTION_FRAMES`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/backends/p2p.cpp#L27-L50), [`DoPoll`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/backends/p2p.cpp#L102-L145), [`AddLocalInput`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/backends/p2p.cpp#L264-L304), [`IncrementFrame`](https://github.com/pond3r/ggpo/blob/7ddadef8546a7d99ff0b3530c6056bc8ee4b9c0a/src/lib/ggpo/backends/p2p.cpp#L312-L338)): Rejects local submission whenever `F >= M && F - C >= M` (confirmed watermark `C`, max prediction `M`), skips transport polling during active rollback replay, and discards confirmed inputs through `C - 1` capped at each queue's latest request.

## Integration & Implementation Playbook

1. **Make your simulation tick 100% pure and serializable:** Separate game state (including PRNG seeds, hitstop timers, and physics accumulators) from rendering and audio. Snapshot `S[F]` *always* captures state *before* applying tick `F`'s inputs—save `S[0]` before any tick runs, and after executing tick `F`, increment `F` and save `S[F + 1]`.
2. **Start with a crisp baseline configuration:** For a 2-player, 60 Hz browser or native port, start with `B = 1–4` input bytes per player, `M = 8` prediction frames, `0` fixed delay, `9` circular snapshot slots (with explicit slot validity checks so missing/evicted frames trigger an explicit resync error instead of silent corruption), and `32` actual-input slots per queue.
3. **Run the exact per-tick host sequence:** Drain incoming contiguous packets → run mismatch scan & rollback replay (`CheckSimulationConsistency`) → advance confirmed watermark `C` to the minimum contiguous actual tick across all players → attempt local input submission (if blocked by `F - C >= M`, keep polling without stepping) → assemble `P × B` inputs → step simulation → save `S[F + 1]`.
4. **Rewind ring write heads cleanly on restore:** When loading `S[target]`, reposition the snapshot ring write cursor immediately after `S[target]` so every replay tick overwrites the invalidated speculative timeline cleanly.
5. **Isolate presentation from replay ticks:** Never re-sample hardware controls, re-transmit local network packets, or spawn irreversible particles/sounds during rollback replay frames—render and diff audio only once the timeline catches up to `F`.

## Performance Budget, Trade-offs & Verification

- **Memory & CPU scaling:** Each rollback of depth `R` costs an `O(P)` mismatch scan, one snapshot restore, and `R` synchronous simulation ticks + snapshot saves + `P × B` input packs. With 64 KiB snapshots and 9 ring slots, memory overhead is **~576 KiB** plus 64 bytes for two 32-slot queues; a worst-case 8-frame rollback writes 512 KiB of snapshots inside one frame budget, so keep serializable game state compact and flat (typed arrays or POD structs).
- **Common pitfalls:** Calling `SynchronizeInputs` before running mismatch correction (triggers queue mismatch assertion); forgetting to serialize a hidden timer or PRNG causing silent divergence from all-actual runs; double-triggering audio or VFX during replay; and evicting needed snapshots when `ringCapacity < M + 1`.
- **Verification checks:**
  - *Core rollback fixture:* Let state `x = 0` add the remote byte each tick (local byte `0`). Receive remote tick `0 = 1`, step ticks `0..3` (`x = 4` at `F = 4`), then deliver `1 = 1` and `2 = 3`. Assert tick `1` matches, tick `2` latches mismatch, correction restores `S[2]` (`x = 2`), replays ticks `2` (actual `3`) and `3` (predicted `3`), lands at `x = 8` with `S[3] = 5, S[4] = 8` matching an all-actual `[1, 1, 3, 3]` run, and delivering `3 = 3` afterward triggers zero extra rollbacks.
  - *Multi-slot, barrier & disconnect checks:* With 3 players, inject mismatches at ticks `4` and `2` in distinct slots and verify a single restore to tick `2`; at `M = 8, C = 0`, confirm `F = 7` accepts local input while `F = 8` rejects without stepping; for a disconnected slot ending at frame `5`, confirm frame `5` reads its byte while frame `6` emits `0` and sets disconnect bit `i`.

## Source & Licensing

- **Repository:** [pond3r/ggpo](https://github.com/pond3r/ggpo)
- **License:** MIT — permissive for commercial and indie games with upstream copyright notice preserved.
