---
title: "Wicked Engine (DDGI & Stochastic SSR)"
tagline: "Production HLSL compute shaders for octahedral Dynamic Diffuse Global Illumination (DDGI) probes and hierarchical stochastic Hi-Z SSR."
kind: library
category: rendering-lighting
platforms:
  - cpp
tags:
  - ddgi
  - global-illumination
  - ssr
  - hi-z
  - hlsl
  - rendering
  - raytracing
license: "MIT"
repo_url: "https://github.com/turanszkij/WickedEngine"
demo_url: ""
image_url: https://raw.githubusercontent.com/turanszkij/wickedengine-gifs/main/clouds.gif
install_cmd: "git clone https://github.com/turanszkij/WickedEngine.git"
author:
  github: "turanszkij"
  name: "Janos Turanszki (turanszkij)"
  url: "https://github.com/turanszkij"
agent_prompt: |
  Before integrating or porting lighting passes from `turanszkij/WickedEngine`, read the upstream `README.md` and `LICENSE` (MIT).

  Inspect the HLSL shaders for the pipeline you need:
  1. **Octahedral DDGI Probes**:
     - `WickedEngine/shaders/ddgi_rayallocationCS.hlsl` (`WaveActiveMax`, `rayAllocation`)
     - `WickedEngine/shaders/ddgi_raytraceCS.hlsl` (`spherical_fibonacci`, `TraceRay_Closest`, `hit_depth`, `hit_result`)
     - `WickedEngine/shaders/ddgi_updateCS.hlsl` (`get_nearby_empty_voxel`, `probeOffset`, `MultiscaleMeanEstimator`)
     - `WickedEngine/shaders/ShaderInterop_DDGI.h` (`DDGIRayDataPacked`, `chebyshev_weight`, `net_irradiance`, `ApproximateDirectionalLight`, `DDGI_DEPTH_BORDER_OFFSETS`)
  2. **Hierarchical Stochastic SSR**:
     - `WickedEngine/shaders/ssr_depthHierarchyCS.hlsl` (`depthMax`)
     - `WickedEngine/shaders/ssr_raytraceCS.hlsl` (`AdvanceRay`, `HierarchicalRaymarch`, `BinarySearch`, `ValidateHit`)
     - `WickedEngine/shaders/stochasticSSRHF.hlsli` (`NeedReflection`, `SampleDisk`, `Luminance`)
     - `WickedEngine/shaders/ssr_resolveCS.hlsl` (`GetWeight`, `hammersley2d_random`, `closestRayLength`)
     - `WickedEngine/shaders/ssr_temporalCS.hlsl` (`GetDisocclusion`, `SamplePreviousColor`, `prevUVReflectionHit`)

  When porting to WebGPU/WGSL, Three.js, Vulkan, or DX12:
  - Ask the user before altering existing render graphs or shaders.
  - For DDGI, preserve 16x16 + 1-texel gutter octahedral depth moments, multiscale mean filtering, probe relocation, and Chebyshev-weighted L0/L1 SH gathering.
  - For SSR, preserve reversed-Z min/max pyramids, visible-GGX sampling, Hi-Z mip descent termination (rejecting 64-step exhaustion), 4-tap Hammersley BRDF resolve in luminance-compressed space, and dual-UV temporal reprojection.
  - Verify with the DDGI depth-moment fixture (`weights=(1,1,0,0), depths=(0.005,-1,2,3), D=4 -> moments=(2,8), vis=0.125`), 68-texel gutter test, and the `4x4` Hi-Z SSR fixture (`o=(0.125,0.375,0.8), d=(0.25,0,-0.4), z=0.55 -> hit=(0.28125,0.375,0.55)`).
verify_note: "Reviewed turanszkij/WickedEngine DDGI compute/interop shaders and stochastic Hi-Z SSR pipeline at commit 42f03d3."
capabilities:
  - lighting-post-processing
  - global-illumination
  - ray-tracing
  - reflections
  - procedural-cities
  - living-cities
search_terms:
  - photorealistic lighting
  - real-time rendering
  - global illumination
  - procedural cities
  - urban environments
  - ddgi
  - ssr
  - hi z
  - hlsl
  - rendering
technology:
  - C++
  - WGSL
  - HLSL
  - Vulkan
  - DirectX 12
threejs_integration: reference
related:
  - falcor
  - kajiya
  - rtxpt
  - zetaray
---

> Open-source project by **[turanszkij](https://github.com/turanszkij)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Real-time dynamic lighting lives or dies on two complementary problems: leak-free multi-bounce diffuse indirect light (global illumination) and sharp-to-glossy specular reflections that don't shimmer under camera motion. **Wicked Engine** ships production-grade HLSL compute pipelines for both—**octahedral Dynamic Diffuse Global Illumination (DDGI) probes** with adaptive ray budgets and relocation, and **hierarchical stochastic screen-space reflections (SSR)** with visible-GGX sampling, BRDF spatial reuse, and ray-length-aware temporal accumulation.

For Directed Games graphics engineers pushing **Directed Lighting**, custom WebGPU/WGSL renderers, or DX12/Vulkan indie engines, Wicked Engine's self-contained compute shaders give you an open, readable blueprint of modern AAA indirect lighting without closed-source black boxes.

## Technical Architecture & Key Source Files

### 1. Octahedral DDGI Probes with Adaptive Allocation & Relocation

Wicked Engine runs DDGI entirely in compute shaders: dynamically scaling ray counts per probe based on temporal radiance inconsistency, tracing rotated spherical-Fibonacci rays, updating octahedral depth moments and multiscale filtered radiance into compact L0/L1 spherical harmonics, and nudging probes out of walls.

- **Adaptive per-probe ray allocation**: [`ddgi_rayallocationCS.hlsl#L15-L81`](https://github.com/turanszkij/WickedEngine/blob/42f03d3b89adf2afe6087555b8d96e6399a24dd2/WickedEngine/shaders/ddgi_rayallocationCS.hlsl#L15-L81) (`WaveActiveMax`, `rayAllocation`) stripes 64 color-history texels across a 32-thread group (note: upstream invokes `WaveActiveMax` inside `WaveIsFirstLane`, reducing wave-first lanes rather than all texels—keep a fixed ray count or explicit full reduction in a fresh port unless matching upstream quirk-for-quirk), multiplies requested rays by `0.1` for frustum-culled probes, rounds up to multiples of `4` clamped to `[4, 512]` (forcing `512` on frame 0), and packs 20-bit probe IDs + 12-bit ray IDs into indirect dispatch work items.
- **Fibonacci ray tracing & multi-bounce feedback**: [`ddgi_raytraceCS.hlsl#L20-L511`](https://github.com/turanszkij/WickedEngine/blob/42f03d3b89adf2afe6087555b8d96e6399a24dd2/WickedEngine/shaders/ddgi_raytraceCS.hlsl#L20-L511) (`spherical_fibonacci`, `TraceRay_Closest`, `saturateMediump`, `hit_depth`, `hit_result`) casts rotated Fibonacci rays (`az = 2*pi*frac(i*(sqrt(5)-1)/2)`, `z = 1 - (2i+1)/n`), stores depth `-1` + sky on miss, scales backface hit distances by `0.9`, mixes direct lighting with `0.95 / pi` prior-probe feedback after frame 0, clamps radiance to mediump, and writes 16-byte packed `DDGIRayDataPacked` records.
- **Octahedral depth moments, multiscale temporal filter & relocation**: [`ddgi_updateCS.hlsl#L39-L251`](https://github.com/turanszkij/WickedEngine/blob/42f03d3b89adf2afe6087555b8d96e6399a24dd2/WickedEngine/shaders/ddgi_updateCS.hlsl#L39-L251) (`get_nearby_empty_voxel`, `WEIGHT_EPSILON`, `probeOffset`, `MultiscaleMeanEstimator`) and [`ShaderInterop_DDGI.h#L6-L443`](https://github.com/turanszkij/WickedEngine/blob/42f03d3b89adf2afe6087555b8d96e6399a24dd2/WickedEngine/shaders/ShaderInterop_DDGI.h#L6-L443) (`DDGIRayDataPacked`, `DDGIVarianceDataPacked`, `ddgi_probe_depth_uv`, `chebyshev_weight`, `net_irradiance`, `ApproximateDirectionalLight`, `DDGI_DEPTH_BORDER_OFFSETS`) resolve directional radiance (`dot(d, r)`) and sharp depth moments (`dot(d, r)^64`, `d = clamp(hitDepth - 0.01, 0, D)` or `D` on miss, `2%` blend after frame 0) into a `16 x 16` interior plus 1-texel reversed-edge/opposite-corner gutter, filter radiance via a variance-capped multiscale mean estimator before projecting into L0/L1 RGB SH, and nudge probes away from close surfaces (`< 0.1*D`) or occupied voxels (`1%` blend clamped to half a cell).
- **Visibility-weighted trilinear gather**: `ShaderInterop_DDGI.h` samples 8 neighboring probes using rest-grid trilinear weights and relocated-position Chebyshev visibility (`[V / (V + (|v| - mean)^2)]^3` when `|v| > mean`), evaluates cosine-convolved SH at `N`, and extracts an approximate dominant direction + color for glossy specular fallback.

### 2. Hierarchical Stochastic Screen-Space Reflections (Hi-Z + Resolve + Temporal)

Wicked Engine's SSR avoids brittle fixed-step marching and glossy noise through a four-pass compute pipeline operating on reversed-Z depth (`0` = background).

- **Two-channel reversed-Z depth pyramid**: [`ssr_depthHierarchyCS.hlsl#L11-L41`](https://github.com/turanszkij/WickedEngine/blob/42f03d3b89adf2afe6087555b8d96e6399a24dd2/WickedEngine/shaders/ssr_depthHierarchyCS.hlsl#L11-L41) (`depthMax`) reduces nearest depth (`max`, red channel) and farthest depth (`min`, green channel) across mip levels so Hi-Z traversal safely skips empty cells above the nearest surface without missing intersections.
- **Visible-GGX ray generation & Hi-Z traversal**: [`stochasticSSRHF.hlsli#L6-L148`](https://github.com/turanszkij/WickedEngine/blob/42f03d3b89adf2afe6087555b8d96e6399a24dd2/WickedEngine/shaders/stochasticSSRHF.hlsli#L6-L148) (`NeedReflection`, `SampleDisk`, `Luminance`) and [`ssr_raytraceCS.hlsl#L24-L376`](https://github.com/turanszkij/WickedEngine/blob/42f03d3b89adf2afe6087555b8d96e6399a24dd2/WickedEngine/shaders/ssr_raytraceCS.hlsl#L24-L376) (`AdvanceRay`, `HierarchicalRaymarch`, `BinarySearch`, `ValidateHit`, `screenJitter`, `rayStartScreen`, `prevHitUV`) reject sky and rough pixels (`roughness > cutoff`), sample a visible GGX microfacet half-vector (or exact mirror `H = N` for `roughness <= 0.05`) storing half-vector PDF, project the ray into top-left UV + reversed-Z space, and step across Hi-Z cells up to `64` iterations—ascending one mip when clearing a cell and descending when crossing `surfaceZ`. Hit validation multiplies screen-edge falloffs at both hit and reprojected UV by thickness confidence `1 - smoothstep(0, 1.5, viewSpaceDepthDiff)` before fetching previous scene color.
- **4-tap Hammersley BRDF spatial reuse**: [`ssr_resolveCS.hlsl#L16-L163`](https://github.com/turanszkij/WickedEngine/blob/42f03d3b89adf2afe6087555b8d96e6399a24dd2/WickedEngine/shaders/ssr_resolveCS.hlsl#L16-L163) (`GetWeight`, `hammersley2d_random`, `closestRayLength`) reuses 4 frame-shifted Hammersley neighbor rays across a roughness-scaled footprint (`2 + 6 * clamp01(5 * roughness)`), weighting each neighbor by receiving-surface Smith-GGX visibility × NDF × `max(N.L, 0) / max(storedPdf, 1e-5)` inside luminance-compressed space (`rgb / (1 + lum)`), while outputting compressed luminance variance and a closest-ray-length device-depth proxy for parallax-accurate reprojection.
- **Dual-UV temporal accumulation**: [`ssr_temporalCS.hlsl#L16-L235`](https://github.com/turanszkij/WickedEngine/blob/42f03d3b89adf2afe6087555b8d96e6399a24dd2/WickedEngine/shaders/ssr_temporalCS.hlsl#L16-L235) (`GetDisocclusion`, `SamplePreviousColor`, `ssr_frame`, `prevUVReflectionHit`, `varianceResponse`) compares history at `uv + motion` against the parallax-reprojected ray-length proxy UV (picking whichever luminance sits closer to the current `3 x 3` neighborhood mean), tests linear-depth disocclusion `exp(-|oldLin - curLin| / curLin) > 0.9` (with a 1-ring recentering rescue and 4-tap fallback), clamps history to `mean +/- 2*sigma`, and blends `95%` color / `90%` variance history.

## Integration & Implementation Playbook

Key contracts and scheduling rules when porting either pipeline to WebGPU/WGSL or a native render graph:

- **DDGI schedule & invariants**: Run `allocation -> trace (reading prior SH) -> color/depth resolve + gutter copy + relocation -> shading` with explicit UAV/storage barriers between passes. Enforce finite positive cell spacing and max depth `D`, initialize all probe offsets and history before frame 0, and guard coincident-point normalizations (`P == probe`) and hit-load failures (write a valid fallback ray record).
- **SSR schedule & invariants**: Run `G-buffer -> depth hierarchy (barrier per mip) -> trace -> resolve -> temporal -> lighting + history swap`. Reset temporal history on camera cuts and viewport resizes. In your Hi-Z trace port, explicitly require mip descent below `0` to register a hit (rejecting 64-step budget exhaustion as a miss), guard stationary ray axes (`d.x == 0` or `d.y == 0`), and reject UVs outside `[0, 1)`.

## Performance Budget, Trade-offs & Verification

- **DDGI budget**: At maximum `512` rays/probe, resolving `64` color texels and `256` depth texels runs `512 * 320 = 163,840` ray-texel dot evaluations per probe (excluding ray traversal and SH projection). Peak per-probe GPU memory is ~**12.6 KB** (`16 B` ray and history records, `4 B` dispatch work items, `RG16` depth moments) excluding headers.
- **SSR budget**: A full-res `N`-pixel power-of-two `RG32F` depth hierarchy occupies `< 10.67 * N` bytes (`< 4N/3` texels). Per frame, tracing caps at `64*N` Hi-Z loads, spatial resolve performs `4*N` neighbor fetches, and temporal neighborhood moments execute `9*N` color reads plus reprojection.
- **Common pitfalls**:
  - *DDGI light leaks or white flashes*: Leaks point to wrong bias (`P - probe + 0.001*N`), flipped gutter wrapping, or broken Chebyshev moments; NaN/white flashes stem from unpacked half overflows, zero-variance divisions, or unguarded ray packing.
  - *SSR false streaks or black fireflies*: Long phantom streaks happen when 64-step loop exhaustion is accepted as a hit; black/NaN resolve pixels stem from zero total BRDF weight or decompressing luminance `>= 1.0`—always guard denominators and fall back to the pixel's own trace sample on zero weight.
- **Verification checks**:
  - *DDGI depth-moment & gutter fixture*: Inject four post-weight depth samples with weights `(1, 1, 0, 0)`, raw depths `(0.005, -1, 2, 3)`, and `D = 4`: adjusted contributing depths are `0` and `4`, producing exact frame-0 moments `(2, 8)` (within `1e-6`). At biased distance `4`, `V = |4 - 8| = 4`, yielding Chebyshev visibility `(4 / (4 + 4))^3 = 0.125`; blending with prior `(1, 2)` at `2%` must produce `(1.02, 2.12)`. Seed a `16 x 16` tile with unique IDs and verify all `68` gutter texels match reversed-edge and opposite-corner rules.
  - *SSR Hi-Z & temporal fixtures*: On a `4 x 4` base filled with red depth `0.55`, march `o = (0.125, 0.375, 0.8)` along `d = (0.25, 0, -0.4)` (stationary Y): initial X plane `0.25125` gives `t = 0.505, p.z = 0.598`; next crossing is surface at `t = 0.625`, descending below mip 0 to exact hit `(0.28125, 0.375, 0.55)` with confidence `1` and trace RGBA `(2, 1, 0, 1)` for scene color `(2, 1, 0)`. Also assert `depth == 0` or `roughness > cutoff` outputs exact zeros, off-screen and 64-step rays miss, 4 identical resolve taps recover exact RGB with zero variance, and `2x` history linear-depth mismatch rejects history and sets variance to `1`.

## Source & Licensing

- **Repository**: [https://github.com/turanszkij/WickedEngine](https://github.com/turanszkij/WickedEngine)
- **License**: `MIT` — permissive open-source license allowing direct DX12/Vulkan integration and WebGPU/WGSL shader porting with attribution.
