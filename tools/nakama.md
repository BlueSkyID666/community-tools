---
title: Nakama
tagline: Open-source Go game server featuring an indexed ticket matchmaker with reverse predicate matching and whole-party trimming.
kind: library
category: gameplay-physics
platforms:
  - universal
  - threejs
  - unity
  - godot
  - unreal
  - cpp
tags:
  - matchmaking
  - multiplayer
  - netcode
  - go
  - game-server
  - party-matching
  - backend
license: Apache-2.0
repo_url: https://github.com/heroiclabs/nakama
demo_url: ""
image_url: https://raw.githubusercontent.com/heroiclabs/nakama/master/.github/dashboard.png
install_cmd: git clone https://github.com/heroiclabs/nakama.git
author:
  github: heroiclabs
  name: Heroic Labs
  url: https://github.com/heroiclabs
agent_prompt: |
  Integrate Heroic Labs' Nakama server or port its indexed ticket-matching and whole-party DP trimming algorithm from heroiclabs/nakama into this multiplayer backend.
  1. Read the upstream README and Apache-2.0 LICENSE at https://github.com/heroiclabs/nakama first.
  2. Inspect the matchmaker core files: `server/matchmaker.go` (`MatchmakerIndex`, `selectIndexesToRemove`, `hasNewerAverageCreatedAt`, `Add`, `validateMatch`, `expiredActiveIndexes`) and `server/matchmaker_process.go` (`lastInterval`, `searchRequest`, `selectedTickets`, `entryCombos`, `conditionFailed`).
  3. Ask before adding dependencies or overwriting files; clarify whether to deploy Nakama as a game backend or embed a lightweight standalone matchmaker port (TypeScript/Go/Rust) using in-memory postings without Bluge.
  4. Preserve whole-ticket atomicity (never split parties), session-collision rejection, inclusive count-bound queries (`candidate.min >= root.min`, `candidate.max <= root.max`), bidirectional reverse-predicate caching, and serialized commit + index deletion.
  5. Verify with deterministic fixtures: root A (`[4,5]`, multiple `2`, 1 player) plus four 1-player candidates B–E (`100..400 ns`) must form `{A, B, C, D}` and leave newest ticket E queued; two 2-player parties with A must produce no match rather than splitting a party; confirm shared-session rejection and wide-integer mean-timestamp tie-breaking.
verify_note: Reviewed heroiclabs/nakama indexed matchmaker, reverse-precision checks, and DP whole-ticket trimming.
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
  - matchmaking
  - multiplayer
  - netcode
  - game server
technology:
  - Three.js
  - Unity
  - Godot
  - Unreal Engine
  - C++
threejs_integration: ready
related:
  - bevy-replicon
  - box2d
  - colyseus
  - geckos-io
---

> Open-source project by **[heroiclabs](https://github.com/heroiclabs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Multiplayer matchmaking breaks down quickly once you mix solo players, pre-formed squads, skill/region query predicates, and team-size multiples (like 2v2 or 5v5). Naive FIFO lobbies either split parties apart, pair asymmetric skill windows, or stall under load. **Nakama** is an open-source distributed Go game server whose built-in matchmaker demonstrates a crisp, battle-tested pattern: **one indexed document per ticket**, periodic root-initiated searches with cached bidirectional predicate checks, and an exact **dynamic-programming whole-ticket trimmer** that hits team-size multiples while evicting the newest excess tickets so older waiters get priority.

Whether you run Nakama directly as your multiplayer backend or port its compact matching engine into a lightweight Node/Bun/Rust relay for browser-based Directed Games multiplayer prototypes, its queue contract and DP trimming algorithm save weeks of subtle edge-case bugs.

## Technical Architecture & Key Source Files

Nakama splits queue admission, index storage, and commit lifecycle (`server/matchmaker.go`) from the tick-driven search and grouping pass (`server/matchmaker_process.go`):

- **Ticket lifecycle & active search roots:** [`Add`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker.go#L624-L678) validates non-empty rosters, deduplicates member sessions, enforces per-session/party quotas ([`MaxTickets`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker.go#L689-L718)), and inserts each [`MatchmakerIndex`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker.go#L97-L117) into both live and [`activeIndexes`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker.go#L720-L754). On each [`IntervalSec`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker.go#L344-L403) tick, [`lastInterval`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker_process.go#L26-L62) ages active roots and retires them from initiating searches once `counter >= MaxIntervals` or `min == max` (via [`expiredActiveIndexes`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker.go#L466-L521)), while keeping them searchable as passive candidates.
- **Indexed search & reverse-precision packing:** [`searchRequest`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker_process.go#L64-L109) queries the in-memory index for candidates matching root $A$'s predicate with literal inclusive bounds (`candidate.min >= A.min` and `candidate.max <= A.max`), excluding $A$'s party ID, sorted by score descending then creation time ascending. [`selectedTickets`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker_process.go#L111-L164) and [`entryCombos`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker_process.go#L166-L215) greedily pack hits into partial groups without session collisions, verifying bidirectional predicates (cached per ordered ticket pair and guarded by a per-pass latency budget `IntervalSec * RevThreshold`).
- **Whole-ticket DP trimming & validation:** When a ready group of $L$ players violates the root's team multiple $M$, [`selectIndexesToRemove`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker.go#L153-L211) (invoked in [`matchmaker_process.go`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker_process.go#L217-L275)) finds an exact subset of non-root whole tickets summing to $L \bmod M$ players that maximizes average creation timestamp using wide-integer cross-multiplication ([`hasNewerAverageCreatedAt`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker.go#L213-L242)). [`conditionFailed`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker_process.go#L277-L328) and [`validateMatch`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker.go#L1299-L1341) verify bounds before committing and dispatching notifications ([`SendToPresenceIDs`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker.go#L574-L611)). Custom hooks ([`matchmakerOverrideFunction`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker_process.go#L545-L589), [`matchmakerProcessorFunction`](https://github.com/heroiclabs/nakama/blob/92235fb5a80d197714b8fe3f770417df5ed7f00e/server/matchmaker_process.go#L592-L622)) allow custom lobby scorers.

## Integration & Implementation Playbook

1. **Enforce ticket invariants on admission:** Require `1 <= min <= max`, positive `multiple`, non-empty member roster with size `<= max`, unique member session IDs within the ticket, and per-session/per-party ticket quotas (e.g., 3). Remember that all counts are in *players*, never tickets.
2. **Build a lightweight in-memory property index (when porting):** Instead of bundling a full search engine like Bluge, maintain equality posting maps keyed by `(propertyName, type, value)` and sorted numeric lists for inclusive range queries, intersecting postings and filtering back to live snapshot IDs.
3. **Pack hits deterministically and guard symmetry:** Visit active roots oldest-first with a deterministic ticket-ID tie-break. Check session-set collisions and bidirectional predicate acceptance before adding a hit to a partial group; cache ordered-pair predicate results per tick.
4. **Harden commit and post-trim bounds checks:** In a custom port, keep index deletion and live-map removal inside the same serialized commit lock so a canceled ticket never orphans surviving tickets from the index, and recheck `min <= L <= max` and `L % multiple == 0` for *every* retained ticket including the root after DP trimming.
5. **Hand off committed rosters cleanly:** Emit one match-ready event per committed group containing member presences and originating ticket IDs, then allocate your room/relay and return the match ID (or short-lived join token) to each client.

## Performance Budget, Trade-offs & Verification

- **Tick & DP scaling:** With $A$ active roots, up to $H$ hits per root, and group size cap $P$, greedy packing performs $O(A \cdot H^2 \cdot P)$ session/predicate checks plus $O(A \cdot H \log H)$ sorting. Exact DP trimming over $n$ non-root tickets for remainder $R = L \bmod M$ maintains at most $(R + 1)(\min(n, R) + 1)$ active DP states ($O(n R \min(n, R))$ transitions). Profile sparse vs. all-compatible pools separately against your tick interval (e.g., `1 s`).
- **Common pitfalls:** Misinterpreting the literal count filter (`candidate.min >= root.min && candidate.max <= root.max`) as generic interval overlap causes `[2, 4]` and `[2, 5]` tickets to miss each other unexpectedly. Allowing pause mode to keep incrementing root counters prematurely retires active roots. Deleting index documents *before* commit validation can desynchronize live maps from searchable documents if a ticket cancels mid-tick.
- **Verification checks:**
  - *Exact DP trim fixture:* Active root `A` (1 player, bounds `[4, 5]`, multiple `2`) plus 1-player candidates `B, C, D, E` (bounds `[4, 5]`, multiple `1`, timestamps `100, 200, 300, 400 ns`): total reaches `5`, remainder `1`, newest singleton `E` (`400 ns`) is evicted, emitting exactly `{A, B, C, D}` while `E` stays queued.
  - *Atomic party & bound checks:* Replace `B–E` with two 2-player parties (`total = 5`, `remainder = 1`): assert no match and no split. Confirm root `[2, 4]` matches `[3, 4]` but rejects `[2, 5]`; confirm shared sessions across tickets are rejected.
  - *Cancellation & wide-int checks:* Cancel one candidate ticket before commit and verify zero events and zero lost surviving tickets; test DP timestamp averages with sums exceeding 64-bit signed integer limits against brute-force subsets.

## Source & Licensing

- **Repository:** [heroiclabs/nakama](https://github.com/heroiclabs/nakama)
- **License:** Apache-2.0 — permissive for commercial and indie games with standard patent grant and attribution/notice requirements.
