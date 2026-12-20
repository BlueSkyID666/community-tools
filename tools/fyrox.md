---
title: Fyrox
tagline: Rust 3D/2D game engine featuring stateful dynamic plugin hot-reloading and format-agnostic bidirectional visitor serialization for scenes and saves.
kind: library
category: cli-pipeline
platforms:
  - rust
tags:
- hot-reload
- serialization
- save-load
- scene-graph
- rust
- game-engine
- dynamic-plugins
- asset-pipeline
license: MIT
repo_url: https://github.com/FyroxEngine/Fyrox
demo_url: ""
image_url: https://repository-images.githubusercontent.com/178597005/d0bd040c-ec14-441e-9d71-76250f10a07e
install_cmd: cargo add fyrox
author:
  github: FyroxEngine
  name: FyroxEngine
  url: https://github.com/FyroxEngine
agent_prompt: |
  Integrate Fyrox or port its stateful plugin hot-reload or bidirectional visitor serialization architecture from https://github.com/FyroxEngine/Fyrox into my game project.
  1. Read the upstream README and MIT LICENSE first.
  2. Ask whether I want to adopt Fyrox directly or port either (a) frame-boundary stateful module hot-reloading or (b) bidirectional named-tree binary/text scene serialization into my stack (Rust, C++, or TypeScript). Ask before adding dependencies or overwriting files.
  3. Inspect the upstream sources:
     - Hot reload: `fyrox-impl/src/plugin/dylib.rs` (`PluginEntryPoint`, `try_copy_library`, `fill_and_register`), `fyrox-impl/src/engine/hotreload.rs` (`SceneState`, `take_reserve`, `deserialize_into_scene`, `on_connected_to_graph`), and `fyrox-impl/src/engine/mod.rs` (`handle_plugins_hot_reloading`, `prepare_to_reload`, `on_loaded`).
     - Serialization: `fyrox-core/src/visitor/mod.rs` (`CURRENT_VERSION`, `RegionGuard`, `Visit`, `enter_region`, `load_from_memory`), `reader/binary.rs`, `writer/binary.rs`, and `writer/ascii.rs`.
  4. When porting, keep filesystem watching strictly signaling-only (swap on the engine thread at a frame boundary), stage deserialization into an isolated scene before publishing, and enforce bounded allocation and depth limits.
  5. Verify with automated tests: hot-swap two plugin revisions preserving node handles `(4,1)` and script slot `1` while advancing the updated behavior; round-trip the 55-byte `FBAF` binary and `FTAX:0;` text fixture (`Scene.X = 300`), reject truncated streams and duplicate writes, and enforce max nesting depth.
verify_note: Reviewed FyroxEngine/Fyrox dynamic plugin hot-reload and visitor binary/text serialization modules at commit ab0bc08.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - procedural-cities
  - living-cities
search_terms:
  - game engine architecture
  - profiling pipeline
  - procedural cities
  - urban environments
  - hot reload
  - serialization
  - save load
  - scene graph
  - rust
  - game engine
technology:
  - Rust
threejs_integration: reference
related:
  - comfyui-3d-pack
  - comfyui-hunyuan3dwrapper
  - comfyui-trellis2
  - enkits
---

> Open-source project by **[FyroxEngine](https://github.com/FyroxEngine)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Fast iteration loops and durable save/scene formats are the backbone of sustainable indie production. **Fyrox** is a full-featured Rust game engine whose core architecture offers two production-hardened patterns that translate directly to custom engines and Directed Workbench workflows: frame-boundary stateful plugin hot-reloading and single-definition bidirectional visitor serialization.

Instead of rebuilding an entire game state from scratch after editing gameplay code, Fyrox serializes only plugin-owned nodes and scripts, swaps the compiled shared library at a safe frame boundary, and reconstructs them at their exact scene handles and script indices. Under the hood, that hot-reload capability rests on the same `Visit` abstraction that powers both compact binary (`FBAF`) and human-readable text (`FTAX`) save/scene files—meaning a single traversal method defines read and write schemas simultaneously.

## Technical Architecture & Key Source Files

### Stateful Dynamic Plugin Hot-Reload

When watching is active, Fyrox monitors the compiled plugin binary on a background watcher that sets a relaxed atomic flag without loading code off-thread. At a frame boundary after post-update, the engine copies the new artifact to a `.module` load path, inspects live scenes and loaded model prefabs against assembly ownership in the type constructor registry, detaches matching whole nodes (with reservation tickets) or individual script slots without compacting indices, unloads the old library, loads the replacement, registers updated factories, and deserializes every object back into its original handles.

- Dynamic library staging & entry point: [`dylib.rs`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-impl/src/plugin/dylib.rs#L44-L79) (`PluginEntryPoint`), [`source_lib_path` / `need_reload_clone`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-impl/src/plugin/dylib.rs#L139-L212), [`fill_and_register`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-impl/src/plugin/dylib.rs#L226-L277), and [`try_copy_library`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-impl/src/plugin/dylib.rs#L311-L346).
- Scene/prefab state capture & handle-preserving restore: [`hotreload.rs`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-impl/src/engine/hotreload.rs#L46-L239) (`SceneState`, `take_reserve`, `deserialize_into_scene`, `deserialize_into_prefab_scene`) and graph rewiring in [`on_connected_to_graph` / `make_reading_visitor`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-impl/src/engine/hotreload.rs#L257-L366).
- Engine reload lifecycle & dependency refresh: [`engine/mod.rs`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-impl/src/engine/mod.rs#L1567-L1601) (`handle_plugins_hot_reloading`), [`ResourceDependencyGraph`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-impl/src/engine/mod.rs#L2256-L2304), and [`prepare_to_reload` through `on_reloaded`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-impl/src/engine/mod.rs#L2498-L2785).

### Bidirectional Visitor Serialization (`FBAF` & `FTAX`)

A `Visitor` operates in either write or read mode over an arena of named nodes rooted at `__ROOT__`. Entering a named child returns a RAII `RegionGuard` that always restores the parent cursor on drop—including error exits—while field lookups scan only the active node (fields and child regions live in separate namespaces). One `Visit` method per game type drives both persistence directions, decoupled from two wire backends: little-endian binary (`FBAF` + `u32` version + tagged fields, emitting siblings via a LIFO stack) and indented ASCII text (`FTAX:<ver>;` with bracketed typed fields and braced children).

- Core visitor cursor, region guards & magic-header dispatch: [`visitor/mod.rs`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-core/src/visitor/mod.rs#L85-L269) (`CURRENT_VERSION`, `BinaryBlob`, `RegionGuard`), [`Visit` / `enter_region` / `leave_region`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-core/src/visitor/mod.rs#L413-L716), and [`load_from_memory`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-core/src/visitor/mod.rs#L755-L830).
- Binary & text encoders/decoders: [`reader/binary.rs`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-core/src/visitor/reader/binary.rs#L63-L270), [`writer/binary.rs`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-core/src/visitor/writer/binary.rs#L48-L285), and [`writer/ascii.rs`](https://github.com/FyroxEngine/Fyrox/blob/ab0bc08d4fbd22c6463242f66fc60c6b2481582c/fyrox-core/src/visitor/writer/ascii.rs#L33-L260).

## Integration & Implementation Playbook

1. **Design Stable Handles & Ownership Metadata:** Assign every scene node a `(slot, generation)` handle and keep per-node script arrays index-addressed without compaction during reloads. Tag every registered type factory with its owning module/assembly ID.
2. **Stage Plugin Swaps Defensively:** Copy each build to a versioned load path rather than overwriting in-place. On a frame boundary, serialize matching nodes/scripts before mutating live state, unregister old factories and render passes, load the new module (prefer a versioned C ABI boundary in portable engines instead of cross-binary Rust trait objects), register new factories, restore prefabs before live scenes, and invoke post-load hooks only after every object reconnects. Keep the previous module mapped until decoding succeeds if you want atomic fallback.
3. **Unify Read/Write Schemas With Scoped Visitors:** Back your serializer with an arena rooted at `__ROOT__` and RAII region guards that restore the cursor even on error. Enforce exact tag matching (`u32`, finite `f32`, `bool`, byte blobs), reject duplicate field/child writes, and never implicitly default a type mismatch.
4. **Stage & Validate Saves Before Publishing:** Dispatch binary (`FBAF`) vs. text (`FTAX`) from the first 4 header bytes. Cap nesting depth (e.g., 64 levels) and total allocation size (e.g., 64 MiB), deserialize into a staging scene, resolve engine references via explicit stable IDs, validate invariants, and only then atomically swap the live scene (and write saves via temp-file rename).

## Performance Budget, Trade-offs & Verification

- **Reload & Serialization Costs:** Plugin reload inspects `O(C + S + K + R + P)` slots/scripts/factories/resources/passes plus at least one snapshot write/read and one binary copy (`L` bytes, up to `2L` if verifying equal-size copy collisions). Linear duplicate-name scans during serialization do `O(N²)` name comparisons across wide sibling lists (e.g., ~500k comparisons for 1,000 siblings)—add a per-node hash map index while preserving ordered output lists when serializing large worlds.
- **Common Pitfalls:**
  - *Dangling plugin callbacks on unload:* Any queued job, destructor, or event hook still referencing code in an unmapped `.so`/`.dll` crashes immediately—quiesce and drop all plugin-owned closures before unloading.
  - *LIFO binary sibling reversal:* Fyrox's binary writer pushes children onto a LIFO stack, emitting siblings in reverse order compared to text output. Always look up regions by name or persist an explicit order key if sibling sequence is semantic.
  - *Unmatched scene user data:* Upstream only retains scene user-data snapshots if the scene also owns a matching plugin node or script.
- **Verification Checklist:**
  - *Hot-Reload Fixture:* Place plugin node `(4,1)` (`val=30`) and host node `(9,2)` (host script 0 `val=5`, plugin script 1 `val=12`, plugin counter `7`, user data `8`). Swap to revision 2 (increment `+3` instead of `+1`): assert all values and handles match immediately post-reload, host script identity is preserved, and one tick brings script 1 to `15`. Also inject a missing factory and broken binary to verify atomic fallback in staged builds.
  - *Visitor Codec Fixture:* Encode `Scene { X: u32 = 300 }` under `__ROOT__`: verify exact 55-byte `FBAF` binary (`2C 01 00 00` after tag `05`) and exact text `FTAX:0;\n__ROOT__[]\n{\n\tScene[X<u32:300>]{}\n}\n`, truncate at every byte boundary `< 55` expecting clean failure without mutating live state, and verify depth `64` passes while `65` fails.

## Source & Licensing

- **Repository:** [FyroxEngine/Fyrox](https://github.com/FyroxEngine/Fyrox)
- **License:** MIT — permissive for commercial and indie games; retain upstream copyright and license notice.
