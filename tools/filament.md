---
title: Google Filament
tagline: Cross-platform C++ PBR rendering engine featuring CPU froxel clustered lighting, transient frame graphs, work-stealing jobs, and atlas-packed EVSM/PCSS shadows.
kind: library
category: rendering-lighting
platforms:
  - cpp
  - webgl
  - universal
tags:
  - pbr
  - rendering
  - clustered-forward
  - frame-graph
  - shadow-maps
  - job-system
  - cpp
  - webgl
license: Apache-2.0
repo_url: https://github.com/google/filament
demo_url: ""
image_url: https://raw.githubusercontent.com/google/filament/main/docs/images/samples/example_bistro1.jpg
install_cmd: git clone https://github.com/google/filament.git
author:
  github: google
  name: Google Filament Team
  url: https://github.com/google
agent_prompt: |
  Study `google/filament` before modifying the user's project.
  1. Read the repository README and confirm Apache-2.0 license compliance.
  2. Ask the user whether they want to embed Filament (native C++ or WebGL/WASM) or port one of its four core renderer architectures into a custom/WebGPU/Three.js engine:
     - CPU froxel clustered forward lighting (`filament/src/Froxelizer.cpp`, `Froxelizer.h`, `shaders/src/surface_light_punctual.fs`)
     - Reference-counted transient frame graph (`filament/src/fg/DependencyGraph.cpp`, `FrameGraph.cpp`, `PassNode.cpp`, `ResourceNode.cpp`, `FrameGraphResources.cpp`)
     - Parent-child work-stealing job system (`libs/utils/include/utils/WorkStealingDequeue.h`, `JobSystem.h`, `libs/utils/src/JobSystem.cpp`)
     - Atlas-packed filtered shadow cascades with PCF/EVSM/PCSS (`filament/src/AtlasAllocator.cpp`, `ShadowMapManager.cpp`, `ShadowMap.cpp`, `shaders/src/surface_shadowing.fs`)
  3. Confirm before adding dependencies or overwriting files.
  4. Preserve exact data contracts: X-major 16-slice logarithmic froxels (`[16-bit offset | 8-bit count]`), non-reordering sink-peel frame-graph compilation with separate liveness vs. backing-storage registration, parent-completion propagation on 1→0 transitions in the job system, and Morton quadtree atlas packing with 1-texel inset viewports and even-texel cascade snapping.
  5. Verify with isolated unit tests matching the numerical fixtures (single point light landing in froxel 1160 with word `0x00010001`, 3-pass peeled frame graph hitting 24,576-byte peak, root+2-child job barrier test, and 512-atlas directional tile snap/UV check).
verify_note: Reviewed google/filament Froxelizer, FrameGraph, WorkStealingDequeue/JobSystem, and AtlasAllocator/ShadowMapManager sources.
capabilities:
  - lighting-post-processing
  - global-illumination
  - procedural-terrain
  - hydraulic-erosion
  - reflections
  - procedural-cities
  - living-cities
search_terms:
  - photorealistic lighting
  - real-time rendering
  - procedural terrain
  - erosion landscape
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - pbr
  - rendering
technology:
  - C++
  - WebGL
  - GLSL
  - WebAssembly
threejs_integration: ready
related:
  - bgfx
  - brush
  - drei
  - falcor
---

> Open-source project by **[google](https://github.com/google)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

**Google Filament** is a battle-tested, lightweight physically based rendering engine targeting mobile, desktop, and WebGL/WASM. Beyond shipping as a ready-to-use C++/JS PBR renderer, its internal C++ and GLSL architecture is a masterclass in clean, cache-friendly graphics engineering.

For Directed Games engineers and coding agents building custom **Directed Lighting** pipelines, WebGPU render graphs, or high-throughput multi-light browser games, four Filament subsystems stand out as directly reusable blueprints: **CPU froxel clustered forward lighting**, **reference-counted transient frame graphs**, **lock-free parent-child work-stealing jobs**, and **quadtree-packed filtered shadow cascades (PCF / EVSM / PCSS)**.

## Technical Architecture & Key Source Files

### 1. CPU Froxel Clustered Forward Shading
Bins punctual point and spot lights into a 3D frustum-aligned voxel ("froxel") grid on the CPU so forward fragment shaders loop only over local lights:
- **Adaptive grid layout & logarithmic depth slices** ([`FROXEL_SLICE_COUNT`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/Froxelizer.cpp#L81-L112), [`computeFroxelLayout`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/Froxelizer.cpp#L286-L325), [`updateBoundingSpheres`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/Froxelizer.cpp#L328-L385), [`mDistancesZ`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/Froxelizer.cpp#L445-L488), [`findSliceZ`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/Froxelizer.cpp#L599-L625)): Fits up to 8,192 cells across 16 logarithmic Z slices (`lightNear = 5`, `lightFar = 100`) and caches each cell's enclosing sphere from plane-triple intersections.
- **Staged sphere/cone binning & deduplicated byte records** ([`froxelizePointAndSpotLight`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/Froxelizer.cpp#L686-L738), [`froxelizeAssignRecordsCompress`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/Froxelizer.cpp#L746-L798), [`spherePlaneIntersection`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/Froxelizer.cpp#L939-L992), [`sphereConeIntersectionFast`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/Froxelizer.cpp#L994-L1021), [`FroxelEntry`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/Froxelizer.h#L138-L174)): Scatters lights into sharded 32-bit bitmasks, compresses identical adjacent/previous-row spans into a 64 KiB byte-index record buffer (reserving offset `0` for an all-lights overflow fallback), and packs each cell as `(offset << 16) | count`.
- **Forward shader evaluation** ([`getFroxelCoords`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/shaders/src/surface_light_punctual.fs#L23-L56), [`getLightIndex`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/shaders/src/surface_light_punctual.fs#L69-L115), [`evaluatePunctualLights`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/shaders/src/surface_light_punctual.fs#L157-L211)): Maps viewport XY and screen Z directly into an X-major cell index and iterates only the assigned byte IDs.

### 2. Reference-Counted Transient Frame Graph
Declaratively strips dead render passes and schedules transient render-target creation/retirement in declaration order:
- **Sink-peeling dependency cull** ([`cull`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/fg/DependencyGraph.cpp#L104-L142), [`isAcyclic`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/fg/DependencyGraph.cpp#L250-L290), [`makeTarget`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/fg/DependencyGraph.cpp#L295-L306)): Counts outgoing edges, peels unpinned zero-outdegree nodes backward, and leaves only pinned targets (side-effecting passes, imported writes, present node) and their prerequisites without reordering passes.
- **Versioned virtual resources & attachment discard inference** ([`registerResource`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/fg/FrameGraph.cpp#L156-L194), [`createNewVersion`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/fg/FrameGraph.cpp#L327-L369), [`writeInternal`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/fg/FrameGraph.cpp#L430-L477), [`discardStart`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/fg/PassNode.cpp#L195-L254), [`discardEnd`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/fg/PassNode.cpp#L125-L176)): Separates graph-node liveness from backing-resource allocation (so a surviving pass that writes an unused secondary attachment still gets backing storage during execution), computes inclusive `[firstUser, lastUser]` lifetimes, and automatically emits tile-friendly `discardStart` / `discardEnd` hints.

### 3. Parent-Child Work-Stealing Job System
Runs fine-grained engine tasks across up to 32 worker slots with hierarchical completion tracking:
- **Chase-Lev lock-free work-stealing deque** ([`getCount`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/libs/utils/include/utils/WorkStealingDequeue.h#L47-L101), [`pop`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/libs/utils/include/utils/WorkStealingDequeue.h#L109-L166), [`steal`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/libs/utils/include/utils/WorkStealingDequeue.h#L177-L211)): 16,384-entry ring per worker where owners push/pop the newest end and thieves CAS-steal the oldest end, with single-winner arbitration on the final item.
- **Hierarchical completion & waiter-assisted execution** ([`runningJobCount`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/libs/utils/include/utils/JobSystem.h#L54-L113), [`put`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/libs/utils/src/JobSystem.cpp#L433-L483), [`execute`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/libs/utils/src/JobSystem.cpp#L587-L638), [`finish`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/libs/utils/src/JobSystem.cpp#L641-L679), [`waitAndRelease`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/libs/utils/src/JobSystem.cpp#L770-L825)): Packs unfinished body/child counts (24 bits) and waiter counts (8 bits) into one atomic word, propagates completion upward strictly on the `1 -> 0` transition, spills a 1-slot per-thread hot cache into the ring, and lets waiting threads help drain ready work instead of stalling idle.

### 4. Atlas-Packed Filtered Shadow Cascades
Packs directional cascades, spot views, and 6-face point shadows into 2D texture arrays with rock-steady filtering:
- **Morton quadtree atlas allocator** ([`unmorton`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/AtlasAllocator.cpp#L34-L79), [`candidate`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/AtlasAllocator.cpp#L142-L195), [`allocateFromAtlas`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/ShadowMapManager.cpp#L1623-L1677)): Subdivides power-of-two array layers via Morton-coded quadtrees so mixed shadow resolutions share layers cleanly.
- **Tight frustum fitting & even-texel cascade snapping** ([`computeLightFrustumBounds`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/ShadowMap.cpp#L401-L455), [`snapLightFrustum`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/ShadowMap.cpp#L849-L883), [`getTextureCoordsMapping`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/ShadowMap.cpp#L647-L703), [`getClampToEdgeCoords`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/ShadowMap.cpp#L1286-L1317)): Intersects caster/receiver hulls with each camera slice, snaps stable cascades to an even-texel grid (`fmod((s*r + o) * N/4, 1) / (N/4)`), and insets every viewport by 1 texel with strict UV clamp bounds to prevent cross-tile bleeding.
- **PCF, EVSM & PCSS filtering** ([`gaussianMipmapPass`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/ShadowMapManager.cpp#L647-L700), [`computeDynamicVsmExponent`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/filament/src/ShadowMapManager.cpp#L1797-L1839), [`ShadowSample_PCF_Low`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/shaders/src/surface_shadowing.fs#L24-L78), [`evaluateEVSM`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/shaders/src/surface_shadowing.fs#L144-L202), [`searchLod`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/shaders/src/surface_shadowing.fs#L215-L272), [`getPointLightFace`](https://github.com/google/filament/blob/e0f90eb519105fa148c750c0f771fce2404043ed/shaders/src/surface_shadowing.fs#L485-L517)): Supports 1-tap hard PCF, 4-tap bilinear weighted PCF, separable Gaussian-blurred 4-channel exponential variance moments `(p, p², q, q²)`, and mip-accelerated PCSS penumbra estimation (LOD capped at 7).

## Integration & Implementation Playbook

1. **Match CPU and shader froxel math identically:** Keep view-space `-Z` forward, compute logarithmic depth slice `floor(clamp(16 + log2(d / lightFar) / L, 0, 15))` using the exact same `lightNear`/`lightFar` bounds on CPU and GPU, and retain per-light range/cone checks in the fragment loop so overflow fallback (offset `0`) stays visually exact.
2. **Validate frame-graph acyclicity before culling:** Always run a cycle check before sink peeling (Filament's `isAcyclic` is debug-only), reject stale version handles or unwritten transient reads eagerly, and ensure every surviving pass's *unconsumed* outputs still receive transient backing storage for the duration of that pass.
3. **Start the job system with a single mutex before going lock-free:** For a portable C++/Rust/WASM port, implement parent-child reference counting, 1-slot hot cache spilling, and waiter-assisted execution behind one mutex + condition variable first; only swap in Chase-Lev atomics once contention shows up in profiles, and guard ring push against overflow explicitly.
4. **Keep shadow atlas mips tile-safe:** Request strictly power-of-two tiles, inset viewports by 1 texel, clamp sampling UVs to tile interiors, and cap EVSM/PCSS LOD to levels that never bleed across neighboring atlas tiles (or use separate array layers per tile when custom tile-local mip generation is unavailable).

## Performance Budget, Trade-offs & Verification

- **Memory & throughput budgets:**
  - *Froxelizer:* ~256 KiB scratch shards + ~128 KiB merged masks (256 lights, 8,192 cells), uploading ≤16–64 KiB compact uniform/storage buffers per frame.
  - *Frame Graph:* `O(N + E + R)` compile time with indexed adjacency; peak transient VRAM equals the max simultaneous live-interval sum of surviving attachments.
  - *Job System:* 32 worker rings × 16,384 × 2 bytes = **1 MiB** plus ~1 MiB for 16,384 64-byte job records.
  - *Shadow Atlas:* Four 1024² RGBA16F layers with 8 mips consume **~42.7 MiB**; default PCSS issues 6 filtered texture instructions per receiver/light.
- **Common pitfalls:** Froxel record buffer overflow silently spiking fragment cost (monitor fallback counts); frame-graph resource reuse colliding with in-flight GPU frames without fences; premature job parent wakeup if completion propagates before the `1 -> 0` transition; and shadow shimmering caused by changing cascade bounding-sphere radius or snapping against a moving reference point.
- **Verification checks:**
  - *Froxelizer:* On a `128×128` viewport (`near=1, lightNear=5, lightFar=160, 8 px` tiles), place point light 0 at `(0.6875, 0.6875, -11)` radius `0.125`: assert only cell `1160` is populated with word `0x00010001`, and verify a 2-byte record cap triggers exact-fill fallback `0x00000001`.
  - *Frame Graph:* Build `P→A, A→Q, A→D, Q→S, Q→O, O→T, D→X, X→E, E→Y` with `T` pinned and 64×32 RGBA8 textures: assert only `P, Q, T` execute, `S` is still allocated before `Q` and retired after `Q`, and peak transient memory is exactly `24,576` bytes.
  - *Job System:* Spawn root `R` creating children `A` and `B`, finish `B` while holding `A` in a peer thread, verify `R`'s waiter does not unblock at readiness `0`, then release `A` and assert both child writes are visible.
  - *Shadow Atlas:* For a 256-px directional tile at `(256, 0)` in a 512 atlas, verify viewport `(257, 1, 254, 254)`, clamp `(256.5, 0.5, 511.5, 255.5)/512`, and snap offset `5/254 -> 4/254` within `1e-6`.

## Source & Licensing

- **Repository:** [google/filament](https://github.com/google/filament)
- **License:** Apache-2.0 — free for commercial, mobile, desktop, and web games under Apache-2.0 terms.
