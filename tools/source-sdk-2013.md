---
title: Source SDK 2013
tagline: Valve's reference C++ multiplayer engine featuring authoritative server-side lag compensation with interpolated player hitbox history rewind.
kind: library
category: gameplay-physics
tags:
  - lag-compensation
  - netcode
  - multiplayer
  - fps
  - hitbox-rewind
  - cpp
  - server-authoritative
license: ""
repo_url: https://github.com/ValveSoftware/source-sdk-2013
demo_url: https://developer.valvesoftware.com/wiki/SDK2013_GettingStarted
image_url: ""
install_cmd: git clone https://github.com/ValveSoftware/source-sdk-2013.git
author:
  github: ValveSoftware
  name: Valve Software
  url: https://github.com/ValveSoftware
agent_prompt: |
  Study `ValveSoftware/source-sdk-2013` before modifying files in the user's project.
  1. Read the repository README and **verify Valve's Source SDK 2013 license terms** carefully—do NOT copy proprietary SDK code into non-Source commercial games; use this repository strictly as an architectural reference when building clean-room implementations for Three.js, Rust, or custom servers.
  2. Inspect server-side hitbox rewind in `src/game/server/player_lagcompensation.cpp`:
     - `sv_maxunlag`, `m_flPoseParameters`, `RestorePlayerTo`, `ClearHistory`, `flDeadtime`, `GetSimulationTime`, `StartLagCompensation`, `WantsLagCompensationOnEntity`, `BacktrackPlayer`, `prevRecord`, `sv_unlag_fixstuck`, `LC_ANIMATION_CHANGED`, `interpolationAllowed`, `InvalidateBoneCache`, `FinishLagCompensation`, `LC_ORIGIN_CHANGED`, `restoreSimulationTime`
  3. Ask the user what server language/engine (TypeScript/Node, Rust, C++, Go) and collision system they are building lag compensation for, and confirm before creating files or adding dependencies.
  4. Preserve key rewind invariants in a clean-room port: per-slot newest-first history deques recording only advancing simulation timestamps, latency+interp tick clamping (`0.2 s` anomaly cap against `sv_maxunlag`), teleport (`> 64` horizontal units) and dead-sample bailouts, bracketing transform/hull/wrapped-phase animation interpolation (keeping poses from the older record, never extrapolating), bone-cache invalidation before hit queries, and guaranteed paired finish/restore that preserves valid command-time knockback (`< 64` units) via swept restore (`0.95 * fraction`).
  5. Verify with deterministic checks: at 64 Hz (`S=656, C=646, interp=2, latency=10 → t=10.0625 s`), rewind midpoint `f=0.5` between records at `10.0` and `10.125 s` (`x: 0..8, yaw: 0..16, maxZ: 48..64, phase: 0.875..0.125, pose: 0.25..0.75`) → assert `x=4, yaw=8, maxZ=56, wrapped phase=0, pose=0.25, overlay weight=0.5`; shift target to `x=5` during command and assert clear finish restores `x=13`; check 65-unit teleport cancel, dead-sample cancel, and `47.5%` blocked-restore sweep.
verify_note: Reviewed ValveSoftware/source-sdk-2013 src/game/server/player_lagcompensation.cpp; upstream license requires manual verification before reuse.
---

> Open-source project by **[ValveSoftware](https://github.com/ValveSoftware)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

In server-authoritative multiplayer shooters and action games, clients see remote players slightly in the past due to network RTT plus interpolation buffering. Without server-side compensation, players have to lead hitscan shots into empty air ahead of running targets—making combat feel broken at anything above 30 ms ping.

**Valve's Source SDK 2013** contains one of the most influential netcode implementations in game history: **`player_lagcompensation.cpp`**, which records per-player server state histories, temporarily rewinds eligible targets to the exact effective time of an incoming player command, runs authoritative hit/hitbox collision queries, and cleanly restores live state (while preserving any knockback or displacement applied during the command). For Directed Games builders engineering custom browser/WebRTC/UDP authoritative servers, studying this exact contract prevents subtle hitbox desyncs, teleport exploits, and stuck-player bugs.

## Technical Architecture & Key Source Files

Everything lives in a compact, self-contained C++ manager in [`src/game/server/player_lagcompensation.cpp`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L20-L50):

- **Rolling history capture & integer pruning** ([`sv_maxunlag`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L20-L50), [`m_flPoseParameters`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L110-L126), [`ClearHistory`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L185-L235), [`flDeadtime`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L245-L302), [`GetSimulationTime`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L304-L341)): Maintains one newest-first deque per player slot storing simulation timestamp, alive flag, local origin/angles, scaled hull bounds, master animation sequence/cycle, pose parameters, and animation overlays. Prunes tails strictly older than `int(now - sv_maxunlag)` (default `1.0 s`, truncated toward zero) and appends a new snapshot only when the player's simulation timestamp advances.
- **Session gating & effective-tick clamping** ([`StartLagCompensation`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L345-L377), [`WantsLagCompensationOnEntity`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L379-L437)): Gates rewind on multiplayer mode, server/client opt-in, and non-bot/non-observer requesters. Computes effective tick `k = commandTick - interpTicks` and clamps anomalies (`|q - T(serverTick - k)| > 0.2 s` falls back to `serverTick - ticks(q)` where `q = clamp(outgoingLatency + interpDelay, 0, sv_maxunlag)`).
- **Discontinuity checks, interpolation & bone flush** ([`BacktrackPlayer`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L440-L494), [`prevRecord`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L508-L538), [`sv_unlag_fixstuck`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L540-L597), [`LC_ANIMATION_CHANGED`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L599-L646), [`interpolationAllowed`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L648-L692), [`InvalidateBoneCache`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L695-L750)): Scans newest to oldest, aborting rewind for any target traversing a dead record or a horizontal jump strictly exceeding `64` units. Brackets `t` between `(t0, t1)` without extrapolation, blends origin/angles/hull and wrapped `[0, 1)` animation phases (keeping poses from the older record), applies angles → hull → origin in order so spatial partitioning sees updated bounds, and flushes cached bone matrices so limb hitboxes rebuild cleanly.
- **Conditional live restoration** ([`RestorePlayerTo`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L137-L176), [`FinishLagCompensation`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L756-L800), [`LC_ORIGIN_CHANGED`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L802-L839), [`restoreSimulationTime`](https://github.com/ValveSoftware/source-sdk-2013/blob/80092f45d567dd680e798f1f9245e719f5fe2155/src/game/server/player_lagcompensation.cpp#L840-L873)): Always pairs with `StartLagCompensation`, restores hull/angles only if unchanged during the command, restores animation and simulation timestamp, and carries over small command-time knockback (`horizontalDelta < 64`) onto the saved live origin—sweeping at `0.95 * fraction` if the destination is obstructed.

## Integration & Implementation Playbook

1. **Snapshot only live advancing state:** Run capture strictly after entity simulation (never during an active rewind). Skip duplicating heads when a player's simulation timestamp did not advance, clear vacant slots during capture, and tag records with an entity generation ID in a clean-room port so respawning/reconnecting slots never collide.
2. **Enforce strict RAII / scope-guarded begin–end pairing:** Always execute `FinishLagCompensation` on every exit path—even when `StartLagCompensation` was gated off or touched zero targets—and re-invalidate bone caches after restoration if your engine lazily evaluates skeletons.
3. **Preserve exact transform & animation interpolation rules:** Only mutate origin/angles when squared difference exceeds `0.01`, compare hull corners exactly, and wrap decreasing normalized animation cycles by adding `1.0` to the newer endpoint before blending (`result >= 1.0 ? result - 1.0 : result`). Require matching sequence IDs (and overlay order) before interpolating animation phases/weights, and always source pose parameters from the older bracketing record.
4. **Apply fields in spatial-relink order:** Write `angles → hull → origin` on rewind so your server's broadphase spatial hash or BVH links the rewound bounding box at the updated location before firing weapon traces.
5. **Respect knockback & teleports on restore:** Compute `delta = currentOrigin - appliedRewindOrigin`. If horizontal length `< 64` units, restore to `savedOrigin + delta` (sweeping by `0.95 * traceFraction` if blocked); if `>= 64` units (e.g., command teleported the target), leave `currentOrigin` untouched.

## Performance Budget, Trade-offs & Verification

- **Memory & trace footprint:** Assuming 32-bit packed fields, one snapshot uses `64 + 16A + 4Q` bytes (`A` overlays, `Q` poses). At `A = 8, Q = 24, P = 32` players, and `H = 128` records per slot, total history payload is **~1.18 MiB** plus two scratch records per slot. Each compensated command scans at most `P × H` records, updates `O(P(A + Q))` animation fields, and performs up to two collision traces per moved target during origin restoration.
- **Common pitfalls:** Records lingering slightly past `1.0 s` due to integer-truncated `flDeadtime`; mismatched hitboxes vs. collision hulls when bone caches aren't invalidated on both rewind and restore; rewind silently aborting on a dead record or 65-unit dash; and targets getting stranded near rewound spots when a blocked restore sweep returns solid.
- **Verification checks:**
  - *64 Hz rewind & knockback fixture:* At `S = 656, C = 646, interp = 2, latency = 10` (`t = 10.0625 s`, `f = 0.5`), bracket records at `10.0` and `10.125 s` (`x: 0..8, yaw: 0..16, maxZ: 48..64, phase: 0.875..0.125, pose: 0.25..0.75, matching overlay weight: 0.25..0.75`) from live `x = 12, yaw = 24, maxZ = 72`. Assert rewind writes `x = 4, yaw = 8, maxZ = 56`, wrapped phase `0`, pose `0.25`, overlay weight `0.5`. Move target to `x = 5` during command and assert clear finish restores `x = 13, yaw = 24, maxZ = 72` plus live animation/simTime.
  - *Boundary & safety checks:* Assert exact `64`-unit jump stays rewind-eligible while `65`-unit jump or dead sample cancels rewind; verify `64`-unit command knockback is *not* carried back to saved origin; at `now = 10.75 s, W = 1`, assert `9.0 s` survives pruning while `8.99 s` is evicted; change overlay order between brackets and assert older endpoint fields win; stub a blocked restore with valid sweep fraction `0.5` and verify `47.5%` movement.

## Source & Licensing

- **Repository:** [ValveSoftware/source-sdk-2013](https://github.com/ValveSoftware/source-sdk-2013)
- **Documentation:** [Valve Developer Wiki — Source SDK 2013 Getting Started](https://developer.valvesoftware.com/wiki/SDK2013_GettingStarted)
- **License:** Upstream does not declare an OSI-standard SPDX license in repository metadata (Source SDK 2013 ships under Valve's custom SDK license terms). **Verify the upstream `LICENSE` file and Valve's SDK terms before redistributing or incorporating any source code into commercial or non-Source games**; treat it strictly as a design study for clean-room implementations.
