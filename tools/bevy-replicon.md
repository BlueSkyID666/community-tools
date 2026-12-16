---
title: Bevy Replicon
tagline: Split reliable/unreliable ECS state replication with structural tick gating, priority scheduling, and packet ACKs in Rust.
kind: library
category: gameplay-physics
platforms:
  - rust
tags:
  - netcode
  - state-replication
  - ecs
  - bevy
  - rust
  - multiplayer
  - snapshot-sync
license: Apache-2.0
repo_url: https://github.com/simgine/bevy_replicon
demo_url: ""
image_url: ""
install_cmd: cargo add bevy_replicon
author:
  github: simgine
  name: simgine (Project Harmonia)
  url: https://github.com/simgine
agent_prompt: |
  First read the README and Apache-2.0 license in simgine/bevy_replicon.
  Inspect the split reliable-structural / unreliable-mutation replication architecture in `src/server.rs` (`mutations_timeout`, `collect_changes`, `ack_mutate_message`, `has_pending_replication`, `SerializeCtx`, `base_priority`, `add_diff_cursor`, `update_ticks`, `set_diff_cursor`, `send`), `src/server/replication_messages/updates.rs` (`UpdateFlags`), `src/server/replication_messages/mutations.rs` (`can_pack`, `register_mutate_message`, `MutateFlags`, `EntityChunks`), and `src/client.rs` (`apply_buffered_mutations`, `ServerUpdateTick`, `apply_update_message`, `buffer_mutate_message`, `advance_checked`, `consume_or_write`, `BufferedMutations`).
  Either integrate `bevy_replicon` directly in a Bevy multiplayer game or port its split-channel replication protocol (ordered-reliable spawns/despawns/insertions/removals + unordered-unreliable ACKed component mutations gated by required structural update tick) into the user's multiplayer stack (e.g. WebRTC/WebTransport TypeScript or Rust server). Note: implement explicit ACK baseline transitions and full-connection resnapshot on reliable send failure or invalid structural payloads.
  Ask before adding networking crates/packages or altering existing ECS component schemas.
  Verify with deterministic in-memory queue tests: entity priority 0.5 skips tick 11 and emits at tick 12 with dependency 11; delivering the mutation before update 11 emits an immediate ACK while buffering until update 11 applies; dropping a mutation re-serializes fresh value 9 (not stale bytes); test MTU packing boundary `fit(10,1190)=true`, `fit(10,1191)=false`, `fit(1200,0)=false`, and deferred reliable head blocking.
verify_note: Reviewed simgine/bevy_replicon Rust server/client replication streams, MTU packing, and buffered mutation tick gating.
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
  - state replication
  - ecs
  - bevy
technology:
  - Rust
  - TypeScript
threejs_integration: reference
related:
  - box2d
  - colyseus
  - geckos-io
  - ggpo
---

> Open-source project by **[simgine](https://github.com/simgine)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Multiplayer games live or die on how they handle packet loss without head-of-line stalling: entity spawns, despawns, and component schema changes *must* arrive reliably and in order, while high-frequency transform or health mutations should flow unreliably so lost packets are superseded by newer state rather than freezing the whole world. **Bevy Replicon** solves this cleanly by splitting ECS synchronization into an **ordered-reliable structural stream** and an **unordered-unreliable ACKed mutation stream** linked by a required structural dependency tick.

Whether you build directly on Rust + Bevy or port this replication architecture to WebRTC/WebTransport multiplayer games in TypeScript or Rust, Bevy Replicon is a sharp, well-structured reference for priority-throttled ECS replication, MTU-aware packet packing, and out-of-order client buffering.

## Technical Architecture & Key Source Files

The server tracks independent **replication ticks** (send epochs) and **ECS write versions** (change-detection epochs) per client, routing structural changes and ordinary value updates across separate transport channels:

- **Server Change Collection & Priority Gating:** [`mutations_timeout`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server.rs#L115-L129), [`collect_changes`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server.rs#L177-L211), [`has_pending_replication`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server.rs#L809-L841), [`SerializeCtx`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server.rs#L879-L924), [`base_priority`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server.rs#L935-L994), [`add_diff_cursor`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server.rs#L995-L1024), [`update_ticks`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server.rs#L1038-L1084), [`set_diff_cursor`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server.rs#L1166-L1193), [`send`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server.rs#L1213-L1252), and [`ack_mutate_message`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server.rs#L401-L447) compare per-component write versions against each client's baseline. Ordinary mutations fire when $\text{priority} \times (\text{rep\_tick} - \text{baseline\_tick}) \ge 1$; insertions, removals, and new entities bypass priority, route through the reliable channel, and absorb that entity's mutations into the same batch. Unacknowledged mutations stay eligible for re-scanning without new writes—so retries serialize *fresh* live state instead of stale cached bytes.
- **Reliable Updates & MTU-Aware Mutation Packing:** [`UpdateFlags`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server/replication_messages/updates.rs#L296-L352), [`can_pack`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server/replication_messages/mutations.rs#L158-L209), [`register_mutate_message`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server/replication_messages/mutations.rs#L213-L232), [`MutateFlags`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server/replication_messages/mutations.rs#L249-L289), [`EntityChunks`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server/replication_messages/mutations.rs#L340-L363), and [`can_pack` (split check)](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/server/replication_messages/mutations.rs#L406-L432) serialize structural mappings/despawns/removals/changes reliably while packing indivisible entity or related-entity mutation chunks into MTU-sized packets tagged with the latest nonempty structural update tick and a unique mutation message index.
- **Client Buffering, Early ACK & Structural Tick Gating:** [`apply_buffered_mutations`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/client.rs#L268-L323), [`ServerUpdateTick`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/client.rs#L326-L360), [`apply_update_message`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/client.rs#L400-L419), [`buffer_mutate_message`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/client.rs#L481-L517), [`advance_checked`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/client.rs#L912-L950), [`consume_or_write`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/client.rs#L976-L1026), and [`BufferedMutations`](https://github.com/simgine/bevy_replicon/blob/a1d2572d5d12ce76f51cf9379b83afceee433b23/src/client.rs#L1171-L1193) ACK a mutation message as soon as its header prefix is parsed and its bytes are retained, then hold application until the client's applied `ServerUpdateTick` catches up to the mutation's required structural tick—dropping stale entity updates and applying newer ones cleanly.

## Integration & Implementation Playbook

1. **Start with a Full-Snapshot In-Memory Reference:** Build generation-qualified entity IDs, monotonically increasing replication and ECS version counters, a shared component codec registry, and two in-memory channels (ordered-reliable + unordered-unreliable) before adding diff codecs or visibility filters.
2. **Collect & Route Deterministically Post-Simulation:** After gameplay systems commit writes (e.g. `FixedPostUpdate`), capture the ECS version, detect component insertions *before* scanning values so iteration order cannot mask mutations, fold same-entity mutations into reliable batches whenever a structural change occurs, and record structural baselines during collection.
3. **Pack & Track Outstanding Mutation Metadata:** Enqueue the reliable update first, then pack mutation chunks using the MTU fit predicate (`fit(s, a) ⇔ (s % M > 0) && (s % M + a <= M)`), tagging every mutation packet with the latest nonempty structural tick and registering `(msg_index → rep_tick, ecs_version, timestamp, entity_list)`—storing metadata only, never old serialized payloads.
4. **Implement Explicit ACK & Expiry Rules:** When an ACK arrives, consume the matching outstanding index once and advance each surviving entity's `(rep_tick, ecs_version)` baseline only if the ACK's replication tick is strictly newer; ignore duplicates/superseded ACKs, expire un-ACKed metadata after timeout (e.g., 10 s) without advancing baselines, and trigger a full connection resnapshot on reliable enqueue failure or invalid structural payloads.
5. **Drain Reliable Then Buffered Mutations on the Client:** Apply ordered reliable updates first (maintaining the server-to-local entity map), then retry buffered mutations whose required structural tick has been reached—skipping missing entities and ignoring entity ticks older than the client's confirmed state.

## Performance Budget, Trade-offs & Verification

- **Scaling & Memory:** A full scan over $E$ entities, $C$ clients, and $K$ replicated components performs $O(ECK)$ baseline checks before archetype/change early-outs (e.g., 1,000 entities × 16 clients × 4 components = up to 64,000 checks/pass). At 60 Hz with 2 mutation packets/client/tick and a 10 s ACK timeout, worst-case un-ACKed packet metadata reaches 19,200 records across 16 clients.
- **Common Pitfalls:**
  - *ACKed mutation with no visible effect:* Often expected! Check whether the mutation is waiting in `BufferedMutations` behind an unarrived or deferred reliable `ServerUpdateTick`.
  - *Starved low-priority entities:* Make sure pending entities remain in the scan set across ticks without requiring fresh component writes so `priority * (tick - baseline)` eventually crosses `1.0`.
  - *Oversized single entity chunks:* Because an entity or related-entity group is indivisible for splitting, the MTU budget is a soft split target—configure transport fragmentation or keep component payloads compact.
  - *Baseline advance before send error:* Because `update_ticks` updates structural baselines during collection prior to `updates.send`, any reliable channel failure requires a full connection resnapshot.
- **Verification Checklist:**
  - *Priority & structural dependency fixture:* Client at update `9`, entity `7` baseline `(rep 10, ecs 100)`, value `4`, priority `0.5`; value changes to `8` at write version `101`. Tick 11 queues delayed reliable update `11` (score `0.5 < 1`, no mutation). Tick 12 captures ECS `105` (score `1.0`), sends mutation `30` depending on `11`. Deliver `30` first → assert ACK `30`, 1 buffered mutation, local value still `4`. Deliver update `11` → assert buffer empties, local value becomes `8`, and ACK advances baseline to `(12, 105)`.
  - *Fresh-retry & packing tests:* Drop mutation `30` and mutate entity `7` to `9` before retry → assert re-sent packet carries `9`; verify `M = 1200` packing gives `fit(10, 1190) = true`, `fit(10, 1191) = false`, `fit(1200, 0) = false`; verify insertion at `priority = 0` routes both insertion and mutation reliably.

## Source & Licensing

- **Repository:** [https://github.com/simgine/bevy_replicon](https://github.com/simgine/bevy_replicon)
- **License:** Apache-2.0
