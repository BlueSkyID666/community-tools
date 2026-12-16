---
title: EnTT
tagline: Header-only C++ Entity-Component-System (ECS) built on paged sparse sets, versioned handles, and prefix-aligned owning groups.
kind: library
category: gameplay-physics
platforms:
  - cpp
tags:
- ecs
- sparse-set
- cpp
- data-oriented
- game-architecture
- memory-layout
- gameplay
license: MIT
repo_url: https://github.com/skypjack/entt
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/skypjack/entt.git
author:
  github: skypjack
  name: Michele Caini
  url: https://github.com/skypjack
agent_prompt: |
  You are helping integrate skypjack/entt in C++ or port its paged sparse-set ECS storage and owning-group prefix architecture into another language (e.g. TypeScript, Rust, or C#).

  1. Read the upstream README and MIT license at https://github.com/skypjack/entt first.
  2. Inspect these core header files and symbols:
     - src/entt/entity/sparse_set.hpp (`sparse_ptr`, `swap_at`, `in_place_pop`, `try_emplace`, `contains`, `compact`, `sort_n`, `offset`)
     - src/entt/entity/storage.hpp (`element_at`, `swap_or_move`)
     - src/entt/entity/group.hpp (`index_to_element`, `push_on_destroy`, `len`, `elem`, `pools_for`, `begin`, `contains`, `sort`)
     - src/entt/entity/registry.hpp (`on_construct`, `on_destroy`, `handler`, `pools`)
  3. Ask the user before adding EnTT dependencies or refactoring existing entity/component containers.
  4. Preserve the core invariants: versioned entity handles checked for exact generation match before indexing; lazy sparse pages (`page = floor(n/P)`, `slot = n % P`) separate from packed payload pages (`floor(r/Q)`, `r % Q`); coupled row+reverse-map swaps; exact notification timing (evict before removing required component, admit on exclusion removal only when exclusion count == 1); and owning-group descending iteration `[L-1..0]` reading owned components by row and observed components by entity lookup.
  5. Verify with a deterministic P=Q=4 fixture: entities A=(5,1), B=(9,1), C=(2,1), X=(12,1), owned pools `[A,C,B]` & `[A,B,C]`, observed `[X,B,A]`, exclusion `[B]` -> initial L=1; removing B's exclusion increments L=2 before swapping to row 1 (owned become `[A,B,C]`, observed untouched); ascending sort makes owned `[B,A,C]` and observed `[B,A,X]`, iterating A then B. Also run a 1,000-op seeded fuzz test against a naive required-minus-excluded scan.
verify_note: Reviewed skypjack/entt sparse_set, storage, group, and registry header implementations.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - dynamic-sky
  - atmospheric-scattering
  - procedural-cities
  - living-cities
search_terms:
  - game physics
  - gameplay systems
  - photorealistic sky
  - atmospheric scattering
  - procedural cities
  - urban environments
  - ecs
  - sparse set
  - cpp
  - data oriented
technology:
  - C++
  - TypeScript
threejs_integration: reference
related:
  - colyseus
  - koota
  - behaviortree-cpp
  - bevy-replicon
---

> Open-source project by **[skypjack](https://github.com/skypjack)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

When a game simulates thousands of projectiles, AI agents, transforms, and physics bodies simultaneously, pointer-heavy OOP hierarchies thrash CPU caches. **EnTT** is a header-only C++ Entity-Component-System (used in *Minecraft: Bedrock Edition*) that delivers near-array iteration speed without rigid archetype migrations by pairing **lazily paged sparse sets** with **prefix-aligned owning groups**.

Whether you integrate EnTT directly in C++ or port its paged sparse-set + owning-group design to TypeScript (with `TypedArray` pages) or Rust for browser games, its source headers reveal the exact swap invariants and signal timings required to keep multi-component queries cache-linear and bug-free.

## Technical Architecture & Key Source Files

EnTT's storage engine spans four tightly structured headers under `src/entt/entity/`:

- **Lazily Paged Sparse Sets & Dual Deletion Policies:** [`sparse_set.hpp`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/sparse_set.hpp#L146-L192) (`sparse_ptr`, [`offset`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/sparse_set.hpp#L37-L78), [`contains`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/sparse_set.hpp#L690-L723)) maps an entity number to sparse page $\lfloor n/P \rfloor$ and slot $n \bmod P$, allocating sparse pages lazily and storing `(packed_row, generation)` so membership checks validate entity generation without touching the packed array. Dense deletion swap-pops from the tail ([`swap_at`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/sparse_set.hpp#L205-L213)), while pointer-stable pools use [`in_place_pop`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/sparse_set.hpp#L243-L265) to leave a linked-list tombstone reused by [`try_emplace`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/sparse_set.hpp#L315-L349) until an explicit [`compact`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/sparse_set.hpp#L889-L933) call.
- **Paged Component Storage:** [`storage.hpp`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/storage.hpp#L216-L255) (`element_at`, [`swap_or_move`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/storage.hpp#L270-L327)) stores payloads in fixed-size dense pages addressed by physical row $\lfloor r/Q \rfloor$ and slot $r \bmod Q$, ensuring component addresses remain stable across growth even as new pages append.
- **Prefix-Aligned Owning Groups & Sorting:** [`group.hpp`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/group.hpp#L28-L67) (`index_to_element`, [`len`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/group.hpp#L155-L172), [`elem`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/group.hpp#L174-L215), [`begin`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/group.hpp#L743-L802), [`contains`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/group.hpp#L874-L880)) maintains a shared contiguous prefix `[0, L)` across all *owned* component pools. On admission, `L` increments before swapping the entity into row `L - 1` across every owned pool; on eviction, `L` decrements before swapping the departing entity to the new boundary. Iteration walks rows `L - 1` down to `0`, reading owned components directly by row index and *observed* components by entity lookup. [`group::sort`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/group.hpp#L1016-L1044) ([`sort_n`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/sparse_set.hpp#L965-L986)) reorders the lead prefix and aligns every other owned *and* observed pool to match (non-owning groups instead maintain an auxiliary sparse set of matching IDs).
- **Lifecycle Hooks & Registry Wiring:** [`registry.hpp`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/registry.hpp#L944-L966) (`on_construct`, [`on_destroy`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/registry.hpp#L992-L1014), [`handler`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/registry.hpp#L1045-L1066), [`pools`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/registry.hpp#L1172-L1177)) connects pool construction and destruction events to group handlers, including [`push_on_destroy`](https://github.com/skypjack/entt/blob/1dcd7aab6548786f7672ff578639188bd2f0d837/src/entt/entity/group.hpp#L95-L143) which admits an entity when its *last remaining* excluded component is about to be removed.

## Integration & Implementation Playbook

1. **Choose Handle & Page Dimensions Up Front:** Start with a 32-bit entity index, 32-bit generation counter, sparse and payload page sizes `P = Q = 256`, `L = 0`, and an explicit vacant-slot sentinel. Retire entity indices before generation wraparound and reject stale handles before indexing payloads.
2. **Enforce Exact Signal & Swap Ordering:**
   - *Component added:* Construct and publish the component first, *then* notify owning groups.
   - *Required component removed:* Evict from owning groups *before* removing so the entity's row is still valid.
   - *Exclusion removed:* Evaluate the "exactly one exclusion remains" check *while* the departing exclusion is still present, admitting on count `== 1`.
   - *Exclusion added:* Evict immediately after publishing the exclusion.
3. **Keep Structural Mutations Out of Hot Iteration Loops:** Queue add/remove/destroy operations until system iteration completes, and never cache raw row references across a structural callback.
4. **Keep Observed Pools Safe During Group Sort:** For a minimal port, start with one owning group over movable dense pools; always fetch observed components by entity ID during iteration even right after sorting, because subsequent admissions only swap owned pools.

## Performance Budget, Trade-offs & Verification

- **Memory & Operation Costs:** With 8-byte sparse entries, IDs, and page pointers, each pool uses roughly **$8D + 8AP + 8K + B(QS + 8)$ bytes** ($D$ directory slots, $A$ allocated sparse pages, $K$ packed IDs, $B$ payload pages, $S$ payload bytes/slot). Group admission checks at most $O + G + E$ pools (owned, observed, excluded) and performs $O$ row swaps. Sorting $L$ grouped entities costs $O(L \log L)$ comparisons plus at most $L$ whole-row swaps per participating pool.
- **Common Pitfalls:**
  - *Stale handle aliasing a recycled entity:* Missing exact generation comparison in `contains()`.
  - *Entity IDs matching while component data belongs to another entity:* Payload swap diverged from packed-ID/sparse-map update; tag payloads with owner IDs in debug tests.
  - *Missing entities after dropping exclusions:* Notification fired after removal instead of pre-removal with the `exclusion_count == 1` test.
- **Verification Harness:**
  - *Prefix & sort fixture (`P = Q = 4`):* Entities `A=(5,1), B=(9,1), C=(2,1), X=(12,1)`, owned pools `[A,C,B]` & `[A,B,C]`, observed `[X,B,A]`, exclusion `[B]` → initial `L = 1`. Remove `B`'s exclusion: assert `L = 2` before swap to row `1`, both owned pools become `[A,B,C]`, observed stays `[X,B,A]`. Sort ascending in iteration order: owned pools become `[B,A,C]`, observed becomes `[B,A,X]`, descending iteration yields `A` then `B` with intact payload ownership.
  - *Edge & fuzz checks:* Verify removing one of two exclusions on `B` does not admit it while removing the second does; test page boundary slots `P - 1` and `P`, missing pages, recycled handles with old generation, and in-place hole reuse; run a 1,000-op seeded add/remove fuzz test asserting exact parity against a full required-minus-excluded scan after every step.

## Source & Licensing

- **Repository:** [https://github.com/skypjack/entt](https://github.com/skypjack/entt)
- **License:** MIT — permissive for indie and commercial games, native C++ projects, and clean-room ports to TypeScript/Rust.
