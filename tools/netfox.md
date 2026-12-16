---
title: Netfox
tagline: Godot rollback netcode library with bounded tick replay, object liveness rewind, and per-tick freshness tracking.
kind: library
category: gameplay-physics
platforms:
  - godot
tags:
- rollback-netcode
- multiplayer
- networking
- godot
- gdscript
- deterministic-sim
- gameplay
license: MIT
repo_url: https://github.com/foxssake/netfox
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/foxssake/netfox.git
author:
  github: foxssake
  name: foxssake
  url: https://github.com/foxssake
agent_prompt: |
  You are helping integrate foxssake/netfox in Godot or port its tick-replay rollback and object-liveness architecture into another multiplayer game engine (e.g. TypeScript/WebRTC, Rust, or C#).

  1. Read the upstream README and MIT license at https://github.com/foxssake/netfox first.
  2. Study these core GDScript files and symbols:
     - addons/netfox/rollback/network-rollback.gd (`history_start`, `display_tick`, `notify_resimulation_start`, `is_mutated`, `_handle_tick_jump`, `_rollback`)
     - addons/netfox/rollback/rollback-synchronizer.gd (`enable_prediction`, `spawn`)
     - addons/netfox/servers/network-history-server.gd (`_rb_input_history`, `_restore_latest`, `_can_merge_tick`)
     - addons/netfox/servers/rollback-simulation-server.gd (`_is_tick_fresh_for`)
     - addons/netfox/servers/rollback-liveness-server.gd (`is_alive`, `destroy_old_subjects`)
  3. Ask the user before installing Godot addons or refactoring existing simulation loops and entity spawners.
  4. Preserve the critical invariants: exact-tick input snapshots gate execution, liveness spans inclusive [spawn, despawn] intervals and only destroys subjects when despawn < history_floor, display restoration targets max(0, T - D) after the replay loop, and irreversible VFX/SFX should consult tick freshness.
  5. Verify with a deterministic replay fixture: T=8, H=8, F=3, D=3, arrival=3, actor spawns@4 and despawns@5 with x=10 and inputs +2, +3 -> assert replay window [3,8), states x(5)=12 and x(6)=15, liveness trace deactivate@3 -> activate@4 -> deactivate@6 -> activate@display5, visible x=12, non-fresh second rewind, and destruction only at threshold 6 (not 5).
verify_note: Reviewed foxssake/netfox rollback coordinator, history server, simulation freshness tracker, and liveness server.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - weather-precipitation
  - wind-simulation
  - procedural-cities
  - living-cities
  - destruction-fracture
  - netcode-multiplayer
search_terms:
  - game physics
  - gameplay systems
  - realistic weather
  - dynamic weather
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - multiplayer netcode
  - rollback sync
technology:
  - Godot
threejs_integration: reference
related:
  - ggrs
  - gloot
  - mirror
  - behaviortree-cpp
---

> Open-source project by **[foxssake](https://github.com/foxssake)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Fast-paced multiplayer action games—arena fighters, co-op shooters, vehicle brawlers—feel sluggish if every button press waits for a server round trip. **Netfox** is an MIT-licensed Godot networking suite whose rollback layer solves one of the trickiest edge cases in client-side prediction: **rewinding dynamic spawns and despawns** alongside entity state and input history.

Whether you drop Netfox directly into a Godot 4 project or port its server/coordinator architecture into a browser WebRTC/WebSocket multiplayer game, its separation of history storage, tick freshness, and inclusive object liveness prevents classic rollback bugs such as ghost projectiles, double-played audio cues, and permanently deleted entities after late packets.

## Technical Architecture & Key Source Files

Netfox splits rollback execution across a central coordinator and three specialized servers:

- **Bounded Replay Window & Stall Floor:** [`network-rollback.gd`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/rollback/network-rollback.gd#L377-L424) (`_rollback`, [`history_start`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/rollback/network-rollback.gd#L11-L43), [`display_tick`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/rollback/network-rollback.gd#L67-L106)) selects the earliest rewind target $R$ from the current tick, [`notify_resimulation_start`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/rollback/network-rollback.gd#L153-L200), and the earliest non-empty incoming input/state tick. It clamps replay to the half-open interval $[\max(B, \min(R, T - 1)), T)$, where $B = \max(0, T - H, F)$ enforces both the history window $H$ (default `64`) and a monotonic stall floor $F$ raised on clock jumps via [`_handle_tick_jump`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/rollback/network-rollback.gd#L355-L366).
- **Per-Object History vs. Exact-Tick Snapshots:** [`network-history-server.gd`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/servers/network-history-server.gd#L15-L32) (`_rb_input_history`, [`_restore_latest`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/servers/network-history-server.gd#L214-L243), [`_can_merge_tick`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/servers/network-history-server.gd#L252-L311)) separates property restoration (which fetches the latest recorded value at or before tick $t$) from tick eligibility (which requires an exact-tick input snapshot). Duplicate input merges preserve existing fields, and speculative data never overwrites authoritative object records.
- **Eligibility, Prediction & Tick Freshness:** [`rollback-synchronizer.gd`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/rollback/rollback-synchronizer.gd#L10-L30) (`enable_prediction`, [`spawn`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/rollback/rollback-synchronizer.gd#L296-L336)) binds separate state and input property registries with distinct authority flags. During replay, a live subject steps only if it is inputless, flagged via [`is_mutated`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/rollback/network-rollback.gd#L277-L294) at or before $t$, configured for prediction, or covered by the snapshot's input dependencies. [`rollback-simulation-server.gd`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/servers/rollback-simulation-server.gd#L178-L219) passes `_is_tick_fresh_for` into simulation callbacks so gameplay code knows whether tick $t$ is executing for the first time or replaying.
- **Rewindable Object Liveness:** [`rollback-liveness-server.gd`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/servers/rollback-liveness-server.gd#L36-L77) (`is_alive`, [`destroy_old_subjects`](https://github.com/foxssake/netfox/blob/339830e360bb7bda1c5ff4641471f2b91bc690b0/addons/netfox/servers/rollback-liveness-server.gd#L79-L132)) tracks inclusive lifespans $[\text{spawn}, \text{despawn}]$ alongside an applied-active flag, firing activation or deactivation hooks only on state flips (including resurrecting a despawned actor when rewinding past its death) and truly freeing objects only once $\text{despawn} < B$.

## Integration & Implementation Playbook

When integrating Netfox or porting its rollback kernel into a browser/native multiplayer engine:

1. **Maintain Distinct Input, State & Authority Registries:** Register input and state properties separately per entity, link input dependencies to simulated subjects, and store state at tick $t$ as the *pre-step* state for input $t$, recording post-step outputs at $t + 1$.
2. **Follow the Exact Per-Tick Replay Phase Order:** For each tick $t \in [\text{start}, T)$ with rollback active: restore input → restore state → restore liveness → filter eligible live subjects in deterministic scene order → execute `step(S(t), U(t), dt, isFresh)` → record & synchronize successor state at $t + 1$.
3. **Separate Display Restoration From Simulation Head:** After the replay loop finishes (still before clearing rollback state), restore state and liveness at $\max(0, T - D)$ where $D$ is your display tick offset (kept within retained history $H$). Only *after* display restoration should you trim freshness entries below $B$, destroy subjects with $\text{despawn} < B$, and clear mutation flags.
4. **Keep Irreversible Side Effects Out of Replays:** Gate one-shot audio, particle bursts, or UI hit-markers on `isFresh`—or drive visual/audio cues from post-rollback state deltas at the display tick—so re-simulations never stutter.
5. **Optimize Freshness Storage in Ports:** Upstream appends to per-subject freshness arrays on every execution; in a standalone port, use a bounded per-subject tick set or ring bitset so membership checks stay $O(1)$ regardless of repeated rewinds.

## Performance Budget, Trade-offs & Verification

- **Time & Memory Footprint:** Replaying $W$ ticks across $N$ simulation callbacks, $E$ dependency edges, and $L$ liveness-tracked entities requires $O(W(N + E + L) + L)$ coordinator work (excluding gameplay math). A packed ring buffer storing $H + 1$ ticks of 32 bytes state + 8 bytes input for 100 entities uses **260 KB** at $H = 64$.
- **Common Pitfalls:**
  - *Complete simulation freeze:* Check whether an exact-tick input snapshot is missing—without one, Netfox skips stepping even inputless nodes for that tick.
  - *Off-by-one despawn bugs:* Using an exclusive upper bound drops a despawning object's final step, whereas destroying on $\text{despawn} \le B$ instead of $\text{despawn} < B$ permanently erases entities still reachable at the history floor.
  - *Stale visuals after lag spikes:* Log both `display_tick` ($\max(0, T - D)$) and history floor $B$ when debugging tick jumps.
- **Verification Harness:**
  - *Liveness & display-offset fixture:* Configure $T = 8, H = 8, F = 3, D = 3$, earliest arrival $= 3$. Spawn a locally owned actor at tick `4` and despawn at `5` (seeded $x = 10$ at ticks 3–4, inputs $+2$ at 4 and $+3$ at 5, exact input snapshots for 3–7). Verify replay runs `[3, 8)`, executes only ticks `4` and `5` producing $x(5) = 12$ and $x(6) = 15$, emits liveness transitions `deactivate@3 → activate@4 → deactivate@6 → activate@display5`, and leaves the visible actor alive at $x = 12$ undestroyed.
  - *Edge-case assertions:* Rewind ticks 4–5 again without trimming and confirm `isFresh == false`; drop tick 5's exact input snapshot and confirm zero callbacks run at 5 (even for inputless nodes); test expiry at thresholds `5` and `6` (0 then 1 destroy); set $F = T$ and submit a $T - 1$ packet to confirm merge rejection and zero replay ticks.

## Source & Licensing

- **Repository:** [https://github.com/foxssake/netfox](https://github.com/foxssake/netfox)
- **License:** MIT — permissive for open-source and commercial multiplayer games, both as a Godot addon and as an architectural reference for ports.
