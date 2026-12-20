---
title: Frostbitten Hair WebGPU
tagline: WebGPU & TypeScript software-rasterized strand hair renderer with tiled depth binning, analytic pixel-square antialiasing, and depth-slice OIT compositing.
kind: library
category: hair-groom
platforms:
  - webgpu
tags:
  - webgpu
  - hair-rendering
  - strand-hair
  - oit
  - compute-shaders
  - wgsl
  - typescript
  - antialiasing
license: MIT
repo_url: https://github.com/Scthe/frostbitten-hair-webgpu
demo_url: ""
image_url: https://github.com/user-attachments/assets/4deeb2b0-e753-4e6a-acb5-201854214b0d
install_cmd: git clone https://github.com/Scthe/frostbitten-hair-webgpu.git
author:
  github: Scthe
  name: Scthe
  url: https://github.com/Scthe
agent_prompt: |
  Study `Scthe/frostbitten-hair-webgpu` before editing files in the user's project.
  1. Read the repository README and verify MIT license compliance.
  2. Inspect the tiled WebGPU compute strand rasterization and OIT reduction passes:
     - `src/passes/swHair/hairTilesPass.wgsl.ts` (`SHADER_PARAMS`, `INVALID_TILES_PER_SEGMENT_THRESHOLD`, `hairDepthBin`, `getHairDepthBoundsVS`)
     - `src/passes/swHair/shaderImpl/swRasterizeHair.wgsl.ts` (`projectHairSegment`, `projectHairPoint`, `interpolateHairQuad`)
     - `src/passes/swHair/hairTileSortPass.sort.wgsl.ts` (`calculateOffsetsForEachBucket`)
     - `src/passes/swHair/hairFinePass.wgsl.ts` (`ALPHA_CUTOFF`, `sliceDataOffset`, `MAX_PROCESSED_SEGMENTS`)
     - `src/passes/swHair/shaderImpl/reduceHairSlices.wgsl.ts` (`reduceHairSlices`, `isPixelDone`)
  3. Ask the user whether they want to integrate this Frostbite-style strand renderer into a WebGPU/Three.js WebGPU project or build a minimal CPU/WGSL reference first, and confirm before overwriting files or adding packages.
  4. Preserve critical graphics invariants: transform tangents as directions (`w=0`, not upstream's `w=1` point transform) in a port, apply the exact same analytic pixel-square clipping coverage test in both coarse binning and fine rasterization so thin fringes never drop, use explicit empty-head sentinels (never depth `0`), keep one unified top-left raster/depth coordinate convention, guard queue/tile indices before loading, and reset heads/counters/output every frame.
  5. Verify with deterministic checks: in one `8×8` tile with clear depth `1`, rasterize two overlapping quads over `x=[0.75, 1.25], y=[0, 3]` (area `0.5` at pixel `(1, 1)`)—red at depth `0.375` and blue at `0.4375`—in both submission orders and assert exact output `(0.5, 0, 0.25, 0.75)`; test opaque depth `0.375` leaving only red `(0.5, 0, 0, 0.5)`; verify `9×9` non-multiple viewport bounds and single-record arena overflow drops.
verify_note: Reviewed Scthe/frostbitten-hair-webgpu WGSL compute shaders for tiled strand binning, workload bucket sorting, fine rasterization, and OIT slice reduction.
capabilities:
  - hair-groom
  - strand-hair
  - webgpu-optimization
  - shader-vfx
search_terms:
  - WebGPU strand hair
  - photorealistic hair rendering
  - Frostbite hair
  - anisotropic Marschner hair
technology:
  - WebGPU
  - WGSL
  - TypeScript
threejs_integration: reference
feature_compat:
  strand-rendering: requires-port
  webgpu-compute: native
related:
  - mesh-2-hair
  - rtxcr
  - humanoit
  - charbaby
---

> Open-source project by **[Scthe](https://github.com/Scthe)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Hardware triangle rasterization struggles badly on sub-pixel hair strands: thousands of 1-pixel-wide quads suffer from 2×2 quad overdraw waste, harsh aliasing shimmer, and broken alpha-blending sort order. EA Frostbite solved this with compute-based tiled software rasterization and near-to-far depth-slice compositing.

**Frostbitten Hair WebGPU** brings that **Frostbite-style strand hair pipeline** straight to the browser in TypeScript and WGSL compute shaders. It projects camera-facing fiber ribbons into screen tiles, sorts busy tiles first for load balancing, evaluates smooth analytic coverage against opaque scene depth, and composites near-to-far premultiplied slices with early alpha saturation. For Directed Games builders crafting stylized or realistic character grooms in WebGPU or **Directed Workbench**, this repository is an invaluable modern browser reference.

## Technical Architecture & Key Source Files

The WebGPU compute pipeline spans four stages—coarse tiling, workload bucketing, fine per-tile rasterization, and near-to-far slice reduction:

- **Coarse ribbon projection & depth-bin linking** ([`SHADER_PARAMS`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/hairTilesPass.wgsl.ts#L23-L39), [`INVALID_TILES_PER_SEGMENT_THRESHOLD`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/hairTilesPass.wgsl.ts#L66-L125), [`hairDepthBin`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/hairTilesPass.wgsl.ts#L167-L217), [`getHairDepthBoundsVS`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/hairTilesPass.wgsl.ts#L220-L246), [`projectHairSegment`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/shaderImpl/swRasterizeHair.wgsl.ts#L27-L68), [`interpolateHairQuad`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/shaderImpl/swRasterizeHair.wgsl.ts#L170-L203)): Dispatches 4×32 compute lanes over `(strand, segment)`, offsets endpoints perpendicular to `(tangent × toCamera)` by fiber radius into 4-corner pixel ribbons, rejects oversized candidate tile rectangles via an area cap, depth-tests surviving samples against opaque depth (`<=` survives), and appends one segment link to each tile's nearest occupied view-depth bin while updating that bin's projected `[zMin, zMax]` extrema.
- **Workload-sorted tile queue** ([`calculateOffsetsForEachBucket` in `hairTileSortPass.sort.wgsl.ts`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/hairTileSortPass.sort.wgsl.ts#L43-L75)): Bucket-scatters nonempty tiles so heavy hair-dense tiles dispatch first, avoiding tail GPU starvation on sparse frames.
- **Fine per-tile worker & reusable slice arena** ([`ALPHA_CUTOFF`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/hairFinePass.wgsl.ts#L41-L83), [`sliceDataOffset`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/hairFinePass.wgsl.ts#L151-L202), [`MAX_PROCESSED_SEGMENTS`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/hairFinePass.wgsl.ts#L205-L264)): Persistent workgroups atomically claim tiles (1 lane per pixel), walk view-depth bins near to far, re-project linked segments once per group, write packed half-float premultiplied fragments into a per-worker slice arena, and reset the arena cleanly between bins.
- **Approximate OIT slice reduction & early exit** ([`reduceHairSlices`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/shaderImpl/reduceHairSlices.wgsl.ts#L9-L51), [`isPixelDone` in `reduceHairSlices.wgsl.ts`](https://github.com/Scthe/frostbitten-hair-webgpu/blob/4478dd129525ff7db92978178b55f760716cbd72/src/passes/swHair/shaderImpl/reduceHairSlices.wgsl.ts#L61-L78)): Walks per-pixel slices front to back, decodes packed RGBA16F pairs, accumulates front-to-back `F += (1 - F.a) * sample`, clears all slice heads (including unvisited ones), and short-circuits the tile as soon as every lane saturates at `alpha >= 0.999`.

## Integration & Implementation Playbook

1. **Fix tangent transform & unify coordinate conventions on port:** Upstream transforms tangents with homogeneous `w = 1` and flips Y (`H - y`) during coarse depth lookup; when porting, transform tangents strictly as directions (`w = 0` / normal matrix) and pick one consistent top-left coordinate space for both ribbon rasterization and opaque depth reads.
2. **Use identical analytic coverage in coarse and fine passes:** Clip each convex hair quad against each candidate pixel's unit square centered at its sample coordinates, taking clipped polygon area as analytic AA coverage `c` and polygon centroid for depth interpolation. Running the exact same coverage predicate during coarse binning guarantees delicate sub-pixel fringes are never dropped from tile lists.
3. **Start with clean baseline parameters & explicit sentinels:** Configure `8×8` tiles, `4` coarse view-depth bins (`clamp(floor(B*(d - near)/(far - near)), 0, B - 1)`), `4` slices per pixel (`clamp(floor(S*(z - zmin)/(zmax - zmin)), 0, S - 1)`), tile-area cap `64`, and alpha cutoff `0.999`. Always use an explicit empty-head sentinel—never `depth == 0`, which drops near-plane strands.
4. **Schedule passes with strict barriers and clean clears:** Each frame, clear tile heads, counts, queue cursors, and output RGBA; run opaque depth + strand animation → coarse tiling → tile sort/compaction → fine slice rasterization & reduction → premultiplied composite over opaque beauty (`hairRGB + (1 - hairAlpha) * opaqueRGB`).
5. **Guard bounds & instrument capacity drops:** Clamp partial edge tiles to viewport bounds (no out-of-range reads or writes), guard queue/sort indices *before* loading counts, and expose counters for rejected segments, dropped tile links, arena overflows, and early tile exits.

## Performance Budget, Trade-offs & Verification

- **Compute & memory scaling:** For tile side `T`, `K` candidate segment-tile pairs, and `L` admitted links, budget up to `K·T²` coarse and `L·T²` fine pixel checks before early-out. Three 32-bit words per bin or link take 12 bytes each; per fine worker, slice heads consume `4·T²·S` bytes (`1,024` bytes at `8×8` tiles, `4` slices) plus 12 bytes per packed fragment record. Remember that cross-bin overlap and within-slice ordering make this fast *approximate* OIT, not exact per-fragment sorting.
- **Common pitfalls:** Missing wispy fringes from non-conservative coarse bounds; seam cracks along opaque silhouettes from mismatched pixel-center or Y-flip conventions; invisible near-plane hair when depth `0` doubles as an empty flag; and shimmer under extreme strand overlap when slice arenas overflow silently.
- **Verification checks:**
  - *Order-independent OIT fixture:* In one `8×8` tile (clear depth `1`), submit two quads covering `x = [0.75, 1.25], y = [0, 3]` (exact clipped area `0.5` at pixel `(1, 1)`), unit opacity, red at depth `0.375` and blue at `0.4375` (orthographic view distance == normalized depth): in *both* submission orders, red lands in slice `0` and blue in slice `3`, yielding exact premultiplied output `(0.5, 0, 0.25, 0.75)`.
  - *Opaque occlusion & boundary safety:* Set opaque depth at `(1, 1)` to `0.375` and confirm only red survives `(0.5, 0, 0, 0.5)`; verify depth `0` remains visible; test a `9×9` viewport with `8×8` tiles for zero OOB writes; run an empty frame after an occupied frame and assert all-zero output; cap arena capacity at `1` with two fragments and verify `1` recorded drop.

## Source & Licensing

- **Repository:** [Scthe/frostbitten-hair-webgpu](https://github.com/Scthe/frostbitten-hair-webgpu)
- **License:** MIT — permissive for commercial and indie WebGPU/native character rendering pipelines with attribution.
