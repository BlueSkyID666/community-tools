---
title: OffsetAllocator
tagline: Fast O(1) float-binned suballocator for GPU buffers, bindless pools, and virtual heaps using 256 size classes, hierarchical bitmaps, and neighbor coalescing.
kind: library
category: cli-pipeline
platforms:
  - cpp
  - universal
tags:
- memory-allocator
- suballocator
- gpu-buffers
- webgpu
- vulkan
- performance
- cpp
- data-structures
license: MIT
repo_url: https://github.com/sebbbi/OffsetAllocator
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/sebbbi/OffsetAllocator.git
author:
  github: sebbbi
  name: Sebastian Aaltonen
  url: https://github.com/sebbbi
agent_prompt: |
  Integrate OffsetAllocator or port its O(1) float-binned suballocator from https://github.com/sebbbi/OffsetAllocator into my game engine or WebGPU buffer manager.
  1. Read the upstream README and MIT LICENSE first.
  2. Inspect `offsetAllocator.hpp` (`NUM_LEAF_BINS`, `Node`) and `offsetAllocator.cpp` (`uintToFloatRoundUp`, `floatToUint`, `reset`, `allocate`, `reminderSize`, `combinedNodeIndex`, `insertNodeIntoBin`, `removeNodeFromBin`, `storageReportFull`).
  3. Ask before adding files/dependencies or modifying my resource manager, and confirm target language (C++ directly, Rust, or TypeScript for WebGPU/Three.js mega-buffers).
  4. Preserve out-of-band metadata ownership (returning `(offset, metadataIndex)` without touching managed memory), round-down insertion / round-up search across 256 3-bit-mantissa bins, 32-bit top + 8-bit leaf occupancy bitmasks, physical neighbor coalescing on free, and the cursor-0 metadata guard.
  5. Verify with the exact arena fixture (`C=8`, arena length `65`): allocate `17` (`offset=0`, tail `[17,65)` in class `28`), allocate `16` (`offset=17`, tail `[33,65)`), free both confirming full merge back to `[0,65)` with compact report `(65, 64)`; also verify request `65` fails cleanly in a fresh `65`-unit arena (class `33 > 32`) and cursor-0 exhaustion under `C=3, length=64`.
verify_note: Reviewed sebbbi/OffsetAllocator 256-bin float encoding, bitmap lookup, tail splitting, and neighbor-coalescing implementation at commit 3610a73.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - procedural-cities
  - living-cities
  - lod-impostors
search_terms:
  - game engine architecture
  - profiling pipeline
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
  - memory allocator
  - suballocator
  - gpu buffers
  - webgpu
technology:
  - C++
  - TypeScript
  - Vulkan
  - DirectX 12
threejs_integration: reference
related:
  - gltfjsx
  - imguizmo
  - webgpu-inspector
  - comfyui-3d-pack
---

> Open-source project by **[sebbbi](https://github.com/sebbbi)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Modern WebGPU, Vulkan, and DX12 engines pack thousands of meshes, textures, and instance buffers into large shared GPU mega-buffers to minimize bind overhead and driver allocations. Managing dynamic sub-ranges inside those mega-buffers—without touching GPU-only memory or triggering linear free-list scans—requires an **out-of-band offset allocator**. **OffsetAllocator** by Sebastian Aaltonen is a tiny, zero-heap-churn C++ library that delivers guaranteed `O(1)` allocation and `O(1)` coalescing free with minimal fragmentation.

Because the algorithm uses only integer bit manipulation and two flat metadata arrays, coding agents can port it cleanly into TypeScript (`Uint32Array`), Rust, or C++ in under a few hundred lines—making it ideal for streaming mesh pools, WebGPU storage buffer arenas, or virtual vertex/index heaps in Directed Games engines.

## Technical Architecture & Key Source Files

OffsetAllocator organizes free ranges into 256 logarithmic size classes using a custom 8-bit floating-point encoding (`5`-bit exponent + `3`-bit mantissa) paired with a two-level occupancy bitmap and doubly linked physical neighbor pointers:

- **Bin Constants & Out-of-Band Node Records:** [`offsetAllocator.hpp`](https://github.com/sebbbi/OffsetAllocator/blob/3610a7377088b1e8c8f1525f458c96038a4e6fc0/offsetAllocator.hpp#L14-L93) defines `NUM_LEAF_BINS` (256 total bins: 32 top groups × 8 leaf bins) and `Node` storing `dataOffset`, `dataSize`, bin prev/next links, physical left/right neighbor indices, and a `used` flag.
- **Custom Small-Float Bin Quantization:** [`uintToFloatRoundUp`](https://github.com/sebbbi/OffsetAllocator/blob/3610a7377088b1e8c8f1525f458c96038a4e6fc0/offsetAllocator.cpp#L26-L84) and [`floatToUint`](https://github.com/sebbbi/OffsetAllocator/blob/3610a7377088b1e8c8f1525f458c96038a4e6fc0/offsetAllocator.cpp#L86-L134) map sizes `< 8` identically (`0..7`) and larger sizes via `s = floor(log2(x)) - 3`: round-down maps to `8(s + 1) + ((x >> s) & 7)`, while round-up increments by `1` whenever any dropped lower bit is set. Storing free blocks by **round-down** class and searching from the request's **round-up** class guarantees the very first block in any occupied matching bin fits immediately—zero list traversal needed.
- **O(1) Bitmap Allocation, Splitting & Coalescing Free:** [`reset`](https://github.com/sebbbi/OffsetAllocator/blob/3610a7377088b1e8c8f1525f458c96038a4e6fc0/offsetAllocator.cpp#L169-L202) initializes the spare node stack and seeds `[0, arenaSize)`. [`allocate`](https://github.com/sebbbi/OffsetAllocator/blob/3610a7377088b1e8c8f1525f458c96038a4e6fc0/offsetAllocator.cpp#L204-L288) (`reminderSize`) scans the leaf byte and 32-bit top mask with trailing-zero counts, pops the bin head, and splices any leftover tail back between the allocated node and its right neighbor. [`combinedNodeIndex`](https://github.com/sebbbi/OffsetAllocator/blob/3610a7377088b1e8c8f1525f458c96038a4e6fc0/offsetAllocator.cpp#L290-L349) checks immediate left and right physical neighbors on free, unlinking any free neighbor via [`removeNodeFromBin`](https://github.com/sebbbi/OffsetAllocator/blob/3610a7377088b1e8c8f1525f458c96038a4e6fc0/offsetAllocator.cpp#L391-L439) and reinserting the merged range via [`insertNodeIntoBin`](https://github.com/sebbbi/OffsetAllocator/blob/3610a7377088b1e8c8f1525f458c96038a4e6fc0/offsetAllocator.cpp#L350-L389). Diagnostics live in [`storageReportFull`](https://github.com/sebbbi/OffsetAllocator/blob/3610a7377088b1e8c8f1525f458c96038a4e6fc0/offsetAllocator.cpp#L441-L485).

## Integration & Implementation Playbook

1. **Keep Managed Memory Completely Separate:** Choose your arena unit (bytes, vertices, or 256-byte aligned blocks for WebGPU uniform/storage offsets). Store the returned `(offset, metadataIndex)` handle together—always pass `metadataIndex` (never `offset`) back to `free()` and size queries, and invalidate handles on `free()` or `reset()` since recycled indices carry no generation tag.
2. **Enforce Capacity & Representable Bounds:** Require spare capacity `C >= 2` (default `131,072`) and cap arena sizes and requests at `15 × 2^28` so round-up class codes remain representable in 8 bits. Reject invalid inputs before mutating state and return `(0xFFFFFFFF, 0xFFFFFFFF)` on failure.
3. **Respect Bitmap & Cursor Guards:** Guard `allocate()` at spare-stack cursor `0` (upstream refuses allocation at cursor `0` even on exact fits so tail-splitting metadata never underflows). In bit-scan helpers (`ctz` / `clz`), never invoke hardware zero-count instructions on `0` and guard shifts against word width.
4. **Preserve Exact Neighbor Splicing:** When splitting a positive tail during `allocate()`, insert the tail into its round-down bin and splice it cleanly between the allocated node and its prior right neighbor. On `free()`, absorb a free left neighbor first (inheriting its offset), then absorb a free right neighbor, return absorbed indices to the spare stack, and reconnect surviving outer neighbors to the merged free node.

## Performance Budget, Trade-offs & Verification

- **Time & Metadata Footprint:** Every `allocate` performs at most two bitmap scans, one bin pop, and at most one tail insert; every `free` inspects two neighbors, unlinks up to two bins, and inserts one merged block (`O(1)` worst-case). With 32-bit indices, 24-byte `Node` records, and 4-byte spare-stack slots, metadata occupies `28C + 1,060` bytes (**~3.50 MiB** at default `C = 131,072`, or ~29 KB for a 1,024-node pool).
- **Trade-offs & Pitfalls:**
  - *Conservative rounding rejects tight fits:* Because free blocks round down and requests round up, a single free block of size `65` (bin `32`, lower bound `64`) will reject a request for `65` (round-up bin `33`)—this guarantees `O(1)` lookup at the cost of up to ~12.5% worst-case slack per class.
  - *Metadata exhaustion looks like OOM:* Running out of `Node` slots (`cursor == 0`) fails allocations even with abundant free bytes—track both free units and remaining node slots in telemetry.
- **Verification Checklist:**
  - *Worked Split & Merge Fixture:* With `C = 8` and arena length `65`, request `17` (rounds up to bin `17`, selects bin `32` → `offset = 0`, tail `[17, 65)` in bin `28`), request `16` (`offset = 17`, tail `[33, 65)`), free first (`free = 49`, largest class `32`), free second (merges `17 + 16 + 32` back to `[0, 65)` with compact report `(65, 64)` and one bin-32 entry in full report).
  - *Boundary & Invariant Checks:* Requesting `65` in a fresh `65`-unit arena must fail cleanly with unchanged state; with `C = 3, length = 64`, allocating `16` hits `cursor == 0` where compact report returns `(0, 0)` and a 1-unit request fails until the `16`-unit block is freed. After every mutation in tests, walk the physical neighbor chain end-to-end verifying reciprocal links, bitmap parity, and exact sum of arena length.

## Source & Licensing

- **Repository:** [sebbbi/OffsetAllocator](https://github.com/sebbbi/OffsetAllocator)
- **License:** MIT — permissive for commercial and indie games; preserve the upstream copyright and license notice.
