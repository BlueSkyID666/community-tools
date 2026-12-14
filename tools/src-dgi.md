---
title: SRC-DGI
tagline: World-space surfel radiance cascades for real-time dynamic diffuse global illumination in Slang and Vulkan C++.
kind: library
category: rendering-lighting
tags:
  - radiance-cascades
  - global-illumination
  - surfels
  - slang
  - vulkan
  - real-time-gi
  - rendering
license: MIT
repo_url: https://github.com/mxcop/src-dgi
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/mxcop/src-dgi.git
author:
  github: mxcop
  name: mxcop
  url: https://github.com/mxcop
agent_prompt: |
  First read the README and MIT license in mxcop/src-dgi.
  Inspect the world-space surfel radiance cascade shaders and Vulkan pipeline setup in `assets/shaders/surfels/cascade.slang` (`context_t`, `get_interval`, `merge_intervals`), `assets/shaders/surfels/gather.slang` (`entry_compute`, `trace_bvh`), `assets/shaders/surfels/merge.slang` (`cvt_4x1_2x2`, `src_ptrs`, `weights_sum`), `assets/shaders/surfels/composite.slang` (`pixel_pos`, `exitant_radiance`), and `src/wyre/platform/vulkan/pipelines/global-illumination/cascade.cpp` (`SurfelCascadeParameters`, `cache_width`).
  Port or adapt the 6-level surfel gather → descending merge (L4→L0) → G-buffer composite pipeline into the user's lighting engine (e.g. WebGPU WGSL, Slang, Vulkan, or a CPU validation reference first). Note: surfel placement, hash-grid building, BVH traversal, octahedral mapping, sky, and tone mapping live outside the cited files, so provide clean interfaces for those in the target engine and replace unsynchronized recycle-marker writes with atomics or a separate reduction.
  Ask before allocating multi-hundred-megabyte RGBA16F cascade atlases or modifying existing G-buffer targets.
  Verify with the float32 numerical fixture at level 0 texel `(2,2)` (children `(4,4)..(5,5)`, near RGBA `(0.25,0,0,1)`, four coarse candidates giving merged `(1,0,0,0.5)` and composite linear red `12.56637/(32*pi)` within `1e-6`), test band-length strict hit boundaries, descending propagation from top raw level 5, and depth/alpha skip predicates.
verify_note: Reviewed mxcop/src-dgi Slang surfel radiance cascade shaders and Vulkan pipeline parameter definitions.
---

> Open-source project by **[mxcop](https://github.com/mxcop)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Real-time global illumination has long forced a painful choice between screen-space approximations that break off-camera and brute-force path tracers that blow frame budgets. **SRC-DGI** explores **World-Space Surfel Radiance Cascades** in Slang and Vulkan C++: placing directional surfel probes across 3D geometry and exploiting the radiance-cascade spatial-angular trade-off—where each coarser level uses 4× fewer probes but 4× more directional texels per probe—so the full-capacity ray budget stays constant across every distance band.

For rendering engineers working on **Directed Lighting** or experimenting with next-generation WebGPU/Vulkan diffuse GI, SRC-DGI offers a clean, inspectable reference for interval ray gathering, hierarchical 2×2 angular child merging with transmittance compositing, and G-buffer indirect shading.

## Technical Architecture & Key Source Files

SRC-DGI runs six cascade levels (`c = 0..5`) with probe tile width $W_c = 4 \cdot 2^c$ and probe capacity $262{,}144 / 4^c$, storing raw and merged `RGBA16F` directional radiance (`RGB`) and transmittance (`A`) tiles:

- **Cascade Intervals & Transmittance Composition:** [`context_t`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/assets/shaders/surfels/cascade.slang#L3-L34), [`get_interval`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/assets/shaders/surfels/cascade.slang#L54-L94), and [`merge_intervals`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/assets/shaders/surfels/cascade.slang#L97-L138) define non-overlapping distance bands ($B = 0.005 \cdot 16 / 4\pi$; level 0 spans $[0, 4B]$, level $c > 0$ spans $[4^c B, 4^{c+1} B]$) and the core radiance-transmittance join $(L_{\text{near}} + T_{\text{near}} L_{\text{far}},\; T_{\text{near}} T_{\text{far}})$ so near blockers cleanly occlude distant light.
- **Octahedral Interval Gather:** [`entry_compute`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/assets/shaders/surfels/gather.slang#L67-L124) and [`trace_bvh`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/assets/shaders/surfels/gather.slang#L125-L169) decode each directional texel center octahedrally, offset the ray origin to the band start, and trace for the band length. Hits strictly before band length block transmittance (`A = 0`) and emit surface RGB; misses pass full transmittance (`A = 1`), with top-level 5 misses sampling the sky dome.
- **Descending Spatial-Angular Merge (`c = 4 → 0`):** [`cvt_4x1_2x2`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/assets/shaders/surfels/merge.slang#L1-L45), [`src_ptrs`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/assets/shaders/surfels/merge.slang#L51-L104), and [`weights_sum`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/assets/shaders/surfels/merge.slang#L111-L156) query up to four coarse probes from the spatial hash bucket at $P + 0.01 N$, rank them by $\text{dist}^2 + (1 - N_a \cdot N_b)^2$ (rejecting probes beyond $5r$), average the `2×2` angular child block `(2u, 2v)` joined against the fine near sample, and spatially blend with inverse-score weights $w = 1 / (\text{score} + 10^{-4})$.
- **G-Buffer Indirect Composite & Pipeline Config:** [`pixel_pos`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/assets/shaders/surfels/composite.slang#L39-L94), [`exitant_radiance`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/assets/shaders/surfels/composite.slang#L96-L150), [`SurfelCascadeParameters`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/src/wyre/platform/vulkan/pipelines/global-illumination/cascade.cpp#L9-L47), and [`cache_width`](https://github.com/mxcop/src-dgi/blob/01fc1465fc296b982c933be5fb051eb21b275b06/src/wyre/platform/vulkan/pipelines/global-illumination/cascade.cpp#L90-L135) select up to four level-0 probes with score `< 8`, integrate merged directional radiance against $\max(0, \hat{N} \cdot \hat{d}_j)$ across the `4×4` tile, and modulate linear albedo (skipping depths outside `(0, 1000)` and alpha inside `(0.4, 0.6)`).

## Integration & Implementation Playbook

1. **Prototype on a Small Fixed Surfel Set First:** Because surfel spawning, spatial hash construction, BVH tracing, octahedral decode, sky, and ACES tone mapping are external modules, begin with fixed world-space surfels and a single-bucket ID list per cascade (always append a terminal offset entry so the final bucket has a valid half-open range).
2. **Lock Octahedral Direction Conventions:** Map directional texel centers consistently to $[-1, 1]^2$, compute $z = 1 - |x| - |y|$, fold negative-$z$ corners simultaneously via $(1 - |y|)\operatorname{sign}(x),\; (1 - |x|)\operatorname{sign}(y)$ (with $\operatorname{sign}(0) = +1$), and normalize—using the exact same orientation in gather, merge, and composite.
3. **Enforce Strict Pass Barriers:** Run all level gathers (initializing inactive slots to `(0,0,0,1)` and reading raw data from top level 5), then insert write-to-read barriers between every descending merge pass (`4 → 3 → 2 → 1 → 0`) and before the final composite pass. Keep probe IDs and spatial hash buckets frozen for the entire sequence.
4. **Fix Marker Races & Expose Linear Output:** In a GPU port, replace unsynchronized recycle-marker writes to shared normal records with an atomic usage bitfield or reduction pass. Expose linear indirect radiance prior to tone mapping so automated tests and your engine's own ACES/AgX presentation pass can consume it cleanly.

## Performance Budget, Trade-offs & Verification

- **Memory & Ray Budget:** At full upstream capacity across 6 levels, each cascade holds 4,194,304 directional texels in raw + merged `RGBA16F` caches = **384 MiB** total (plus ~6 MiB for hash offsets), and a 100% live gather traces 25.17M rays. Scale probe capacity down aggressively for WebGPU or mid-range GPUs, and profile live occupancy and hash bucket-length percentiles before tuning.
- **Trade-offs & Pitfalls:**
  - *Dark seams from empty buckets:* The upstream denominator includes missing-slot penalty scores (`10^30` in merge, `8` in composite) with zero numerator, causing empty merges to zero out near radiance; preserve this for strict parity or optionally retain near radiance for robustness.
  - *Wall light leaks:* Coarse probes selected across thin walls bleed light; inspect normal-difference weights, bucket radius, and per-band transmittance.
  - *Equal-area approximation:* Level-0 composite weights octahedral texels uniformly rather than exact solid-angle Jacobian quadrature.
- **Verification Checklist:**
  - *Numerical merge + composite fixture:* Level 0 texel `(2,2)` → children `(4,4),(5,4),(4,5),(5,5)` with near `(0.25,0,0,1)` and four equally scored (`1`) coarse candidates having red `k/2` (`k=0..3`) and transmittances `0,1,1,0`: assert merged RGBA = `(1, 0, 0, 0.5)` and composite linear RGB at albedo `(0.5,1,1)` = `(12.56637/(32*pi), 0, 0)` within `1e-6`.
  - *Boundary & propagation checks:* Stub ray hits at `band_len - 0.001`, `band_len`, and `band_len + 0.001` and assert transmittances `0, 1, 1` (sky only on top-level miss); verify level 5 reads *raw* (not merged) tiles and propagates cleanly downward through clear bands; verify depths `0` and `1000` and alpha `0.5` leave albedo untouched.

## Source & Licensing

- **Repository:** [https://github.com/mxcop/src-dgi](https://github.com/mxcop/src-dgi)
- **License:** MIT
