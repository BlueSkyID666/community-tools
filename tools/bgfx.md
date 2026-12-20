---
title: bgfx
tagline: Cross-platform rendering library featuring packed 64-bit draw/compute sort keys and radix-sorted command submission for low-overhead frame ordering.
kind: library
category: rendering-lighting
platforms:
  - cpp
  - webgl
  - webgpu
tags:
- rendering
- draw-calls
- sort-keys
- radix-sort
- graphics-api
- cpp
- webgpu-architecture
- performance
license: BSD-2-Clause
repo_url: https://github.com/bkaradzic/bgfx
demo_url: ""
image_url: https://repository-images.githubusercontent.com/3925242/a4566200-912a-11ea-984f-c387546a3126
install_cmd: git clone https://github.com/bkaradzic/bgfx.git
author:
  github: bkaradzic
  name: Branimir Karadžić
  url: https://github.com/bkaradzic
agent_prompt: |
  Integrate bgfx or port its 64-bit draw/compute sort-key and radix-sort submission pipeline from https://github.com/bkaradzic/bgfx into my renderer.
  1. Read the upstream README and BSD-2-Clause LICENSE first.
  2. Inspect `src/bgfx_p.h` (`kSortKeyDrawTypeProgram`, `kSortKeyComputeSeqShift`, `encodeDraw`, `remapView`, `setState`) and `src/bgfx.cpp` (`renderItemIdx`, `encodeCompute`, `remapSortKeys`, `radixSort`, `m_sortValues`).
  3. Ask before adding dependencies or overwriting existing renderer files, and confirm whether we are linking bgfx natively or porting the unsigned 64-bit key encoder + 8-pass LSD radix sort to my engine (e.g., TypeScript `BigUint64Array` / WebGPU or C++).
  4. Preserve unsigned lexicographic bit ordering (view → compute/draw kind → layout/blend/alpha-ref/program/depth or sequence), atomic view-rank remapping, capacity checks, and index-coupled scattering.
  5. Verify with unit tests covering the 4-item view-swap fixture (`views 0/2` swapped → sorted indices `[2, 1, 0, 3]`), unsigned depth endpoints (`0` and `4294967295`) in ascending/descending modes, duplicate-key stability, and a randomized comparison against a tuple-based reference sort.
verify_note: Reviewed bkaradzic/bgfx 64-bit sort key encoding, view remapping, and radix sort submission path at commit 885f53c.
capabilities:
  - lighting-post-processing
  - global-illumination
  - reflections
  - procedural-cities
  - living-cities
  - destruction-fracture
  - environmental-interaction
  - webgpu-optimization
search_terms:
  - photorealistic lighting
  - real-time rendering
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - WebGPU performance
  - draw call optimization
technology:
  - C++
  - WebGL
  - WebGPU
threejs_integration: reference
related:
  - rtxpt
  - spector-js
  - drei
  - singularity
---

> Open-source project by **[bkaradzic](https://github.com/bkaradzic)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

As a scene scales to thousands of meshes, shadow cascades, transparent particles, and compute dispatches, sorting render commands cleanly—without copying heavy draw payloads or thrashing GPU pipeline state—becomes a core architectural bottleneck. **bgfx** is a battle-tested, cross-platform C/C++ graphics library whose command submission layer solves this cleanly: every draw and compute command is tagged with a packed unsigned 64-bit sort key paired with a lightweight command slot index, then ordered in linear time via radix sort.

Whether you are integrating bgfx directly in a native C++ engine or porting its sort-key architecture into a custom WebGPU or Three.js render graph (such as multi-pass shadow, lighting, or transparent passes in Directed Lighting), this pattern decouples gameplay submission order from optimal GPU execution order. Systems can submit draws concurrently in arbitrary order while the renderer guarantees compute-before-draw dependencies, view ordering, opaque material batching, and back-to-front alpha sorting.

## Technical Architecture & Key Source Files

bgfx encodes lexicographic priority directly into the bit layout of a `uint64_t` so a plain unsigned ascending sort enforces every rendering constraint in one pass:

- **Bit-Field Layouts & Encoding:** [`src/bgfx_p.h`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx_p.h#L1443-L1511) defines the shift constants (`kSortKeyDrawTypeProgram`, `kSortKeyComputeSeqShift`, and companion draw/compute masks) alongside [`RenderItemCount`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx_p.h#L268-L272). The highest bits hold the view ID, followed by a 1-bit kind discriminator (`0` for compute, `1` for draw) so compute dispatches execute before draws within the same view. Draw keys add a 2-bit sort mode tag supporting three layouts:
  - *Program-first (layout 0):* blend class → alpha-reference presence → shader program → depth.
  - *Depth-first (layout 1):* depth → blend class → alpha-reference presence → shader program.
  - *Sequential (layout 2):* submission sequence → blend class → alpha-reference presence → shader program.
  Compute keys omit the layout tag and pack sequence ahead of program directly below the kind bit.
- **Key Packing, State Extraction & View Remapping:** [`encodeDraw`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx_p.h#L1617-L1667), [`remapView`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx_p.h#L1669-L1724), [`m_depth`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx_p.h#L1726-L1741), [`m_viewOrder`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx_p.h#L4688-L4708), and [`setState`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx_p.h#L5009-L5035) map blend state bytes into a 2-bit transparency class (`0` opaque, `2` specific additive/alpha blend modes, `1` other blends) and pack 1-bit alpha-test flags alongside depth and program IDs.
- **Submission Queue & Radix Sort:** [`src/bgfx.cpp`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx.cpp#L1664-L1739) reserves frame slots (`renderItemIdx`, `m_renderItem`), [`encodeCompute`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx.cpp#L1785-L1824) packs compute keys, [`remapSortKeys`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx.cpp#L1865-L1875) substitutes logical view IDs with their runtime execution ranks (dispatched with a 16,384-item grain), and [`radixSort`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx.cpp#L1914-L1927) sorts key/index pairs (`m_sortValues` at [`bgfx.cpp#L1988-L2001`](https://github.com/bkaradzic/bgfx/blob/885f53c938896cda9623203a9c02569284453794/src/bgfx.cpp#L1988-L2001)) in scratch buffers without relocating render payloads.

## Integration & Implementation Playbook

To port bgfx's sort-key pipeline into a browser/WebGPU (`BigUint64Array` + `Uint32Array`) or native renderer:

1. **Lock Bit Widths & Validate at Startup:** Allocate bit fields downward from bit 63 in priority order. A practical default layout uses 8 view bits (256 views), 1 kind bit, 2 draw-layout bits, 2 blend bits, 1 alpha-ref bit, 10 program bits (1,024 pipelines), 32 unsigned depth bits, and 16 sequence bits—asserting at startup that every layout fits within 64 bits without overlap and capacities are powers of two.
2. **Reserve Slot & Encode Unsigned Keys on Submission:** Store the immutable draw/compute payload at index `slot`, encode the key using unsigned shifts and masks, and reject submissions once frame capacity is reached. For `DepthDescending` sorting (e.g., back-to-front translucency), invert the 32-bit unsigned depth via `0xFFFFFFFF - depth` prior to packing.
3. **Seal the Frame & Remap View Order:** Once producers finish, validate and snapshot the logical-view-to-rank permutation and its inverse. Rewrite only the top view bits of every accepted key to its execution rank and initialize the parallel index array to `[0, 1, ..., N-1]`.
4. **Run an 8-Pass LSD Radix Sort:** For passes `j = 0..7`, histogram the 8-bit digit `(key >> (8 * j)) & 0xFF` across 256 buckets, convert counts to exclusive prefix sums, scatter `(key, slotIndex)` pairs into ping-pong scratch arrays, and swap buffers. Skip sorting when `N < 2` (still remapping a single item's view).
5. **Replay Sorted Pairs in the Backend:** Iterate through the sorted pairs, invert the rank back to the logical view to bind render passes/targets, branch on the kind bit for compute vs. draw, and read the command payload via `slotIndex`. Remember that `0` is a valid sort key, never a sentinel.

## Performance Budget, Trade-offs & Verification

- **Time & Memory Complexity:** An 8-pass LSD radix sort visits `N` keys for histogramming and `N` pairs for scattering per pass (`O(N)` deterministic cost regardless of key distribution). Double-buffered 8-byte keys + 4-byte indices plus a 256-entry `uint32` histogram require `24N + 1,024` bytes (about **385 KiB** for 16,384 commands), plus `8N` bytes if submitted keys are retained separately.
- **Trade-offs & Pitfalls:**
  - *Signed arithmetic bugs:* Using signed 64-bit comparisons or signed shifts corrupts view order and depth extremes (`0` vs `0xFFFFFFFF`). Always use unsigned integer types (`uint64_t` / `BigUint64Array`).
  - *Sequential draw vs. compute ordering:* Because the kind bit sits above the layout and sequence fields, sequential mode preserves draw order within a view rather than interleaving draws before compute dispatches—inspect both kind and sequence when debugging GPU barrier dependencies.
  - *Payload mismatch:* Every radix scatter must move the paired `slotIndex` alongside its key; dropping the index silently executes the wrong draw call.
- **Verification Checklist:**
  - Validate exact bit-packed keys and output ordering with a 4-item fixture swapping logical views `0` and `2`: compute in view `2` (`0x0000010020000000`) must precede opaque/alpha-ref draw (`0x0084050000000900`), which precedes blended draw (`0x0088030000000700`), followed by view `0` at rank `2` (`0x0280000000000000`), yielding sorted indices `[2, 1, 0, 3]`.
  - Test depth endpoints `0` and `4,294,967,295` under both ascending and descending modes.
  - Fuzz-test against a stable tuple-based reference sort over identical keys, empty/singleton frames, and capacity-overflow submissions to guarantee stability and zero out-of-bounds writes.

## Source & Licensing

- **Repository:** [bkaradzic/bgfx](https://github.com/bkaradzic/bgfx)
- **License:** BSD-2-Clause — permissive for commercial and open-source games with attribution and license retention.
