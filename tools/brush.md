---
title: Brush
tagline: Differentiable 3D Gaussian Splatting renderer and portable GPU radix argsort engine written in Rust for WebGPU and native targets.
kind: tool
category: rendering-lighting
platforms:
  - universal
  - webgpu
  - rust
tags:
  - gaussian-splatting
  - webgpu
  - rust
  - radix-sort
  - differentiable-rendering
  - tiled-rasterizer
  - 3dgs
license: Apache-2.0
repo_url: https://github.com/ArthurBrussee/brush
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/ArthurBrussee/brush.git
author:
  github: ArthurBrussee
  name: Arthur Brussee
  url: https://github.com/ArthurBrussee
verify_note: Reviewed ArthurBrussee/brush tiled differentiable Gaussian splatting renderer and portable GPU radix sort crates.
agent_prompt: |
  You are helping a game developer integrate or port techniques from ArthurBrussee/brush (https://github.com/ArthurBrussee/brush).
  1. Read the repository README and Apache-2.0 LICENSE before reusing or porting any code.
  2. Inspect the core rendering and sorting sources:
     - Projection & rasterization: crates/brush-render/src/render.rs, crates/brush-render/src/kernels/project_forward.rs, crates/brush-render/src/kernels/rasterize.rs
     - Backward pass (if training or optimizing splats): crates/brush-render/src/bwd/kernels/rasterize_backwards.rs, crates/brush-render/src/bwd/kernels/project_backwards.rs
     - Portable GPU sort: crates/brush-sort/src/lib.rs, crates/brush-sort/src/kernels.rs
  3. Ask the user whether they want to compile Brush as a Rust/WASM dependency or port the tiled splat rasterizer and/or 4-bit GPU radix argsort into their existing engine (e.g., Three.js WebGPU / WGSL compute shaders or custom Rust/wgpu renderer).
  4. Ask before adding dependencies or overwriting existing project files.
  5. Preserve exact coordinate contracts (pixel centers at integer + 0.5, row-major tile ranges, unsigned-sortable depth keys, stable multi-pass radix scatter).
  6. Verify the implementation with a deterministic 1x1 two-splat compositing test (checking both forward RGBA and order invariance), empty/edge-tile bounds tests, and CPU reference parity checks for radix argsort across block and scan-chunk boundaries.
capabilities:
  - lighting-post-processing
  - global-illumination
  - reflections
  - gaussian-splatting
  - photorealistic-environments
  - procedural-cities
  - living-cities
search_terms:
  - photorealistic lighting
  - real-time rendering
  - cinematic lighting
  - post-processing
  - photorealistic 3D scenes
  - Gaussian splatting
  - procedural cities
  - urban environments
  - webgpu
  - rust
technology:
  - WebGPU
  - Rust
  - WGSL
threejs_integration: ready
related:
  - babylon-js
  - playcanvas-engine
  - 3dgrut
  - bgfx
---

> Open-source project by **[ArthurBrussee](https://github.com/ArthurBrussee)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Real-time 3D Gaussian Splatting (3DGS) unlocks photorealistic photogrammetry backdrops, scan-based environments, and volumetric props in browser and indie games, yet many reference implementations are locked to CUDA. **Brush** solves this with a pure-Rust, cross-platform differentiable Gaussian splatting renderer built on portable GPU compute kernels—paired with a reusable, subgroup-optional GPU radix argsort.

For Directed Games teams and coding agents working in **WebGPU / WGSL**, Three.js compute pipelines, or native Rust engines, Brush offers two high-leverage building blocks:
- A clean reference for projecting anisotropic 3D Gaussians into screen-space ellipses, tiling intersections, and front-to-back alpha compositing (plus full reverse-mode differentiation if you are optimizing splat assets or relighting scenes in-engine).
- A standalone, vendor-neutral 32-bit key-value GPU radix argsort that works without CUDA warp intrinsics—useful not only for splat depth and tile sorting, but also for translucent particle sorting, spatial hashing, and BVH Morton-code builds.

## Technical Architecture & Key Source Files

Brush splits its core rendering and sorting machinery into modular Rust crates whose compute kernels map cleanly to WebGPU/WGSL or Vulkan compute pipelines.

### Differentiable Tiled Gaussian Splatting Rasterizer

Rather than rasterizing splats as alpha-blended quads through the fixed-function hardware pipeline, Brush projects Gaussians in compute, builds depth-ordered per-tile intersection lists, and composites pixels cooperatively per tile.

- **Projection & culling** ([render.rs](https://github.com/ArthurBrussee/brush/blob/d43bd1e6b232c4d85112bdf7ad1c317b3973915e/crates/brush-render/src/render.rs#L54-L100), [project_forward.rs](https://github.com/ArthurBrussee/brush/blob/d43bd1e6b232c4d85112bdf7ad1c317b3973915e/crates/brush-render/src/kernels/project_forward.rs#L40-L149)): Rejects nonfinite camera-space means, extreme depths (`> 1e10`), near pinhole depths (`< 0.01`), invalid scale/opacity logits, and degenerate quaternions (`norm² < 1e-6`). For distorted lens models, an angular visibility gate bounds `atan2(hypot(x, y), z)` against the lens limit and FOV envelope. Surviving splats normalize their quaternion, apply sigmoid opacity (with optional scale-floor and 2D covariance filter compensation), cull peaks below `1/255`, and derive tight screen-space ellipse extents from `ln(255 * p)`.
- **Tile intersection & sorting** ([render.rs](https://github.com/ArthurBrussee/brush/blob/d43bd1e6b232c4d85112bdf7ad1c317b3973915e/crates/brush-render/src/render.rs#L168-L214), [render.rs](https://github.com/ArthurBrussee/brush/blob/d43bd1e6b232c4d85112bdf7ad1c317b3973915e/crates/brush-render/src/render.rs#L280-L339)): Visible splats are sorted by camera-space depth, their per-splat tile overlap counts are gathered and prefix-scanned, and intersection records are emitted and stably sorted by tile ID so depth ordering is preserved inside every tile range.
- **Tiled forward compositing** ([rasterize.rs](https://github.com/ArthurBrussee/brush/blob/d43bd1e6b232c4d85112bdf7ad1c317b3973915e/crates/brush-render/src/kernels/rasterize.rs#L40-L189)): Pixels share projected splat records in tile batches, evaluating Mahalanobis distance `σ = 0.5 * dᵀ Q d` and effective opacity `a = min(0.999, p * exp(-σ))`, terminating front-to-back accumulation once remaining transmittance drops to `T * (1 - b) <= 1e-4`. Each tile records the maximum accepted intersection index so backward replay can trim dead tail entries.
- **Wavefront-ordered backward pass** ([rasterize_backwards.rs](https://github.com/ArthurBrussee/brush/blob/d43bd1e6b232c4d85112bdf7ad1c317b3973915e/crates/brush-render/src/bwd/kernels/rasterize_backwards.rs#L25-L389), [project_backwards.rs](https://github.com/ArthurBrussee/brush/blob/d43bd1e6b232c4d85112bdf7ad1c317b3973915e/crates/brush-render/src/bwd/kernels/project_backwards.rs#L79-L302)): Replays the trimmed forward tile ranges in 32-splat batches using diagonal pixel-rank scheduling (`pixel_rank = i - s`) to reduce splat gradients locally before atomic accumulation (via native float atomics or CAS loops), then backpropagates through the symmetric 2x2 covariance inverse (`-Q G Q`), Jacobian `J`, spherical harmonics, and world-space transforms.

### Portable GPU Radix Argsort

Brush's sorting crate implements a stable least-significant-digit (LSD) 4-bit radix argsort across 32-bit unsigned keys and 32-bit payloads using five ordered compute stages per nibble pass.

- **Pass orchestration & buffer sizing** ([lib.rs](https://github.com/ArthurBrussee/brush/blob/d43bd1e6b232c4d85112bdf7ad1c317b3973915e/crates/brush-sort/src/lib.rs#L14-L129)): Validates contiguous equal-length key/value buffers and `sorting_bits <= 32`, running `ceil(sorting_bits / 4)` passes with digit-major histogram tables (`16 * ceil(N / B)` entries) and hierarchical chunk reduction buffers.
- **Histogram, hierarchical scan & stable scatter** ([kernels.rs](https://github.com/ArthurBrussee/brush/blob/d43bd1e6b232c4d85112bdf7ad1c317b3973915e/crates/brush-sort/src/kernels.rs#L7-L289)):
  1. `sort_count_kernel`: Tallies 16 digit buckets per block in shared memory and writes them in digit-major layout.
  2. `sort_reduce_kernel` & `sort_scan_kernel`: Reduces digit rows in block-sized chunks and performs a single-workgroup exclusive scan with carry propagation across the entire flattened digit-major total sequence.
  3. `sort_scan_add_kernel`: Adds each scanned chunk seed back into per-block histograms to yield disjoint global output base offsets.
  4. Scatter (`cube_exclusive_sum`, `bin_offset_cache`): Processes stripes sequentially inside each block, running two 2-bit local stable sorts (packing four byte-sized bucket counters into a `u32`) to preserve input order among tied keys before writing to `base + rank` and incrementing cached bases.
- **Renderer wiring & large-scale tests** ([render.rs](https://github.com/ArthurBrussee/brush/blob/d43bd1e6b232c4d85112bdf7ad1c317b3973915e/crates/brush-render/src/render.rs#L168-L332), [lib.rs](https://github.com/ArthurBrussee/brush/blob/d43bd1e6b232c4d85112bdf7ad1c317b3973915e/crates/brush-sort/src/lib.rs#L248-L344)): Demonstrates both 32-bit depth sorting of visible splats and bit-width-tightened tile-ID sorting, backed by 30M- and 70M-element stress tests.

## Integration & Implementation Playbook

When porting Brush's rasterizer or radix sort into a WebGPU/WGSL game engine or Three.js compute stack, preserve these data contracts and build in incremental stages:

1. **Lock down coordinate and buffer layouts**: Store Gaussian transforms as contiguous `[D, 10]` arrays (`mean.xyz`, `quat.wxyz`, `log_scale.xyz`), spherical harmonics as `[D, C, 3]`, and opacity logits as `[D]`. Keep pixel centers strictly at `(x + 0.5, y + 0.5)`, row-major tile indices, and half-open `[start, end)` tile intersection ranges.
2. **Start with a pinhole forward reference**: Before wiring full spherical harmonics, lens distortion, or backward passes, verify a minimal pinhole projection (`J * V * M * Mᵀ * Vᵀ * Jᵀ`, inverse conic `Q = S⁻¹`, and extents `sqrt(2 * ln(255 * p) * S_ii)`) on CPU or a debug compute pass.
3. **Encode depth keys explicitly as unsigned-sortable integers**: The radix sort kernels interpret key buffers as unsigned 32-bit words. In a new engine, convert float camera depths with a standard float-to-sortable-uint bit flip (or positive-depth IEEE-754 order) before calling the 32-bit depth sort, and pass only the bit length of the tile count when sorting tile IDs.
4. **Configure portable workgroup sizes for WebGPU**: If your target device lacks subgroup ops or limits workgroup size, use shared-memory exclusive scans with starting parameters such as stripe width `W = 128`, 8 items per lane, and block size `B = 1024`. Keep `W <= 255` if packing four byte counters into a single `u32` word, or switch to wider counters to prevent inter-byte carry overflow.
5. **Preserve forward intermediates when training**: If you port the differentiable backward pass, retain projected records, sorted visible IDs, trimmed per-tile intersection ranges, and float `[H, W, 4]` RGBA outputs until gradient accumulation completes. Reserve row `0` of compacted projection gradients for culled splats so visible compact ID `k` writes to row `k + 1`.

## Performance Budget, Trade-offs & Verification

- **Memory & bandwidth profile**:
  - **Rasterizer**: Each tile pass visits at most `B * I` pixel-splat pairs before early transmittance termination. Intersection keys and values require `8 * I` bytes (excluding sort scratch), tile ranges need `8` bytes per tile, float RGBA takes `16 * W * H` bytes, and compacted backward gradients take `40` bytes per visible splat.
  - **Radix sort**: Each 4-bit pass moves roughly `20 * N` bytes of key/payload traffic (one key read for counting, one pair read and one pair write for scatter), plus `~16` bytes per histogram table entry. A ping-pong two-pair engine integration uses `16 * N` bytes plus scratch buffers.
- **Common pitfalls**:
  - *Tile boundary seams*: Caused by mismatched conservative ellipse-to-tile bounds between the counting pass and emission pass, or shifting pixel centers away from `+0.5`.
  - *Depth flicker on coplanar splats*: Indicates unstable tie breaking during stripe scatter or uninitialized padding lanes (pad missing tail lanes with key `0xFFFFFFFF` and guard out-of-bounds writes).
  - *Scan corruption past chunk boundaries*: Usually means missing carry propagation across multi-chunk reductions in `sort_scan_kernel` or undersized reduction scratch buffers.
  - *Background gradient bias*: Missing residual background transmittance terms (`F = 1 - A`) during backward replay shows up immediately when testing against a non-black background.
- **Verification checklist**:
  - **1x1 deterministic splat fixture**: Render two overlapping splats at camera depths `2` and `4` over a pure blue background (`fx = fy = 2`, `cx = cy = 0.5`, opacities `0.5` and `0.25`, red in front of green). Assert exact RGBA `(0.5, 0.125, 0.375, 0.625)` (packed `0x9F5F1F7F`), identical output when input order is reversed, and exact opacity adjoints (`1.75` and `0.5`) for a `red + alpha` loss.
  - **Edge & early-out checks**: Confirm empty scenes and partial edge tiles emit clean background with zero alpha and no out-of-bounds writes, and that two `0.999`-capped splats terminate after the first blend and trim the tile range.
  - **Radix sort parity**: Cross-check GPU outputs against a stable CPU unsigned sort across lengths `0`, `1`, `B - 1`, `B`, `B + 1`, non-nibble-aligned bit counts (e.g., `sorting_bits = 5` sorts by the lowest 8 bits), all-equal keys, 2D padded workgroup grids, and synthetic chunk totals forcing `R > B`.

## Source & Licensing

- **Repository**: [https://github.com/ArthurBrussee/brush](https://github.com/ArthurBrussee/brush)
- **License**: Apache-2.0 — permissive for commercial and indie games, including WebGPU/WGSL ports, provided upstream copyright and license notices are retained.
