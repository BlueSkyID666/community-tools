---
title: AccessKit
tagline: Push-based cross-platform accessibility tree architecture for custom-drawn game HUDs, editors, and canvas UIs.
kind: library
category: ui-hud
platforms:
  - universal
  - rust
tags:
  - accessibility
  - ui-tree
  - screen-reader
  - rust
  - custom-ui
  - game-hud
  - focus-management
license: BSD-3-Clause
repo_url: https://github.com/AccessKit/accesskit
demo_url: ""
image_url: ""
install_cmd: cargo add accesskit
author:
  github: AccessKit
  name: AccessKit
  url: https://github.com/AccessKit
agent_prompt: |
  Before making any edits, read the upstream AccessKit/accesskit README and BSD-3-Clause license to verify platform crate compatibility and redistribution obligations.
  Inspect the core semantic tree types and consumer engine in `accesskit/src/lib.rs` (`NodeId`, `TreeInfo`, `TreeUpdate`, `ActionRequest`), `accesskit_consumer/src/tree.rs` (`record_graft`, `traverse_subtree`, `focus_id`, `update_and_process_changes`), `accesskit_consumer/src/node.rs` (`filtered_parent`, `bounding_box`, `hit_test`), and `accesskit_consumer/src/filters.rs` (`common_filter_base`).
  Either integrate the Rust crates directly (for native engines/tools) or port the retained push-based tree, UUID-scoped subtree grafting, and filtered projection model into the target game's UI layer (such as a Three.js/WebGPU canvas HUD with a DOM/ARIA mirror).
  Ask the user before adding new crate/package dependencies or overwriting existing UI layout or input routing code.
  Verify with deterministic unit tests: push node updates in reversed record order and assert identical exposed hierarchy and focus, test host blur versus stored keyboard focus, verify clipped ScrollView adjacent-sibling retention, confirm replaying an unchanged batch emits zero notifications, and check that grafting/pruning invalid or unloaded subtrees fails atomically without partial state publication.
verify_note: Reviewed AccessKit/accesskit Rust crates, semantic tree update contract, graft handling, and consumer filtering rules.
capabilities:
  - ui-hud
  - ui-text
  - weather-precipitation
  - wind-simulation
  - foliage-vegetation
  - character-realism
  - skeletal-rigging
  - procedural-cities
search_terms:
  - game UI
  - HUD rendering
  - realistic weather
  - dynamic weather
  - realistic vegetation
  - procedural foliage
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
technology:
  - Rust
threejs_integration: reference
related:
  - uikit
  - troika-three-text
  - fantasy-map-generator
  - ink
---

> Open-source project by **[AccessKit](https://github.com/AccessKit)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Custom-rendered game menus, diegetic HUDs, and browser-based creative tools like **Directed Workbench** draw their own pixels directly on a GPU canvas, leaving screen readers and assistive technologies blind to buttons, sliders, inventories, and scrollable panels. **AccessKit** solves this gap with a clean, push-based semantic UI tree protocol and consumer engine written in Rust.

Rather than forcing a game engine to maintain live OS widget handles or synchronize fine-grained property mutations across threads, AccessKit lets a UI producer emit atomic snapshots and ID-keyed node replacements after layout commits. Indie teams and AI coding agents can either embed AccessKit's native platform adapters directly in Rust/C++/C engines or port its retained consumer model, subtree grafting mechanics, and viewport clipping rules to drive an accessible DOM/ARIA bridge alongside WebGPU or Three.js interfaces.

## Technical Architecture & Key Source Files

AccessKit separates UI ownership cleanly between the **producer** (your game or widget system) and the **consumer** (the retained semantic tree and platform adapter layer):

- **Protocol & Identity Primitives:** [`NodeId`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit/src/lib.rs#L703-L750), [`TreeInfo`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit/src/lib.rs#L3166-L3194), [`TreeUpdate`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit/src/lib.rs#L3212-L3262), [`set_tree_id`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit/src/lib.rs#L2533-L2550), and [`ActionRequest`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit/src/lib.rs#L3332-L3388) define whole-node updates scoped by a tree UUID (nil UUID for the main window, distinct v4 UUIDs for embedded subtrees) and 64-bit unsigned local IDs.
- **Atomic Retained Tree & Grafting:** Inside `accesskit_consumer/src/tree.rs`, [`record_graft`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/tree.rs#L182-L227), [`seen_child_ids`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/tree.rs#L229-L274), [`pending_children`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/tree.rs#L275-L333), [`traverse_subtree`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/tree.rs#L398-L448), and [`pending_grafts`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/tree.rs#L450-L488) apply unordered batches of complete node records. Children can arrive before or after their parent; detached branches are pruned only after reattached descendants in the same batch are accounted for, preserving moves cleanly. A graft node carries no local children—only a single loaded subtree root at index 0.
- **Focus Resolution & Diff Dispatch:** [`focus_id`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/tree.rs#L525-L546), [`update_and_process_changes`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/tree.rs#L595-L641), [`process_changes`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/tree.rs#L643-L680), and [`active_descendant`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/node.rs#L1002-L1007) trace keyboard focus from the main tree across focused grafts, resolve same-tree active descendants for composite controls (like lists or radial menus), and suppress reported focus on host window blur without wiping stored keyboard focus.
- **Filtered Projection, Bounds & Hit Testing:** [`common_filter_base`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/filters.rs#L10-L52), [`common_filter_with_root_exception`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/filters.rs#L54-L99), [`filtered_parent`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/node.rs#L138-L179), [`bounding_box`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/node.rs#L289-L336), [`hit_test`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/node.rs#L344-L395), [`is_hidden`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/node.rs#L457-L459), [`fetch_inherited_flag`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/node.rs#L548-L560), [`first_filtered_child`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/node.rs#L1049-L1085), [`next_filtered_sibling`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/iterators.rs#L255-L294), [`previous_filtered_sibling`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/iterators.rs#L296-L335), and [`FilteredChildren`](https://github.com/AccessKit/accesskit/blob/d86ab45289977a33d84410ef89134d0386fe4a25/accesskit_consumer/src/iterators.rs#L484-L533) project a simplified assistive view non-destructively. Transparent containers (`GenericContainer`, `TextRun`, grafts) promote eligible children in order, while clipping containers prune offscreen items except for one immediately adjacent sibling on each side to support smooth screen-reader scrolling.

## Integration & Implementation Playbook

When wiring AccessKit—or porting its push-based semantic tree into a browser/TypeScript UI layer—follow a deterministic frame contract:

1. **Assign Stable Widget Identities:** Derive 64-bit node keys from persistent widget identity rather than draw-list index or frame order. Pair every cross-tree reference as `(tree_uuid, local_id)`.
2. **Respect Frame Ordering:** Each tick, apply queued user input and incoming `ActionRequest` commands first, commit widget layout, construct and push the `TreeUpdate`, and finally emit change callbacks from the validated consumer snapshot.
3. **Preserve Coordinate & Transform Contracts:** Store node bounds in local space with logical pixels and attach optional affine transforms; compute host-space axis-aligned bounding boxes by transforming all four rectangle corners with ancestor transforms composed on the left, converting to physical/device pixels only at the platform bridge boundary.
4. **Stage, Validate, Then Sweep:** Overlay incoming whole-node records on a staged snapshot, walk from the main root across ordered local child edges and loaded graft edges, reject cycles, missing children, duplicate parents, or orphaned records before committing, and sweep unvisited old nodes only after the walk so reparenting inside one batch never drops descendants.
5. **Handle Focus, Filtering & Hit-Testing Cleanly:** Keep host-window focus separate from stored widget focus, maintain distinct raw keyboard focus and active-descendant focus, evaluate filter precedence (reported focus includes immediately; inherited hidden prunes; transparent containers promote children; clipped containers retain one adjacent offscreen sibling), and run reverse-child-order hit testing using inverse affine transforms (skipping singular transforms).
6. **Route Assistive Actions Back Through Normal State:** Dispatch incoming action requests (click, focus, scroll, value set) by `(tree_uuid, local_id)` into your game's command queue, silently ignoring stale or unsupported requests and publishing state changes through the next regular update.

## Performance Budget, Trade-offs & Verification

- **Complexity & Memory:** A full staged validation walk touches $N$ reachable records and $N - 1$ loaded edges, costing $O(N + U)$ topology work for $U$ incoming records with $O(N)$ pointer/reference overhead if immutable node payloads are shared. Deep trees with naive ancestor walks or repeated sibling clipping checks can add overhead during rapid scrolling; profile snapshot builds, focus-only updates, reparenting batches, and scroll bursts independently.
- **Common Pitfalls:**
  - *Disappearing subtrees:* Replacement records must include the parent's full ordered child list; omitting it detaches the branch.
  - *Focus errors on grafts:* Focusing a graft whose subtree snapshot has not arrived yet is invalid—always publish parent grafts before subtree snapshots.
  - *Unexpected offscreen nodes:* Scroll containers intentionally expose one adjacent sibling past the clip boundary so assistive navigation can scroll into view.
  - *Notification floods:* Unstable widget IDs or diffing raw records without checking projected-view equality can spam screen readers.
- **Verification Checklist:**
  - Build a fixture with a focused host, a main window containing a graft targeting a `ScrollView` clipped to `[0, 30] × [0, 30]`, and three stacked buttons at `y = [-20, -10]`, `[-10, 0]`, and `[0, 10]`: verify button 3 (overlapping) and button 2 (edge-adjacent neighbor) remain exposed while button 1 is pruned.
  - Re-run every update batch with its node record array reversed and assert identical exposed hierarchy and reported focus.
  - Blur the host window and verify a single focus transition clears reported focus while retaining stored keyboard focus.
  - Replay an identical valid batch and confirm zero emitted change notifications; move a graft to a new parent in one batch and verify preserved subtree IDs; push a subtree before its graft or focus an unloaded graft and assert atomic rejection.

## Source & Licensing

- **Repository:** [https://github.com/AccessKit/accesskit](https://github.com/AccessKit/accesskit)
- **License:** BSD-3-Clause (verify exact terms and any dual-licensing notes in the upstream repository before shipping).
