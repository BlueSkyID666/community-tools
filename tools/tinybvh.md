---
title: tinybvh
tagline: Single-header C/C++ BVH builder and ray tracer featuring SIMD binned-SAH trees and Bonsai grid-partitioned parallel construction.
kind: library
category: rendering-lighting
platforms:
  - cpp
  - universal
tags:
  - bvh
  - ray-tracing
  - path-tracing
  - sah
  - simd
  - spatial-acceleration
  - cpp
license: MIT
repo_url: https://github.com/jbikker/tinybvh
demo_url: ""
image_url: https://raw.githubusercontent.com/jbikker/tinybvh/main/images/combined.jpg
install_cmd: git clone https://github.com/jbikker/tinybvh.git
author:
  github: jbikker
  name: Jacco Bikker
  url: https://github.com/jbikker
agent_prompt: |
  Integrate jbikker/tinybvh or port its Bonsai grid-partitioned binned-SAH BVH builder into this game engine, lightmap baker, or WebGPU/WASM ray tracer.
  1. First read the upstream README and MIT LICENSE at https://github.com/jbikker/tinybvh.
  2. Inspect the key builder kernels: `tiny_bvh_arm_float.h` (`PrepareSIMDBuildFragSlice`, `PrepareSIMDBuild`, `neon_binIdx`, `BuildSIMDBinTask`, `tinybvh_split_tiny`, `keepSplitting`, `PROCESS_PLANE`, `AllocNodePair`) and `tiny_bvh_x86_float.h` (`BonsaiHQClassify`, `BonsaiHQDistribute`, `BonsaiHQDistributeFrag`, `ClipFragToBins`, `SplitFragMask`).
  3. Ask the user before adding dependencies or overwriting files; confirm whether to drop in the single-header C++ library directly or implement a clean TypeScript/Rust/WGSL port of the grid-bucketed binned-SAH builder + median join.
  4. Preserve single-space mesh/ray coordinates, AABB-midpoint binning (not vertex mean), recomputed child bounds after partitioning, half-open leaf ranges referencing original triangle IDs, and bounded spatial split duplication (<= 10% extra refs when enabled).
  5. Verify with an analytic 6-triangle fixture (`z=0`, `x = 0,0,0,4,4,12`): confirm the joined tree has 5 nodes and leaves `{0,1,2}`, `{3,4}`, `{5}`, a ray from `(12.25, 0.25, 1)` along `(0, 0, -1)` hits ID `5` at `t=1, u=v=0.25`, single- vs. multi-worker builds match, and fixed-seed ray batches match brute-force intersection within `1e-5 * max(1, |t|)`.
verify_note: Reviewed jbikker/tinybvh NEON/AVX binned-SAH subtree kernels and Bonsai HQ spatial clipping/classification routines.
capabilities:
  - lighting-post-processing
  - global-illumination
  - foliage-vegetation
  - wind-simulation
  - ray-tracing
  - reflections
  - character-realism
  - skeletal-rigging
search_terms:
  - photorealistic lighting
  - real-time rendering
  - realistic vegetation
  - procedural foliage
  - global illumination
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - WebGPU performance
technology:
  - C++
  - WebAssembly
threejs_integration: ready
related:
  - kajiya
  - spark
  - zetaray
  - uikit
---

> Open-source project by **[jbikker](https://github.com/jbikker)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Fast BVH construction unlocks real-time ray queries everywhere in modern game development: visibility tests for AI line-of-sight, baked lightmaps, audio occlusion rays, procedural foliage scattering, and WebGPU path-traced previews. **tinybvh** is Jacco Bikker's dependency-free, single-header C/C++ BVH library engineered for maximum ray throughput and rapid rebuilds—featuring SIMD 8-bin Surface Area Heuristic (SAH) construction alongside **Bonsai** grid-partitioned parallel building and high-quality spatial triangle clipping.

For **Directed Lighting** lightmap/probe bakers, headless **Directed Workbench** ray-picking/collision checks, or WASM-compiled ray tracers paired with Three.js/WebGPU, tinybvh gives you both a drop-in native library and a clean algorithmic blueprint for multi-threaded SAH trees.

## Technical Architecture & Key Source Files

tinybvh achieves high build speeds by decoupling coarse spatial bucketing from tight, branch-minimized SIMD local tree construction:

- **AABB preparation & negated-min SIMD unions:** [`PrepareSIMDBuildFragSlice`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_arm_float.h#L170-L204) and [`PrepareSIMDBuild`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_arm_float.h#L206-L240) compute per-triangle bounds and pack negated minimums alongside positive maximums so every bounding-box union reduces to a single lane-wise SIMD `max`.
- **8-bin SAH midpoint sweeping:** [`neon_binIdx`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_arm_float.h#L107-L160) maps each fragment's AABB midpoint (not vertex average) into one of 8 bins per axis via `clamp(trunc((fragMin + fragMax - 2*m) * (8 * 0.49999 / d)), 0, 7)`. [`BuildSIMDBinTask`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_arm_float.h#L243-L277), [`keepSplitting`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_arm_float.h#L330-L379), [`PROCESS_PLANE`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_arm_float.h#L380-L432), and [`AllocNodePair`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_arm_float.h#L433-L477) build prefix/suffix box unions to score up to 21 candidate split planes in one pass, using exhaustive bipartitions for 2–4 fragments ([`tinybvh_split_tiny`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_arm_float.h#L286-L324)) and always recomputing child AABBs from emitted fragments to eliminate floating-point bin/partition disagreement.
- **High-quality spatial clipping (Bonsai HQ):** On AVX2, [`BonsaiHQClassify`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_x86_float.h#L152-L193), [`BonsaiHQDistribute`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_x86_float.h#L214-L250), [`BonsaiHQDistributeFrag`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_x86_float.h#L269-L300), [`ClipFragToBins`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_x86_float.h#L517-L569), and [`SplitFragMask`](https://github.com/jbikker/tinybvh/blob/58439efd892f6738f7ffc4e7fcf3cd50ecb9a3b2/tiny_bvh_x86_float.h#L601-L622) classify straddling triangles (`min < p < max` against doubled plane `2p`), interpolate crossing edges, pin the split coordinate, and tighten clipped child AABBs while retaining the original primitive ID on both halves.

## Integration & Implementation Playbook

1. **Validate mesh inputs and bucket by midpoint:** Check finite vertex coordinates and valid index bounds, returning an explicit empty-tree sentinel for zero triangles. Compute per-triangle closed AABBs and assign each reference to a coarse grid bucket (`2` cells per non-flat scene axis by default) using its AABB midpoint, keeping occupied buckets in lexicographic order.
2. **Build independent local SAH trees per bucket:** Dispatch one worker task per occupied bucket (or run serially on single-threaded JS/WASM). Score splits with $C_{\text{trav}} + C_{\text{int}} \cdot (N_L H(L) + N_R H(R)) / H(\text{parent})$ where $H(B) = d_x d_y + d_y d_z + d_z d_x$, accepting only when strictly below leaf cost $N \cdot C_{\text{int}}$ (starting with $C_{\text{trav}} = C_{\text{int}} = 1$ and skipping axes narrower than $10^{-7}$ times root extent).
3. **Join local subtree roots deterministically:** Once all cell builds complete, recursively sort cell roots by box midpoint along the axis of widest midpoint spread (tie-breaking `X/Y/Z`, then cell key), split at the median, union child bounds at each interior node, and emit zero empty or unary nodes.
4. **Publish immutable snapshots for traversal:** Keep source vertex/index buffers alive while the BVH is read. Traverse the joined root using slab tests ordered by nearest hit $t$ for primary rays and bounded any-hit early-out for shadow/occlusion rays, always intersecting the original triangle geometry in leaves.
5. **Gate spatial splitting behind an explicit budget:** Bring up and validate the object-only builder first; when adding spatial splits to tame giant architectural triangles, cap extra references at `10%` of the input count (allocated proportionally per cell) and require strict SAH improvement with both sides non-empty.

## Performance Budget, Trade-offs & Verification

- **Build & memory budget:** A binned node with $M$ references costs $3M$ bin updates, up to 21 boundary evaluations, and $M$ partition moves; each worker's raw 3-axis × 8-bin scratch table fits in just **864 bytes** (hot in L1 cache). With $F$ final leaf references, a 32-byte binary BVH node layout occupies at most $(2F - 1) \times 32 + 4F$ bytes (~6.8 MB for 100k triangles).
- **Common pitfalls:** Setting a cell's node box to the *nominal grid cell* instead of the actual union of its references misses triangles protruding across cell borders. Failing to recompute child bounds after partitioning causes rare ray misses when floating-point rounding disagrees with the bin formula. Enabling unbounded spatial splitting balloons triangle tests and VRAM on finely tessellated props.
- **Verification checks:**
  - *6-triangle analytic fixture:* Six unit right triangles in $z = 0$ at $x = 0, 0, 0, 4, 4, 12$ (IDs `0–5`). Assert the joined tree has exactly 5 nodes with leaves `{0, 1, 2}`, `{3, 4}`, `{5}` (identical on 1 and 4 workers), and that ray `(12.25, 0.25, 1)` along `(0, 0, -1)` hits ID `5` at $t = 1$ with barycentrics $u = v = 0.25$.
  - *Straddling & edge cases:* Verify empty input, single triangle, coincident triangles, and grid-boundary midpoints. For an HQ plane at $x = 1$, confirm `[0, 1]` and `[1, 2]` do *not* straddle while `[0, 2]` does.
  - *Brute-force parity:* Compare scalar, SIMD, and spatial-split builds against a brute-force triangle scan on a seeded mesh + ray batch, asserting exact hit/miss agreement and nearest $t$ within $10^{-5} \cdot \max(1, |t|)$, plus strict parent-contains-child AABB containment.

## Source & Licensing

- **Repository:** [jbikker/tinybvh](https://github.com/jbikker/tinybvh)
- **License:** MIT — permissive for commercial games, indie tools, and WASM/WebGPU ports.
